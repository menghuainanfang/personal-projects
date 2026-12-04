# MMG 网格重构

![原始网格、各向同性网格和各向异性网格的对比](example/comparison.png)

| 方案 | 顶点 | 三角形 |
| --- | ---: | ---: |
| 官方初始网格 | 7,605 | 14,826 |
| 各向同性，`-hsiz 0.36` | 2,061 | 3,897 |
| 各向异性，轴向目标长度 0.18 与 0.64 | 2,384 | 4,481 |
| 官方标量度量场 | 4,689 | 9,173 |

用 MMG 5.8.0 构建 `mmg2d_O3` 并加入 PATH。V0.1 在 WSL2 上用 GCC、Make 和 CMake 构建；Windows 原生也可以用相应的 C/C++ 工具链。将官方教程的 `hole.mesh` 放到 `example/`，可选的标量度量 `hole.sol` 放到 `example/metric/`。从本目录执行：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install meshio==5.3.5 matplotlib
mkdir -p example/metric
python compare.py --prepare-metric
(cd example && mmg2d_O3 hole.mesh -hsiz 0.36 -out isotropic.mesh)
(cd example && mmg2d_O3 hole.mesh -sol metric/axis-aligned.sol -out anisotropic.mesh)
python compare.py
```

各向异性重构使用正定矩阵规定两个方向上的尺度。Medit 的 `.mesh` 保存几何与连通关系，`.sol` 保存顶点上的标量或矩阵度量，二维矩阵按 M11、M12、M22 输入。MMG 能拆分、折叠和交换边，典型的变分移动网格通过重定位节点适应网格并保持连通关系。对比图来自点和三角形，边界约束等完整元数据以 MMG 网格文件为准。

[MMG 5.8.0](https://github.com/MmgTools/mmg/releases/tag/v5.8.0) · [构建与安装](https://mmgtools.org/) · [示例与下载](https://mmgtools.org/tutorials/tutorials_mmg2d_mesh_adaptation.html)
