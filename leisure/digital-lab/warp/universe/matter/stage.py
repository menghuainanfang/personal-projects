"""Orthographic material portraits and live center-of-mass traces."""
import numpy as np
import warp as wp
from PIL import Image, ImageDraw, ImageFont
from model import N, SUB, DT

W,H = 1600,900
END = 240
COLORS = ["#42d9ff","#ff7894","#ffbd62","#c8d7ff"]
NAMES = ["水","果冻","沙","积雪"]
CAPTIONS = ["WATER","JELLY","SAND","SNOW"]
INK = "#e7eff9"
MUTED = "#91a6c3"
wp.set_module_options({"enable_backward":False,"max_unroll":8})


@wp.kernel
def spheres(pos: wp.array(dtype=wp.vec3), z: wp.array2d(dtype=int),
            shadow: wp.array2d(dtype=int), c: float, s: float):
    p = wp.tid()
    m = p//N
    x = pos[p]-wp.vec3(0.975,0.15,0.975)
    a = 230.0+380.0*float(m)+158.0*(x[0]*c-x[2]*s)
    front = x[0]*s+x[2]*c
    b = 586.0+158.0*(front*0.32-x[1]*0.9474)
    depth = 158.0*(front*0.9474+x[1]*0.32)+320.0
    r = float(5.7)
    if m==2:
        r = 2.45
    if m==3:
        r = 3.9
    for n in range(144):
        i = int(a)+n%12-5
        j = int(b)+n//12-5
        h = r*r-(float(i)-a)**2.0-(float(j)-b)**2.0
        if h>0.0:
            key = int((depth+wp.sqrt(h))*128.0)*256 + (p*73)%251
            wp.atomic_max(z,j,i,key)
    y = int(586.0+50.56*front)
    for n in range(81):
        i = int(a)+n%9-4
        j = y+n//9-4
        wp.atomic_add(shadow,j,i,int(15.0/(0.25+x[1])))


@wp.kernel
def blur(z: wp.array2d(dtype=int), surface: wp.array2d(dtype=float)):
    y,x = wp.tid()
    m = (x-40)//380
    d = float(z[y,x]//256)/128.0
    if d>0.0 and m<2:
        total = float(0.)
        count = float(0.)
        for n in range(121):
            j,i = y+n//11-5,x+n%11-5
            other = float(z[j,i]//256)/128.0
            if wp.abs(other-d)<12.0:
                total += other
                count += 1.0
        d = total/count
    surface[y,x] = d


@wp.kernel
def lighting(z: wp.array2d(dtype=int), shadow: wp.array2d(dtype=int),
             surface: wp.array2d(dtype=float), bg: wp.array3d(dtype=wp.uint8),
             pixels: wp.array3d(dtype=wp.uint8)):
    y,x = wp.tid()
    d = surface[y,x]
    if d==0.0:
        shade = 0.28+0.72*wp.exp(-float(shadow[y,x])*0.001)
        for k in range(3):
            pixels[y,x,k] = wp.uint8(float(bg[y,x,k])*shade)
    else:
        m = (x-40)//380
        dx = surface[y,x-1]-surface[y,x+1]
        dy = surface[y-1,x]-surface[y+1,x]
        n = wp.normalize(wp.vec3(dx,dy,2.0))
        diffuse = wp.max(0.0,wp.dot(n,wp.vec3(-0.48,-0.82,0.31)))
        spec = wp.pow(wp.max(0.,wp.dot(n,wp.vec3(-0.28,-0.50,0.819))),28.)
        rim = (1.0-n[2])**2.0
        grain = float(z[y,x]%256)/250.0
        t = wp.clamp(0.22+0.64*diffuse+0.0017*(540.0-float(y)),0.0,1.0)
        col = wp.vec3(2.,52.,143.) + t*wp.vec3(37.,173.,112.)
        if m==1:
            col = wp.vec3(148.,10.,55.)+t*wp.vec3(120.,117.,123.)
        if m<2:
            col += wp.vec3(202.,195.,178.)*(0.55*rim+0.94*spec)
        if m==2:
            col = wp.vec3(255.,172.,69.)*(0.47+0.42*grain+0.28*diffuse)
            col += wp.vec3(38.,42.,39.)*t
        if m==3:
            col = wp.vec3(96.,121.,170.)+wp.vec3(160.,145.,110.)*(0.42+0.45*t+0.19*grain)
        for k in range(3):
            pixels[y,x,k] = wp.uint8(wp.min(255.,col[k]))


def font(size,bold=False):
    return ImageFont.truetype("msyhbd.ttc" if bold else "msyh.ttc",size)


class Stage:
    def __init__(self):
        self.z = wp.zeros((H,W),dtype=int)
        self.shadow = wp.zeros_like(self.z)
        self.surface = wp.empty((H,W),dtype=float)
        self.pixels = wp.empty((H,W,3),dtype=wp.uint8)
        self.mono = ImageFont.truetype("consola.ttf",22)
        self.big = ImageFont.truetype("consolab.ttf",36)
        self.angle = 0.43
        self.background()

    def background(self):
        self.c,self.s = float(np.cos(self.angle)),float(np.sin(self.angle))
        img = Image.new("RGB",(W,H),"#09101c")
        d = ImageDraw.Draw(img)
        d.text((55,32),"万象",font=font(52,True),fill=INK)
        d.text((194,46),"四种材料，同步落下",font=font(29),fill=INK)
        d.text((58,114),"DIGITAL UNIVERSE    /    02     +     MATERIAL STUDIES",font=self.mono,fill=MUTED)
        d.line((54,162,1546,162),"#304057",2)
        d.text((1544,110),"3D MLS-MPM    /    55,296 POINTS",font=self.mono,fill=MUTED,anchor="ra")
        for m in range(4):
            cx = 230+380*m
            color = COLORS[m]
            if m:
                d.line((cx-190,202,cx-190,810),"#1e2c41")
            d.text((cx-148,192),NAMES[m],font=font(34,True),fill=color)
            d.text((cx+148,205),CAPTIONS[m],font=self.mono,fill=color,anchor="ra")

            def point(x,z):
                return cx+158*(x*self.c-z*self.s),586+50.56*(x*self.s+z*self.c)

            corners = [point(x,z) for x,z in [(-.83,-.83),(.83,-.83),(.83,.83),(-.83,.83)]]
            d.polygon(corners,fill="#15243a")
            for k in range(1,10):
                u = .166*k-.83
                d.line([point(u,-.83),point(u,.83)],"#22354b")
                d.line([point(-.83,u),point(.83,u)],"#22354b")
            d.line(corners+corners[:1],"#45607b",2)
            for y in (726,766,806):
                d.line((cx-148,y,cx+148,y),"#253449")
        d.text((58,840),"质心高度   /   同一纵轴尺度",font=font(19),fill=MUTED)
        d.text((1544,840),"0.00 s                                      1.80 s",font=self.mono,fill=MUTED,anchor="ra")
        d.line((1065,853,1455,853),"#526580",2)
        self.bg = wp.array(np.array(img),dtype=wp.uint8)

    def draw(self,world):
        if world.frame==0:
            self.history = []
        self.z.zero_()
        self.shadow.zero_()
        wp.launch(spheres,4*N,[world.x,self.z,self.shadow,self.c,self.s])
        wp.launch(blur,(H,W),[self.z,self.surface])
        wp.launch(lighting,(H,W),[self.z,self.shadow,self.surface,self.bg,self.pixels])
        img = Image.fromarray(self.pixels.numpy())
        mean = world.x.numpy().reshape(4,N,3)[:,:,1].mean(axis=1)-0.15
        if len(self.history)==world.frame:
            self.history.append(mean)
        d = ImageDraw.Draw(img)
        d.text((1544,41),f"T + {world.frame*SUB*DT:05.3f} s",font=self.big,fill=INK,anchor="ra")
        for m in range(4):
            pts = [(82+380*m+296*i/END,806-65*h[m]) for i,h in enumerate(self.history)]
            d.line(pts,fill=COLORS[m],width=3)
            x,y = pts[-1]
            d.ellipse((x-5,y-5,x+5,y+5),fill=COLORS[m])
            d.text((378+380*m,682),f"h = {mean[m]:.3f}",font=self.mono,fill=INK,anchor="ra")
        x = 1065+390*world.frame/END
        d.line((1065,853,x,853),INK,3)
        d.ellipse((x-5,848,x+5,858),fill=INK)
        return img
