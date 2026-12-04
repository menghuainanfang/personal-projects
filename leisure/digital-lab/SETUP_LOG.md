# 环境设置记录

2026 年 12 月 4 日完成 V0.1 本机环境初始化。宿主为 Windows 11，使用独立实验目录和既有 WSL2 Ubuntu 24.04。

| 实验 | 配置 |
| --- | --- |
| MMG | 官方 5.8.0 源码，CMake 3.31.6，Ubuntu GCC 13.3。绘图使用 meshio 5.3.5 及 Matplotlib。 |
| Warp | Windows Python 3.13 独立环境，安装 `warp-lang[examples]==1.20.0`。实测驱动 617.14、RTX 4060 Laptop GPU，Warp 报告 CUDA 13.4。 |
| Creative Coding | p5.js 2.4.0 与五个固定到官方源码版本的草图。 |
| Windows Experience | 官方 Flow Launcher 2.1.4 便携版，设置 `Ctrl + Alt + Space`，开机自启和自动更新关闭。 |
| Digital Garden | Quartz 5.4.2，Node.js 24，独立测试库。本地预览绑定 `127.0.0.1:8795`，公式在构建时由 MathJax 排版。 |

[实验状态与结果](LAB_STATUS.md)
