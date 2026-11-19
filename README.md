# CoLM Evaluation Guide

本目录是《通用陆面模式 2024：陆面模式评估系统》的 LaTeX 源码，当前修订版本为 2026.11（2026 年 11 月）。

运行 `latexmk` 可生成最新版 `build/CoLM_EvaluationGuide.pdf`。书籍 PDF 为构建产物，不纳入源码仓库。

历史发布文件 `CoLM_EvaluationGuide_20260815.pdf` 和 `CoLM_EvaluationGuide_20260814.pdf` 不代表当前源码版本。

## 构建环境

- XeLaTeX 与 `latexmk`
- BibTeX
- TeX Live 2026；当前成品使用 XeTeX 3.141592653-2.6-0.999998 验证
- 首选字体：Times New Roman、Arial、Courier New；缺失时自动回退到 TeX Gyre 字体

## 构建命令

在本目录执行：

```bash
latexmk
```

清理中间文件：

```bash
latexmk -c
```

完全清理构建目录：

```bash
latexmk -C
```

`.latexmkrc` 已固定 XeLaTeX、完整 BibTeX/交叉引用编译链、构建目录和 PDF 名称。源码通过 `hyperref` 写入中文语言元数据；图件均保留替代文本，供未来切换到稳定的 tagged-PDF 管线。旧版 TeX Live 不作为可复现构建环境。

## 发布前检查

1. `latexmk` 返回成功，且日志中没有未定义引用、未定义文献、缺失图片、`Overfull` 或 `Float too large`。
2. 检查 `build/CoLM_EvaluationGuide.pdf`（或根目录最新版 PDF）的目录、公式、表格、长网址和中英文混排。
3. 确认 OpenBench 版本、数据产品版本、访问日期和案例复现卡与本次发布一致。
4. 归档本次使用的 YAML 配置、软件环境锁文件、输入数据清单及校验值、运行日志和机器可读的来源与处理过程记录。
5. 用 `pdfinfo` 和 `pdffonts` 确认 PDF 含中文语言元数据且所有字体均已嵌入；渲染全书缩略图检查空白页、表格尾页和图件裁切。若改用 tagged-PDF 发布管线，另行验证结构树和阅读顺序。
