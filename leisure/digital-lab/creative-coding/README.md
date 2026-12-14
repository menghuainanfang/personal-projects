# Creative Coding

## [叠岭](ridge/index.html)

![暮照](previews/ridge.jpg)

直接打开单文件作品，离线运行。八层山脊由不同尺度的噪声叠加而成，刻线沿山坡偏移。拖动画布或聚焦后按方向键移动日月。「换一幅」只改变种子，「复原」回到封面。

PNG 尺寸为 3840 × 2400。文件名依次记录种子、山势、刻线密度、配色（0 暮照、1 月白、2 松烟）和日月中心距左、上边缘的百分比。

## p5.js 示例

首次运行时，在本目录下载 p5.js 2.4.0。随后双击 [作品浏览入口](index.html)，或直接打开各作品的 `index.html`。

```powershell
Invoke-WebRequest -Uri "https://github.com/processing/p5.js/releases/download/v2.4.0/p5.min.js" -OutFile p5.min.js
```

| 作品 | 官方原稿 | 动手操作 |
| --- | --- | --- |
| 群鸟 | [Flocking](https://github.com/processing/p5.js-website/blob/66189d4de6754d32b3afdc6f89ccc59b8df94d17/src/content/examples/en/13_Classes_And_Objects/03_Flocking/code.js) | 在画布上拖动以生成新成员 |
| 无穷边界 | [Mandelbrot](https://github.com/processing/p5.js-website/blob/66189d4de6754d32b3afdc6f89ccc59b8df94d17/src/content/examples/en/15_Math_And_Physics/05_Mandelbrot/code.js) | 修改 `sketch.js` 里的迭代次数或范围 |
| 六向镜 | [Kaleidoscope](https://github.com/processing/p5.js-website/blob/66189d4de6754d32b3afdc6f89ccc59b8df94d17/src/content/examples/en/07_Repetition/03_Kaleidoscope/code.js) | 在画布上拖出镜像图案 |
| 分枝 | [Recursive Tree](https://github.com/processing/p5.js-website/blob/66189d4de6754d32b3afdc6f89ccc59b8df94d17/src/content/examples/en/07_Repetition/05_Recursive_Tree/code.js) | 左右移动鼠标改变分枝角度 |
| 地形的灰度 | [Noise](https://github.com/processing/p5.js-website/blob/66189d4de6754d32b3afdc6f89ccc59b8df94d17/src/content/examples/en/07_Repetition/04_Noise/code.js) | 改变点阵间距和噪声采样偏移 |

原始 `sketch.js` 来自 [p5.js 示例源码快照](https://github.com/processing/p5.js-website/tree/66189d4de6754d32b3afdc6f89ccc59b8df94d17/src/content/examples/en)，许可证见 [MIT](LICENSE-examples.txt)。[p5.js 2.4.0](https://github.com/processing/p5.js/releases/tag/v2.4.0) 的运行库采用 [LGPL](https://github.com/processing/p5.js/blob/v2.4.0/license.txt)。封面为本机实际画布截图。

五个画布在 Edge 实测，目录链接和窄屏宽度通过检查。下一步可以给六向镜换一套颜色，或在 Mandelbrot 原稿中缩小视域。若想探索 GPU 着色器，可以浏览 [Shadertoy](https://www.shadertoy.com/) 的作品与每个作品声明的许可。
