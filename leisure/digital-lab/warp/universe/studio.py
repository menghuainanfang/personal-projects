from datetime import datetime
from pathlib import Path
import os
import time
import tkinter as tk

import imageio_ffmpeg
from PIL import Image, ImageTk
from water import Tank, W, H

OUT = Path(__file__).resolve().parent / "captures"
BG, PANEL, TEXT, MUTED, AQUA = "#081424", "#14283c", "#e6f3ff", "#93b4cc", "#64e5da"


class Studio:
    def __init__(self, root):
        self.root = root
        root.title("Digital Universe   /   潮池   ·   0.1")
        root.configure(bg=BG)
        root.option_add("*Font", "{Microsoft YaHei UI} 10")
        root.resizable(False,False)
        self.scale = min(1, (root.winfo_screenheight()-240)/H, (root.winfo_screenwidth()-40)/W)
        self.width = int(W*self.scale)
        self.height = int(H*self.scale)
        self.running = self.particles = False
        self.dirty = True
        self.video = None
        self.mode = 0
        self.yaw,self.pitch = 0.47,0.32
        self.brush,self.push = (0,0),(0,0,0)

        def row():
            r = tk.Frame(root,bg=BG)
            r.pack(fill="x",padx=12,pady=5)
            return r

        def button(parent,text,callback):
            b = tk.Button(parent,text=text,command=callback,fg=TEXT,bg=PANEL,bd=0,
                          activebackground=AQUA,activeforeground=BG,cursor="hand2",padx=9,pady=5)
            b.pack(side="left",padx=3)
            return b

        head = row()
        tk.Label(head,text="潮池   /   DIGITAL UNIVERSE",bg=BG,fg=AQUA,
                 font=("Segoe UI",12,"bold")).pack(side="left")
        self.stats = tk.Label(head,text="CUDA 初始化中 · 首次编译约半分钟",bg=BG,fg=MUTED)
        self.stats.pack(side="right")
        self.view = tk.Canvas(root,width=self.width,height=self.height,bg=BG,
                              highlightthickness=0,cursor="crosshair")
        self.view.pack()
        self.frame = self.view.create_image(0,0,anchor="nw")
        controls = row()
        self.scenes = [button(controls,name,lambda i=i:self.reset(i))
                       for i,name in enumerate(("溃坝","浅池","坠落"))]
        self.play = button(controls,"开始",self.toggle)
        self.play.config(bg=AQUA,fg=BG)
        button(controls,"重置",lambda:self.reset(self.mode))
        self.style = button(controls,"看粒子",self.switch)
        self.rec = button(controls,"录制",self.record)
        button(controls,"截图",self.snapshot)
        button(controls,"打开目录",self.folder)
        sliders = row()

        def slider(label,limit,default):
            tk.Label(sliders,text=label,bg=BG,fg=TEXT).pack(side="left")
            s = tk.Scale(sliders,from_=0,to=limit,resolution=0.1,orient="horizontal",
                         bg=BG,fg=AQUA,highlightthickness=0,bd=0,troughcolor=PANEL,
                         activebackground=AQUA,length=int(self.width*0.32))
            s.set(default)
            s.pack(side="left",expand=True)
            return s

        self.g = slider("重力",22,9.8)
        self.visc = slider("黏性",75,16)
        self.hint = "左键拖动搅水    /    右键旋转    /    空格播放或暂停    /    R 重置"
        self.note = tk.Label(root,text=self.hint,bg=BG,fg=MUTED)
        self.note.pack(pady=5)
        root.update_idletasks()
        self.tank = Tank()
        self.reset(0)
        self.view.bind("<ButtonPress-1>",self.begin)
        self.view.bind("<ButtonPress-3>",self.begin)
        self.view.bind("<B1-Motion>",self.stir)
        self.view.bind("<B3-Motion>",self.orbit)
        root.bind("<space>",lambda e:self.toggle())
        root.bind("r",lambda e:self.reset(self.mode))
        root.protocol("WM_DELETE_WINDOW",self.close)
        self.start = time.perf_counter()
        self.count = 0
        self.fps = 0
        self.tick()

    def reset(self,i):
        self.mode = i
        self.tank.reset(i)
        self.push = (0,0,0)
        self.dirty = True
        for j,b in enumerate(self.scenes):
            b.config(fg=AQUA if j==i else TEXT)

    def toggle(self):
        self.running = not self.running
        self.play.config(text="暂停" if self.running else "开始",bg=PANEL if self.running else AQUA,
                         fg=TEXT if self.running else BG)
        self.count = 0
        self.start = time.perf_counter()
        self.dirty = True

    def switch(self):
        self.particles = not self.particles
        self.style.config(text="看水面" if self.particles else "看粒子")
        self.dirty = True

    def begin(self,e):
        self.last = e.x,e.y

    def stir(self,e):
        if not self.running:
            self.toggle()
        dx,dy = e.x-self.last[0],e.y-self.last[1]
        self.begin(e)
        self.brush = ((e.x/self.scale-W/2)/self.tank.zoom,(H/2-e.y/self.scale)/self.tank.zoom)
        factor = 145/max(12,(dx*dx+dy*dy)**0.5)
        self.push = tuple(factor*(dx*self.tank.right[k]-dy*self.tank.up[k]) for k in range(3))

    def orbit(self,e):
        self.yaw += (e.x-self.last[0])*0.009
        self.pitch = min(1.45,max(0.04,self.pitch+(e.y-self.last[1])*0.007))
        self.begin(e)
        self.tank.camera(self.yaw,self.pitch)
        self.dirty = True

    def folder(self):
        OUT.mkdir(exist_ok=True)
        os.startfile(OUT)

    def path(self,ext):
        OUT.mkdir(exist_ok=True)
        return OUT / (datetime.now().strftime("pool-%Y%m%d-%H%M%S-%f")+ext)

    def snapshot(self):
        path = self.path(".png")
        self.image.save(path)
        self.note.config(text=f"已保存  {path.name}")

    def record(self):
        if self.video is None:
            self.movie = self.path(".mp4")
            self.video = imageio_ffmpeg.write_frames(str(self.movie),(W,H),fps=30,
                                                       codec="libx264",quality=8)
            self.video.send(None)
            self.video.send(self.image.tobytes())
            self.rec.config(text="停止录制",fg="#ff9286")
            self.note.config(text="录制中  ·  暂停时跳过静止画面")
            if not self.running:
                self.toggle()
        else:
            self.video.close()
            self.video = None
            self.rec.config(text="录制",fg=TEXT)
            self.note.config(text=f"已保存  {self.movie.name}")

    def close(self):
        if self.video is not None:
            self.record()
        self.root.destroy()

    def tick(self):
        now = time.perf_counter()
        if self.running:
            self.tank.step(self.g.get(),self.visc.get(),self.brush,self.push)
            self.push = (0,0,0)
            self.count += 1
            if now-self.start >= 0.6:
                self.fps = round(self.count/(now-self.start))
                self.start,self.count = now,0
        if self.running or self.dirty:
            pixels = self.tank.render(self.particles)
            self.image = Image.fromarray(pixels)
            if self.video is not None:
                self.video.send(pixels)
            shown = self.image
            if self.scale < 1:
                shown = shown.resize((self.width,self.height),Image.Resampling.BILINEAR)
            self.photo = ImageTk.PhotoImage(shown)
            self.view.itemconfigure(self.frame,image=self.photo)
            speed = f"{self.fps} FPS" if self.running else "已暂停"
            self.stats.config(text=f"CUDA   /   {self.tank.n:,} 粒子    ·    {self.tank.time:.2f} s    ·    {speed}")
            self.dirty = False
        elapsed = int(1000*(time.perf_counter()-now))
        self.root.after(max(1,16-elapsed) if self.running else 32,self.tick)


if __name__ == "__main__":
    window = tk.Tk()
    app = Studio(window)
    window.mainloop()
