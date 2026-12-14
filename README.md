# 个人项目集

**Digital Universe · [万象](leisure/digital-lab/warp/universe/matter/)**　水、果冻、沙和积雪同时落下。[看动画](leisure/digital-lab/warp/universe/matter/matter.gif) · [下一次创作与新窗口提示词](leisure/digital-lab/README.md#next)

这是我的个人项目与学习实践仓库，分为学科与学习、兴趣与休闲两类。从数学、数据科学和实际问题建模，到个人阅读、日常数据与小工具探索，分别整理各自的目标、实现和成果。

## 分类入口

| 分类 | 内容 | 详细介绍 |
| --- | --- | --- |
| 学科与学习项目 | 课程实践、教材案例、数学学习工具、方法复现与研究准备 | [academic/](academic/) |
| 兴趣与休闲项目 | 个人阅读、生活记录、趣味数据分析、日常工具和数字实验 | [leisure/](leisure/) |

各分类的 README 汇总项目内容、当前状态和使用入口；具体项目的 README 提供运行方法、成果、验证与限制。

## 仓库结构

```text
personal-projects/
├── academic/        学科与学习项目
│   ├── README.md
│   ├── data-science-bookcamp/
│   ├── math-translation-workflow/
│   └── mlp-mesh-prediction/
├── leisure/         兴趣与休闲项目
│   ├── README.md
│   ├── digital-lab/
│   ├── qzone-lab/
│   └── readingos/
├── docs/            共用文档模板
├── .github/         构建工作流与问题模板
├── .gitignore
├── LICENSE
└── README.md
```

## 项目组织

项目按主要用途归类。学科项目侧重概念、方法、实验和可复现成果；兴趣项目侧重个人使用与生活中的探索。各项目独立保存代码、测试和说明，当前状态以分类索引和项目文档为准。

新项目可从 [项目 README 模板](docs/PROJECT_README_TEMPLATE.md) 开始，根据实际规模补充问题、数据来源、运行环境、结果与限制。

## 网格与机器学习学习实践

[机器学习辅助二维变分网格](academic/mlp-mesh-prediction/)统一整理了随机森林练手、X/Q网格预测、直接物理精修，以及60个新问题的泛化、规模和原论文核验。中文总览提供图、算例、理论证明、代码阅读和各轮论文/汇报入口。

当前证据支持有限高斯参数族内的近似与条件初始化收益；分布外误差明显增大，没有“学习X普遍优于Q”的结论。[完整整理版ZIP](downloads/机器学习网格课程设计_泛化与理论整理版.zip)。

项目作为课程与学习实践归档，追加训练暂停。高斯局部收益、更强传统基线、跨场与9409节点负结果均保留，不作为已有实用优势的优化算法介绍。
[近期实验与归档结论](academic/mlp-mesh-prediction/扩展研究/学习实践归档_2026-10-24/) · [原理与文献学习入口](academic/mlp-mesh-prediction/项目导读/06_从实验到原理的学习入口.md)。

## 数据与许可

个人数据和本机配置保留在本地。项目自己的合成数据、模型及可复现实验产物按项目说明归档；第三方材料遵循各自的使用条款。

原创代码和文档采用 [MIT License](LICENSE)，第三方代码、数据和资料保留原有许可。
