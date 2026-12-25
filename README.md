# jiniyu · 机器学习项目合集

这个仓库是全部机器学习项目的统一入口。原有 6 个数据挖掘实验的代码、数据与报告在这里，另外 11 个建模与分析项目的完整源码收在 `projects/<项目名>/` 下，对应独立仓库已归档，原链接和提交历史仍可访问。3 个 Skill 保持独立仓库维护，`projects/` 下仅保留 README 索引。分类索引见 [PORTFOLIO.md](PORTFOLIO.md)。

## 目录结构

```
├── src/<实验>/                # 原有 6 个数据挖掘实验（代码 + 数据 + 文档）
├── projects/<项目名>/         # 11 个建模项目的完整源码 + README + 依赖清单，以及 3 个 Skill 的 README 索引
├── data/sample/<实验>/         # 原有实验配套数据
├── docs/<实验>/                # 原有实验报告内容
├── results/<实验>/             # 原有实验预生成结果
└── requirements.txt            # 原有 6 个实验的依赖
```

## 收录的项目（projects/）

| 项目 | 说明 | 原仓库 |
|---|---|---|
| [review-helpfulness-modeling](projects/review-helpfulness-modeling/README.md) | 网络评论有用性预测：分层相对标签、泄漏对照、消融与稳健性分析 | [GitHub](https://github.com/jiniyu/review-helpfulness-modeling) |
| [metro-passenger-flow-forecast](projects/metro-passenger-flow-forecast/README.md) | 城市轨道交通客流分析与预测：STL、MAD 异常识别、节假日分段 | [GitHub](https://github.com/jiniyu/metro-passenger-flow-forecast) |
| [loan-default-prediction](projects/loan-default-prediction/README.md) | 贷款违约预测：四模型 + SHAP + 阈值/ROC-KS | [GitHub](https://github.com/jiniyu/loan-default-prediction) |
| [telco-churn-prediction](projects/telco-churn-prediction/README.md) | 电信客户流失：CRISP-DM 全流程 | [GitHub](https://github.com/jiniyu/telco-churn-prediction) |
| [user-segmentation-lab](projects/user-segmentation-lab/README.md) | 用户行为分群：KMeans 画像 | [GitHub](https://github.com/jiniyu/user-segmentation-lab) |
| [rf-user-interest-classification](projects/rf-user-interest-classification/README.md) | 随机森林用户兴趣分类（合成数据） | [GitHub](https://github.com/jiniyu/rf-user-interest-classification) |
| [social-posting-time-optimization](projects/social-posting-time-optimization/README.md) | 发布时间优化：时序划分 + 滚动回测 + Prophet | [GitHub](https://github.com/jiniyu/social-posting-time-optimization) |
| [hotel-review-mining](projects/hotel-review-mining/README.md) | 酒店评论挖掘：EDA / Apriori / Jaccard | [GitHub](https://github.com/jiniyu/hotel-review-mining) |
| [douyin-youth-emotion-analysis](projects/douyin-youth-emotion-analysis/README.md) | 抖音年轻人情绪聚合分析（展示型） | [GitHub](https://github.com/jiniyu/douyin-youth-emotion-analysis) |
| [bike-sales-dashboard](projects/bike-sales-dashboard/README.md) | ECharts 经营数据大屏 | [GitHub](https://github.com/jiniyu/bike-sales-dashboard) |
| [data-viz-gallery](projects/data-viz-gallery/README.md) | 10 类 Matplotlib 图表 | [GitHub](https://github.com/jiniyu/data-viz-gallery) |
| [steam-review-crawler](projects/steam-review-crawler/README.md) | Steam 评论采集 Skill（22/26 列） | [GitHub](https://github.com/jiniyu/steam-review-crawler) |
| [deckkit-slides](projects/deckkit-slides/README.md) | 参数化学术汇报版式内核 | [GitHub](https://github.com/jiniyu/deckkit-slides) |
| [leakage-audit](projects/leakage-audit/README.md) | 时间/分组泄漏审计器 | [GitHub](https://github.com/jiniyu/leakage-audit) |

> 前 11 个项目的 `projects/<项目名>/` 下是原仓库的完整源码、README 与依赖清单，可在本仓库内直接查看和复现，对应原仓库已归档并只读，提交历史与链接保留。最后 3 个 Skill 仍在独立仓库维护，本目录只存 README 索引。部分原始数据集受提供方权利限制不入库，说明见各项目 README。

---

# 数据挖掘实验合集（6 个算法主题）

覆盖决策树 / 随机森林、KMeans 与层次聚类、朴素贝叶斯与贝叶斯网络、BP 神经网络与 LSTM、文本预处理与文本挖掘、租房决策回归六个实验。每个实验都保留「课程代码修改版 + 运行脚本 + 实验报告内容 + 报告生成脚本」四层结构，适合作为数据挖掘算法对照学习的材料。

## 练习数据 · 查看 / 下载

每个实验的数据放在 `data/sample/<实验名>/` 下，脚本以相对脚本位置推导实验根目录。数据均为公开数据集或课程示例数据：广告点击、幸福度调查、信贷记录、聚类示例、古诗与影评、糖尿病、股票行情、新闻语料、餐饮评论、租房房源。**`comment.csv` 中的手机号已脱敏。**

> 随仓库附带的数据均已脱敏、合成或来自公开数据集，不含任何个人身份信息、密钥或隐私内容。字段字典、数据来源与许可见 [`docs/DATA.md`](docs/DATA.md)。

## 运行 / 使用

### 环境准备

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 运行步骤

```bash
# 以随机森林实验为例（其余实验同理）
python src/forest/run_experiments.py

# 贝叶斯实验
python src/bayes/run_naive_bayes.py
python src/bayes/run_bayesian_network.py

# 文本挖掘实验
python src/textmining/run_preprocess.py
python src/textmining/run_mining.py
python src/textmining/run_news.py
```

> 脚本已把原先硬编码的本机绝对路径改为按脚本位置推导的相对路径；数据集请保持在 `data/sample/<实验名>/` 下。

## 结果摘要

各实验预生成结果见 `results/<实验>/`，实验报告正文与生成脚本见 `docs/<实验>/`。六个实验的算法覆盖：分类决策树 / 回归决策树 / 随机森林、KMeans / KMeans++ / 层次聚类、多项式与伯努利朴素贝叶斯 / 贝叶斯网络、BP 神经网络 / LSTM 股价预测、文本预处理 / 词云 / 新闻分类、租房决策回归。

## 复现与注意事项

- **`textmining` 实验的部分语料未随仓库分发**：`明朝那些事儿.txt`（版权图书）、`simhei.ttf`（字体文件）、`news_data.txt`（9.5MB 新闻语料）已排除，获取方式见 `docs/DATA.md`。缺少这些文件时对应环节会跳过或报错，其余环节不受影响。
- `housing` 的链家数据为 **GBK 编码**，脚本已按此读取；用其他工具打开请注意编码。
- `forest` 实验的原始脚本指向已失效的旧目录，已改为项目内相对路径。
- 部分实验依赖较重（`pgmpy` 贝叶斯网络、`tensorflow` LSTM），未安装时对应脚本无法运行，其余实验不受影响。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。原始数据权利归原提供方所有；第三方库与数据集请遵守各自许可与引用要求。
