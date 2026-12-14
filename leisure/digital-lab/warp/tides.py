"""Two stellar disks on a parabolic flyby. Run from the Warp environment."""
import math


import imageio_ffmpeg
import numpy as np
from PIL import Image
import warp as wp

N = 524288
W, H = 1280, 720
Q = 2.4
EPS2 = 0.0121
FRAMES = 360
STEPS = 16
START, END = -12.0, 16.0
DT = (END - START) / ((FRAMES - 1) * STEPS)


def orbit(t):
    # Equal unit masses, G = 1. Barker's equation gives the relative orbit.
    u = 2 * math.sinh(math.asinh(1.5 * t / Q**1.5) / 3)
    c = 0.5 * Q * np.array([1-u*u, 2*u, 0.0])
    v = np.array([-u, 1.0, 0.0]) / (math.sqrt(Q) * (1 + u*u))
    return c, v


def disks():
    rng = np.random.default_rng(42)
    c, v = orbit(START)
    angle = rng.uniform(0, 2*np.pi, N)
    radius = 0.06 + 1.54 * rng.random(N)**0.85
    speed = radius / (radius**2 + EPS2)**0.75
    side = np.repeat([1, -1], N//2)
    tilt = np.where(side > 0, 0.29, -0.48)

    def rotate(x, y):
        return np.column_stack((x, y*np.cos(tilt), y*np.sin(tilt)))

    pos = rotate(radius*np.cos(angle), radius*np.sin(angle))
    vel = rotate(-speed*np.sin(angle), speed*np.cos(angle))
    return pos + side[:, None]*c, vel + side[:, None]*v


@wp.func
def gravity(r: wp.vec3):
    inv = 1.0 / wp.sqrt(wp.dot(r, r) + EPS2)
    return -r * inv * inv * inv


@wp.kernel
def advance(p: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3),
            centers: wp.array(dtype=wp.vec3), frame: int):
    i = wp.tid()
    x = wp.vec3(p[i])
    u = wp.vec3(v[i])
    for j in range(STEPS):
        c = centers[frame*STEPS+j]
        x += u * (0.5*DT)
        u += (gravity(x-c) + gravity(x+c)) * DT
        x += u * (0.5*DT)
    p[i] = x
    v[i] = u


@wp.kernel
def project(p: wp.array(dtype=wp.vec3), counts: wp.array2d(dtype=wp.vec2),
            scale: float):
    i = wp.tid()
    x = p[i]
    a = int(float(W)*0.5 + scale*(0.8*x[0]+0.6*x[1]))
    b = int(float(H)*0.5 - scale*(-0.42*x[0]+0.56*x[1]+0.714*x[2]))
    if a >= 0 and a < W and b >= 0 and b < H:
        if i < N//2:
            wp.atomic_add(counts, b, a, wp.vec2(1.0, 0.0))
        else:
            wp.atomic_add(counts, b, a, wp.vec2(0.0, 1.0))


@wp.kernel
def develop(counts: wp.array2d(dtype=wp.vec2), rgb: wp.array3d(dtype=wp.uint8)):
    b, a = wp.tid()
    light = counts[b,a]*0.16
    for j in range(-3,4):
        for i in range(-3,4):
            y = wp.clamp(b+j, 0, H-1)
            x = wp.clamp(a+i, 0, W-1)
            light += counts[y,x]*(0.065*wp.exp(-0.38*float(i*i+j*j)))
    col = wp.vec3(0.17,0.56,1.5)*light[0] + wp.vec3(1.5,0.48,0.12)*light[1]
    for k in range(3):
        rgb[b,a,k] = wp.uint8(5.0+float(k*k)*2.0+240.0*(1.0-wp.exp(-col[k])))


def main():
    wp.init()
    with wp.ScopedDevice("cuda:0"):
        p, v = [wp.array(a, dtype=wp.vec3) for a in disks()]
        centers = wp.array([orbit(START+(i+0.5)*DT)[0]
                            for i in range((FRAMES-1)*STEPS)], dtype=wp.vec3)
        counts = wp.zeros((H,W), dtype=wp.vec2)
        rgb = wp.empty((H,W,3), dtype=wp.uint8)
        video = imageio_ffmpeg.write_frames("tides.mp4", (W,H), fps=30,
                                            codec="libx264", quality=9)
        video.send(None)
        try:
            for f in range(FRAMES):
                if f:
                    wp.launch(advance, N, [p,v,centers,f-1])
                t = START + f*STEPS*DT
                scale = 555 / math.sqrt(19 + (0.38 if t < 0 else 1.65)*t*t)
                counts.zero_()
                wp.launch(project, N, [p,counts,scale])
                wp.launch(develop, (H,W), [counts,rgb])
                pixels = rgb.numpy()
                video.send(pixels)
                if f in (0, 154, 210, 260, 310, 359):
                    assert np.isfinite(p.numpy()).all()
                    Image.fromarray(pixels).save(f"tides-{f}.jpg", quality=95)
                    print(f, t, counts.numpy().sum()/N, flush=True)
        finally:
            video.close()


if __name__ == "__main__":
    main()
