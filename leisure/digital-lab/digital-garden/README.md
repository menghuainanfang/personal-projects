# Digital Garden

V0.1 用 Quartz 5.4.2 和独立 [测试库](test-vault/) 验证了三篇笔记。样本包含公式、代码块、图片、交叉链接和 Mermaid。

## 本地预览

在本目录准备 Node.js 22.22 或更新版本、npm 10.9.2 或更新版本，以及 Python 3。Windows PowerShell 中执行：

```powershell
git clone --depth 1 --branch v5.4.2 https://github.com/jackyzha0/quartz.git quartz
npm --prefix quartz ci
.\build.cmd
.\preview.cmd
```

预览地址为 `http://127.0.0.1:8795/`。改动 `test-vault` 后重新构建并刷新页面。命令窗口按 Ctrl+C 结束本地服务。

## 两条路线

| 功能 | Quartz 5 | Obsidian Digital Garden |
| --- | --- | --- |
| 数学、代码与 Mermaid | KaTeX 或 MathJax、语法高亮、Mermaid | MathJax、代码高亮、Mermaid |
| 链接和搜索 | 回链、交互图谱、全文索引 | 回链、图谱、全文搜索 |
| 主题 | YAML 配字体与色板，也可用主题插件 | Obsidian 主题变量和自定义 CSS |
| 本地验证 | 从 Markdown 目录直接构建，本轮实测 | 从独立 Obsidian 测试库用插件导出到 Eleventy 模板，本轮调研 |

[Quartz 文档](https://quartz.jzhao.xyz/features/) · [Obsidian Digital Garden 插件](https://community.obsidian.md/plugins/digitalgarden) · [本地导出](https://github.com/oleeskild/obsidian-digital-garden)
