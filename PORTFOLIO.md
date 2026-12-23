# jiniyu · 机器学习项目作品集

> 机器学习从业者。这里是我做过的建模项目与工具——按「含金量」排序，不按时间。
> 本文件是全部 15 个仓库的统一索引；两个精选项目有独立仓库与详细文档，其余 12 个项目的文档与依赖清单收拢在 [data-mining-labs](https://github.com/jiniyu/data-mining-labs) 的 `projects/` 下。

## 精选项目

### 1. [review-helpfulness-modeling](https://github.com/jiniyu/review-helpfulness-modeling)
**网络评论有用性预测** · LightGBM · 数据泄漏对照 · 消融与稳健性分析

不只是报一个 AUC，而是主动验证「这个分数是不是真的」：

- 设计**分层相对标签**，避免绝对票数带来的样本偏差
- 做「数据版本（raw / dedup）× 切分方式（random / text_group / product_group）× 3 个模型」的**三因素泄漏对照**
- 用 `GroupShuffleSplit` 防止正文重复与同一产品跨切分造成的泄漏
- 附消融实验与稳健性检验，结论可追溯到具体实验设置

### 2. [metro-passenger-flow-forecast](https://github.com/jiniyu/metro-passenger-flow-forecast)
**城市轨道交通客流分析与预测** · STL · MAD 稳健统计 · 节假日分段 · 城市聚类

特征工程做得比较扎实的一个项目：

- STL 时序分解 + MAD 稳健统计量识别异常客流
- 用 `chinese_calendar` 把节假日拆成**节前 / 节中 / 节后**三段分别建模
- 手工核验体育赛事与疫情日历，避免把特殊事件误判为噪声
- 异常检测 → 时序预测 → 城市聚类，链条完整，附稳健性检验

## 其余项目

完整文档与依赖清单集中在 [data-mining-labs](https://github.com/jiniyu/data-mining-labs) 的 `projects/<项目名>/`；原独立仓库仍可获取完整源码与数据。

### 风控与用户建模

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [loan-default-prediction](https://github.com/jiniyu/loan-default-prediction) | 贷款违约预测完整 pipeline，四模型对比 + SHAP 解释 + 阈值/ROC-KS 分析。附 [REPRODUCE.md](https://github.com/jiniyu/loan-default-prediction/blob/main/REPRODUCE.md) 说明数据缺口与复现步骤 | DuckDB · LightGBM · XGBoost · SHAP |
| [telco-churn-prediction](https://github.com/jiniyu/telco-churn-prediction) | 电信客户流失，CRISP-DM 全流程可复现建模 | EDA · 特征工程 · SMOTE · 模型评估 |
| [user-segmentation-lab](https://github.com/jiniyu/user-segmentation-lab) | 用户分群：行为数据预处理 + 聚类画像 | 聚类 · 特征画像 |
| [rf-user-interest-classification](https://github.com/jiniyu/rf-user-interest-classification) | 随机森林用户兴趣分类，合成数据完整案例 | RandomForest · 决策树对照 |

### 时序与优化

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [social-posting-time-optimization](https://github.com/jiniyu/social-posting-time-optimization) | 社交媒体发布时间优化，避免随机切分的时间泄漏 | 时序划分 XGBoost · 滚动回测 · Prophet |
| [data-mining-labs](https://github.com/jiniyu/data-mining-labs) | 六个数据挖掘实验合集 + 上述 12 个项目的文档收拢 | 随机森林 · 聚类 · 贝叶斯 · 神经网络 · 文本挖掘 |

### 文本挖掘

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [hotel-review-mining](https://github.com/jiniyu/hotel-review-mining) | 酒店评论挖掘：自动化 EDA + 关联规则 + 协同过滤 | Apriori · Jaccard · 负面评论词云 |
| [douyin-youth-emotion-analysis](https://github.com/jiniyu/douyin-youth-emotion-analysis) | 抖音年轻人情绪聚合分析与图表（展示型仓库，仅含脚本与聚合结果，不含原始数据） | 情绪分析 · 聚合统计 |

### 可视化

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [bike-sales-dashboard](https://github.com/jiniyu/bike-sales-dashboard) | Python 指标聚合 + ECharts 8 组件经营数据大屏，生成后浏览器直接打开 | Python · ECharts · HTML |
| [data-viz-gallery](https://github.com/jiniyu/data-viz-gallery) | 10 类 Matplotlib 图表，含中文字体与词云处理 | Matplotlib · Seaborn · WordCloud |

### 工具与 Skill

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [steam-review-crawler](https://github.com/jiniyu/steam-review-crawler) | Steam 评论采集 Skill：按日期 / 版本段采样、限速桶、断点续抓，26 列结构化字段 | Steam Web API · Python |
| [deckkit-slides](https://github.com/jiniyu/deckkit-slides) | 参数化学术汇报版式内核：12 栏栅格、三线表、森林图、中西文逐字量宽与溢出自检 | python-pptx · PIL |
| [leakage-audit](https://github.com/jiniyu/leakage-audit) | 通用时间/分组泄漏审计器：截止后编辑检查、随机 vs 留一分组对照、可疑特征消融与收缩校准 | Python · LightGBM · ECE |

## 关于复现

- 主要仓库的依赖版本已锁定在各自的 `requirements.txt`，在 Python 3.13 / macOS arm64 上实测通过。
- `loan-default-prediction` 的数据缺口与两套复现方案见 [REPRODUCE.md](https://github.com/jiniyu/loan-default-prediction/blob/main/REPRODUCE.md)。
- 部分仓库的原始数据集受提供方权利限制不入库，仓库内附聚合结果或脱敏/合成样本；具体说明见各仓库的数据文档。

## 技能栈

Python · pandas · numpy · Polars · DuckDB · scikit-learn · LightGBM · XGBoost · SHAP · Matplotlib · Seaborn · ECharts · 时序分析（STL / Prophet）· 聚类 · 关联规则 · 中文文本处理

## 联系

GitHub: [@jiniyu](https://github.com/jiniyu)
