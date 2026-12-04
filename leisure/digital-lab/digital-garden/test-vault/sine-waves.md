---
title: 相位如何移动波峰
tags:
  - 数学
---

把相位 $\phi$ 加到自变量上，正弦波的形状保持一致，波峰会在水平方向移动。

$$
f(x)=\sin x,\qquad g(x)=\sin\left(x+\frac{\pi}{3}\right).
$$

![蓝线为正弦曲线，橙色虚线加入了三分之一圆周率的相位偏移](media/phase.png)

```python
import numpy as np

x = np.linspace(0, 2 * np.pi, 300)
y = np.sin(x + np.pi / 3)
```

继续阅读 [[field-notes|实验笔记如何相连]]。全文搜索可以试试“相位标尺”。
