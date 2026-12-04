# NVIDIA Warp GPU 仿真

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
