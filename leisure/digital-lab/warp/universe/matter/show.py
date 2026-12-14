"""Digital Universe 02 — live show and reproducible showcase export."""
import sys
import time
from datetime import datetime
from pathlib import Path
import tkinter as tk

import imageio_ffmpeg
import numpy as np
from PIL import ImageTk

from model import World
from stage import Stage, W, H, END, COLORS

HERE = Path(__file__).resolve().parent


def writer(path):
    video = imageio_ffmpeg.write_frames(str(path),(W,H),fps=30,codec="libx264",
                                       macro_block_size=4,quality=8,output_params=["-movflags","+faststart"])
    video.send(None)
    return video


def export():
    world = World()
    stage = Stage()
    video = writer(HERE/"matter.mp4")
    try:
        for i in range(END+1):
            if i:
                world.step()
            img = stage.draw(world)
            assert np.isfinite(stage.history[-1]).all(), i
            if i==94:
                img.save(HERE/"matter.jpg",quality=95,subsampling=0)
            for _ in range(24 if i in (0,END) else 2 if 55<=i<=105 else 1):
                video.send(img.tobytes())
    finally:
        video.close()
    heights = np.array(stage.history)
    print("Heights at t=0, 0.6, 0.9, 1.8:",heights[[0,80,120,240]])
    print("Peak after t=0.6:",heights[80:].max(0))


class Show:
    def __init__(self,root):
        self.root = root
        self.world = World()
        self.stage = Stage()
        self.playing = True
        self.slow = False
        self.video = None
        self.drag = None
        self.target = 4
        self.push = (0.,0.,0.)
        self.dirty = True
        self.deadline = 0
        root.title("万象    /    Digital Universe  02")
        root.configure(bg="#09101c")
        width = min(1440,root.winfo_screenwidth()-60,int((root.winfo_screenheight()-190)*W/H))
        self.scale = width/W
        root.geometry(f"{width}x{int(width*H/W)+98}")
        root.minsize(840,590)
        self.bar = tk.Frame(root,bg="#09101c")
        self.bar.pack(side="bottom",pady=6)
        self.hint = tk.Label(self.bar,bg="#09101c",fg="#a6bdd4",font=("Microsoft YaHei UI",10))
        self.hint.pack(side="bottom",pady=6)
        self.help = "左键拖动给单栏施力    ·    右键旋转    ·    空格暂停    ·    → 单步    ·    F11 全屏    ·    Esc 返回"
        self.hint.config(text=self.help)
        self.view = tk.Label(root,bg="#09101c",bd=0,cursor="crosshair")
        self.view.pack(fill="both",expand=True)

        def button(name,fn):
            b = tk.Button(self.bar,text=name,command=fn,relief="flat",bd=0,padx=15,pady=6,
                          bg="#172c43",fg="#e7eff9",activebackground="#42d9ff",
                          font=("Microsoft YaHei UI",11),cursor="hand2",takefocus=False)
            b.pack(side="left",padx=4)
            return b

        self.play = button("暂停",self.toggle)
        self.play.config(fg=COLORS[0])
        button("重新落下",self.reset)
        self.rate = button("慢放 × ½",self.speed)
        button("单步",self.step)
        button("同步上抛",self.launch)
        button("截图",self.snapshot)
        self.rec = button("录制",self.record)
        button("全屏",self.fullscreen)
        root.bind("<space>",lambda e:self.toggle())
        root.bind("<Right>",lambda e:self.step())
        root.bind("<F11>",lambda e:self.fullscreen())
        root.bind("<Escape>",lambda e:self.fullscreen(False))
        root.bind("r",lambda e:self.reset())
        self.view.bind("<Button-1>",self.begin)
        self.view.bind("<B1-Motion>",self.move)
        self.view.bind("<Button-3>",self.begin)
        self.view.bind("<B3-Motion>",self.rotate)
        self.view.bind("<Configure>",self.resize)
        root.protocol("WM_DELETE_WINDOW",self.close)
        root.update_idletasks()
        self.tick()

    def resize(self,event):
        self.scale = min(event.width/W,event.height/H)
        self.dirty = True

    def fullscreen(self,on=None):
        if on is None:
            on = not self.root.attributes("-fullscreen")
        self.root.attributes("-fullscreen",on)
        if on:
            self.bar.pack_forget()
        else:
            self.bar.pack(side="bottom",before=self.view,pady=6)

    def run(self,on):
        self.playing = on
        self.play.config(text="暂停" if on else "继续")

    def toggle(self):
        self.run(not self.playing)

    def reset(self):
        self.world.reset()
        self.deadline = 0
        self.push = (0.,0.,0.)
        self.dirty = True
        self.run(True)

    def speed(self):
        self.slow = not self.slow
        self.rate.config(text="恢复常速" if self.slow else "慢放 × ½")

    def begin(self,e):
        self.drag = e.x,e.y
        x = (e.x-self.view.winfo_width()/2)/self.scale+W/2
        self.lane = max(0,min(3,int((x-40)//380)))

    def move(self,e):
        dx,dy = e.x-self.drag[0],e.y-self.drag[1]
        self.drag = e.x,e.y
        f = 170/max(26,(dx*dx+dy*dy)**0.5)
        self.target = self.lane
        self.push = (dx*f*self.stage.c,-dy*f,-dx*f*self.stage.s)
        self.run(True)

    def rotate(self,e):
        self.stage.angle += (e.x-self.drag[0])*0.009
        self.drag = e.x,e.y
        self.stage.background()
        self.dirty = True

    def launch(self):
        self.target = 4
        self.push = (0.,440.,0.)
        self.run(True)

    def step(self):
        self.run(False)
        if self.world.frame==END:
            self.world.reset()
        else:
            self.world.step()
        self.dirty = True

    def path(self,suffix):
        out = HERE/"captures"
        out.mkdir(exist_ok=True)
        return out/(datetime.now().strftime("matter-%Y%m%d-%H%M%S-%f")+suffix)

    def snapshot(self):
        path = self.path(".png")
        self.image.save(path)
        self.hint.config(text=f"已保存至 captures / {path.name}")

    def record(self):
        if self.video is None:
            self.movie = self.path(".mp4")
            self.video = writer(self.movie)
            self.video.send(self.image.tobytes())
            self.rec.config(text="停止录制",fg=COLORS[1])
            self.hint.config(text="录制中    /    每秒播放 30 帧，暂停时跳过静止画面")
            self.run(True)
        else:
            self.video.close()
            self.video = None
            self.rec.config(text="录制",fg="#e7eff9")
            self.hint.config(text=f"已保存至 captures / {self.movie.name}")

    def close(self):
        if self.video:
            self.record()
        self.root.destroy()

    def tick(self):
        now = time.perf_counter()
        if self.playing and now>=self.deadline:
            if self.world.frame==END:
                self.reset()
            elif not self.dirty or self.world.frame:
                self.world.step(self.push,self.target)
                self.push = (0.,0.,0.)
            self.dirty = True
            hold = self.world.frame in (0,END)
            self.deadline = now+(0.85 if hold else (2 if self.slow else 1)/30)
        if self.dirty:
            self.image = self.stage.draw(self.world)
            if self.video:
                self.video.send(self.image.tobytes())
            size = (max(1,int(W*self.scale)),max(1,int(H*self.scale)))
            self.photo = ImageTk.PhotoImage(self.image.resize(size,2))
            self.view.config(image=self.photo)
            self.dirty = False
        self.root.after(5 if self.playing else 24,self.tick)


if __name__=="__main__":
    if "--export" in sys.argv:
        export()
    else:
        window = tk.Tk()
        app = Show(window)
        window.mainloop()
