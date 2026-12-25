# 抖音年轻人情绪分析（内容洞察）

围绕短视频评论数据的情绪分析项目：情绪主类识别 → 前因后果链挖掘 → 应对方式结构 → 日型 / 星期 / 假期 / 24 小时多维切分 → 供给与讨论错配 → 图表与报告生成。附一个「卖点与人群匹配」延伸方向。**本仓库只含代码、聚合结果与报告，不含原始数据。**

## 目录结构

```
├── src/analysis/             # 情绪挖掘、前因后果、多维切分脚本
├── src/extension/            # 卖点与人群匹配延伸脚本
├── src/make_figs.py          # 15 张图表生成
├── src/build/                # PPT 构建与预览脚本
├── results/                  # 聚合统计结果（CSV / JSON / XLSX）
├── figures/                  # 15 张 SVG 图表
├── docs/                     # 5 份分析报告与项目档案
└── requirements.txt
```

## 练习数据 · 查看 / 下载

**本仓库不附带任何原始数据。** 原始评论明细数据不在本机，脚本为「只写不读」结构——读取的是外部数据源，输出的是聚合统计。仓库内 `results/` 下的 CSV / JSON / XLSX 均为**聚合统计结果**（情绪计数、占比、代表词、时段分布），不含任何评论原文、用户昵称或账号信息。

> 随仓库附带的数据均已脱敏、合成或来自公开数据集，不含个人身份信息、密钥或隐私内容。字段字典、数据来源与许可见 [`docs/DATA.md`](docs/DATA.md)。

## 运行 / 使用

### 环境准备

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 运行步骤

```bash
python src/analysis/mine.py       # 情绪挖掘
python src/analysis/mine2.py      # 前因后果链
python src/analysis/more_dims.py  # 多维切分
python src/analysis/time_deep.py  # 时段深挖
python src/make_figs.py           # 生成图表
```

> ⚠️ **脚本无法直接运行**：这些脚本的数据输入路径指向本机已不存在的原始数据文件。运行前需先按 `docs/DATA.md` 准备同结构的数据，并修改脚本顶部的数据路径常量。仓库内的 `results/` 与 `figures/` 可直接查看分析结论。

## 结果摘要

分析结论见 `docs/` 下 5 份报告：综合分析报告、前因后果分析报告、资源视角延伸报告、PPT 图表一览、卖点与人心课堂报告。核心结果：识别 6 类主情绪（抑郁低落、治愈向上、学业职场、焦虑、压力疲惫等），构建「情绪 → 成因 → 解法」链条，并按日型 / 星期 / 假期 / 24 小时双线切分供给与讨论的错配。

## 复现与注意事项

- **数据缺口是本仓库的主要限制**：没有原始数据，脚本无法端到端复现；`results/` 与 `figures/` 是历史运行的产物，可直接查看。
- `results/` 中的代表词为词频统计结果，不含评论原文；如需补充真实语料，请自行完成脱敏。
- 部分脚本依赖 `python-pptx` 生成演示文稿，未安装时跳过该环节。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。原始数据权利归原提供方所有；第三方库与数据集请遵守各自许可与引用要求。
