# NVIDIA Warp GPU 仿真

## [Digital Universe · 万象](universe/matter/)

四种材料，同步落下。[观看动画](universe/matter/matter.gif) · [下一次创作](../README.md#next)

## [Digital Universe · 潮池](universe/)

在三维水槽中模拟溃坝、浅池和水团坠落。拖动搅水，调整重力与黏性，录制 MP4。

## 双星潮汐

[观看 12 秒动画](tides-preview.mp4) · [模拟源码](tides.py)

![两个星盘从接近到分离的六帧投影](tides.jpg)

蓝、橙两色分别标记两个初始星盘。约第 5 秒两颗中心天体距离最近，接着星盘外缘被拉成长弧。第 7 秒可见两条交错的潮汐尾，镜头随后拉远。亮度反映投影密度，颜色只标记来源。

两个等质量中心沿抛物线轨道运动，取 G 和每个中心的质量为 1，近心距离为 2.4。每个倾斜星盘含 262,144 个无质量示踪粒子。粒子只受两中心的软化引力，软化长度为 0.11。模型忽略盘内自引力和粒子对中心的反作用，适合观察一次掠过造成的形变。

在下方 Warp 环境中运行以下命令。程序用 CUDA 推进轨道、投影和着色，输出 1280 × 720 的 tides.mp4 与六张静帧。每帧间隔用 16 个漂移–踢–漂移子步推进。RTX 4060 Laptop GPU 实跑得到 360 帧，抽查第 0、154、210、260、310、359 帧，粒子坐标均有限，投影计数均为 524,288。

```powershell
.\.venv\Scripts\python.exe -m pip install imageio-ffmpeg==0.8.2 pillow
.\.venv\Scripts\python.exe tides.py
```

## 环境与官方示例


![官方颗粒碰撞模拟的三个时刻](particle-frames.png)

V0.1 在 RTX 4060 Laptop GPU 上运行官方 DEM，得到 48 帧、每帧 65,536 个粒子位置。CPU 与 GPU 都通过了 1,024 个平方值的检查。官方 N-body 则用 16,384 个粒子打开三维动画。

在 Windows PowerShell 进入本目录。先用 `nvidia-smi` 核对驱动和显存，再创建独立环境。Warp 1.20.0 的默认 Windows GPU wheel 基于 CUDA 13.4，官方安装文档列有驱动最低要求和 CUDA 12 兼容 wheel。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install 'warp-lang[examples]==1.20.0'
.\.venv\Scripts\python.exe verify_devices.py
.\.venv\Scripts\python.exe -m warp.examples.core.example_dem --device cuda:0 --num-frames 48 --stage-path particles.usd
```

配置完成后可以双击 [play-nbody.cmd](play-nbody.cmd)。其他值得试的方向有 APIC 流体、混合弹性和可微形状优化。

[Warp 1.20.0](https://github.com/NVIDIA/warp/releases/tag/v1.20.0) · [安装与驱动要求](https://nvidia.github.io/warp/latest/user_guide/installation.html) · [示例源码](https://github.com/NVIDIA/warp/tree/v1.20.0/warp/examples)
