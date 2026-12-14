import math
import numpy as np
import warp as wp

wp.set_module_options({'enable_backward': False, 'max_unroll': 8})

W, H = 960, 576
R = 0.10
DT = 0.0025
STEPS = 6
LIMIT = (1.9, 1.1, 0.9)


@wp.kernel
def compression(grid: wp.uint64, p: wp.array(dtype=wp.vec3), pressure: wp.array(dtype=float)):
    i = wp.hash_grid_point_id(grid, wp.tid())
    x = p[i]
    rho = float(0.0)
    for j in wp.hash_grid_query(grid, x, R):
        r = x - p[j]
        q = wp.max(0.0, 1.0 - wp.dot(r, r) / (R*R))
        rho += q*q*q
    # Interior kernel sum for a cubic lattice with spacing R/2.
    pressure[i] = wp.max(0.0, rho / 5.15625 - 1.0)


@wp.kernel
def accelerate(grid: wp.uint64, p: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3),
               pressure: wp.array(dtype=float), out: wp.array(dtype=wp.vec3),
               g: float, visc: float, right: wp.vec3, up: wp.vec3,
               brush: wp.vec2, push: wp.vec3):
    i = wp.hash_grid_point_id(grid, wp.tid())
    x = p[i]
    a = wp.vec3(0.0, -g, 0.0)
    for j in wp.hash_grid_query(grid, x, R):
        r = x - p[j]
        d = wp.length(r)
        if d > 0.00001 and d < R:
            q = 1.0 - d/R
            a += (1750.0*(pressure[i]+pressure[j])*q*q/d)*r
            a += (visc*q*q)*(v[j]-v[i])
    offset = wp.vec2(wp.dot(x,right), wp.dot(x,up)) - brush
    a += push * wp.max(0.0, 1.0-wp.dot(offset,offset)/0.19)
    out[i] = a


@wp.kernel
def integrate(p: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3),
              acc: wp.array(dtype=wp.vec3)):
    i = wp.tid()
    u = v[i] + acc[i]*DT
    u *= 7.0/wp.max(7.0, wp.length(u))
    x = p[i] + DT*u
    bounds = wp.vec3(1.875, 1.075, 0.875)
    for k in range(3):
        if wp.abs(x[k]) > bounds[k]:
            x[k] = wp.clamp(x[k], -bounds[k], bounds[k])
            u[k] = -0.18*u[k]
    p[i] = x
    v[i] = u


@wp.kernel
def splat(p: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3),
          right: wp.vec3, up: wp.vec3, zoom: float, radius: float, z: wp.array2d(dtype=int)):
    i = wp.tid()
    x = p[i]
    a = wp.dot(x,right)*zoom + 480.0
    b = 288.0 - wp.dot(x,up)*zoom
    depth = wp.dot(x, wp.cross(right, up))*zoom + 512.0
    speed = int(wp.length(v[i])*30.0)
    for dy in range(-7,9):
        for dx in range(-7,9):
            col = int(a)+dx
            row = int(b)+dy
            r = radius*radius - (float(col)-a)**2.0 - (float(row)-b)**2.0
            if r > 0.0 and col >= 0 and col < W and row >= 0 and row < H:
                key = int((depth+wp.sqrt(r))*128.0)*256 + speed
                wp.atomic_max(z,row,col,key)


@wp.kernel
def smooth(z: wp.array2d(dtype=int), surface: wp.array2d(dtype=float), radius: int):
    y,x = wp.tid()
    center = float(z[y,x]/256)/128.0
    if center > 0.0:
        total = float(0.0)
        count = float(0.0)
        for j in range(-radius,radius+1):
            for i in range(-radius,radius+1):
                d = float(z[wp.clamp(y+j,0,H-1),wp.clamp(x+i,0,W-1)]/256)/128.0
                if wp.abs(center-d)<13.0:
                    total += d
                    count += 1.0
        center = total/count
    surface[y,x] = center


@wp.kernel
def shade(z: wp.array2d(dtype=int), surface: wp.array2d(dtype=float),
          bg: wp.array3d(dtype=wp.uint8), pixels: wp.array3d(dtype=wp.uint8)):
    y,x = wp.tid()
    d = surface[y,x]
    if d == 0.0:
        for k in range(3):
            pixels[y,x,k] = bg[y,x,k]
    else:
        dx = surface[y,wp.max(0,x-1)]-surface[y,wp.min(W-1,x+1)]
        dy = surface[wp.max(0,y-1),x]-surface[wp.min(H-1,y+1),x]
        n = wp.normalize(wp.vec3(dx,dy,2.0))
        light = wp.max(0.0, wp.dot(n,wp.vec3(-0.36,-0.78,0.51)))
        shine = wp.pow(wp.max(0.0,wp.dot(n,wp.vec3(-0.21,-0.45,0.868))),24.0)
        foam = float(z[y,x]%256)/210.0
        rim = 1.0-n[2]
        t = wp.clamp(0.67*light+0.43*foam+0.35*rim,0.0,1.0)
        color = wp.vec3(4.0,46.0,103.0)+t*wp.vec3(24.0,175.0,148.0)
        color += wp.vec3(210.0,110.0,76.0)*(shine+rim*rim*0.6+foam*foam*0.65)
        for k in range(3):
            pixels[y,x,k] = wp.uint8(wp.min(color[k],255.0))


class Tank:
    def __init__(self):
        wp.init()
        wp.set_device("cuda:0")
        self.grid = wp.HashGrid(48,32,24)
        self.z = wp.zeros((H,W),dtype=int)
        self.surface = wp.empty((H,W),dtype=float)
        self.pixels = wp.empty((H,W,3),dtype=wp.uint8)
        self.camera(0.47,0.32)
        self.reset(0)

    def camera(self, yaw, pitch):
        from PIL import Image, ImageDraw
        c,s = math.cos(yaw), math.sin(yaw)
        a,b = math.cos(pitch), math.sin(pitch)
        self.right = wp.vec3(c,0.0,-s)
        self.up = wp.vec3(-s*b,a,-c*b)
        bg = Image.new("RGB",(W,H),"#081424")
        draw = ImageDraw.Draw(bg)

        def point(x,y,z):
            return 480+zoom*(c*x-s*z),288-zoom*(a*y-b*(s*x+c*z))

        X,Y,Z = LIMIT
        zoom = min(180.0, 278.0/(a*Y+b*(abs(s)*X+abs(c)*Z)))
        self.zoom = zoom
        for i in range(21):
            x = X*(i/10-1)
            draw.line([point(x,-Y,-Z),point(x,-Y,Z)],"#183549")
        for i in range(11):
            z = Z*(i/5-1)
            draw.line([point(-X,-Y,z),point(X,-Y,z)],"#183549")
        for x in (-X,X):
            for z in (-Z,Z):
                draw.line([point(x,-Y,z),point(x,Y,z)],"#32556a")
        for y in (-Y,Y):
            draw.line([point(x,y,z) for x,z in [(-X,-Z),(X,-Z),(X,Z),(-X,Z),(-X,-Z)]],"#406a82")
        self.bg = wp.array(np.array(bg),dtype=wp.uint8)

    def reset(self, mode):
        dims = [(20,34,32),(72,8,32),(24,24,24)][mode]
        p = np.indices(dims).reshape(3,-1).T * 0.05
        p += [(-1.85,-1.05,-0.775),(-1.775,-1.05,-0.775),(-0.575,-0.15,-0.575)][mode]
        self.n = len(p)
        self.p = wp.array(p,dtype=wp.vec3)
        self.v = wp.zeros(self.n,dtype=wp.vec3)
        self.pressure = wp.empty(self.n,dtype=float)
        self.acc = wp.empty(self.n,dtype=wp.vec3)
        self.time = 0.0

    def step(self,g=9.8,visc=16.0,brush=(0,0),push=(0,0,0)):
        common = [self.grid.id,self.p]
        for _ in range(STEPS):
            self.grid.build(self.p,R)
            wp.launch(compression,self.n,common+[self.pressure])
            wp.launch(accelerate,self.n,common+[self.v,self.pressure,self.acc,g,visc,
                      self.right,self.up,wp.vec2(*brush),wp.vec3(*push)])
            wp.launch(integrate,self.n,[self.p,self.v,self.acc])
        self.time += DT*STEPS

    def render(self,particles=False):
        self.z.zero_()
        wp.launch(splat,self.n,[self.p,self.v,self.right,self.up,self.zoom,self.zoom*(0.022 if particles else 0.042),self.z])
        wp.launch(smooth,(H,W),[self.z,self.surface,0 if particles else 4])
        wp.launch(shade,(H,W),[self.z,self.surface,self.bg,self.pixels])
        return self.pixels.numpy()
