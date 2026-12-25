# jiniyu · 机器学习项目作品集

> 机器学习从业者。这里是我做过的建模项目与工具，按含金量排序，不按时间。
> 本文件是全部项目的统一索引。6 个数据挖掘实验与 11 个建模与分析项目的完整源码都收在 [data-mining-labs](https://github.com/jiniyu/data-mining-labs)，对应 11 个独立仓库已归档；3 个 Skill 保持独立仓库维护，其中两个精选项目在此单列说明。

## 精选项目

### 1. [review-helpfulness-modeling](projects/review-helpfulness-modeling/README.md)
**网络评论有用性预测** · LightGBM · 数据泄漏对照 · 消融与稳健性分析

不只看 AUC，还验证分数是否可信：

- 设计**分层相对标签**，避免绝对票数带来的样本偏差
- 做数据版本（raw / dedup）乘切分方式（random / text_group / product_group）乘 3 个模型的**三因素泄漏对照**
- 用 `GroupShuffleSplit` 防止正文重复与同一产品跨切分造成的泄漏
- 附消融实验与稳健性检验，结论可追溯到具体实验设置

### 2. [metro-passenger-flow-forecast](projects/metro-passenger-flow-forecast/README.md)
**城市轨道交通客流分析与预测** · STL · MAD 稳健统计 · 节假日分段 · 城市聚类

特征工程做得比较扎实的一个项目：

- STL 时序分解 + MAD 稳健统计量识别异常客流
- 用 `chinese_calendar` 把节假日拆成节前、节中、节后三段分别建模
- 手工核验体育赛事与疫情日历，避免把特殊事件误判为噪声
- 异常检测、时序预测、城市聚类，链条完整，附稳健性检验

## 其余项目

完整源码、文档与依赖清单集中在 [data-mining-labs](https://github.com/jiniyu/data-mining-labs) 的 `projects/<项目名>/`；原独立仓库已归档，仍可查看提交历史。

### 风控与用户建模

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [loan-default-prediction](projects/loan-default-prediction/README.md) | 贷款违约预测完整 pipeline，四模型对比 + SHAP 解释 + 阈值/ROC-KS 分析。附 [REPRODUCE.md](projects/loan-default-prediction/REPRODUCE.md) 说明数据缺口与复现步骤 | DuckDB · LightGBM · XGBoost · SHAP |
| [telco-churn-prediction](projects/telco-churn-prediction/README.md) | 电信客户流失，CRISP-DM 全流程可复现建模 | EDA · 特征工程 · SMOTE · 模型评估 |
| [user-segmentation-lab](projects/user-segmentation-lab/README.md) | 用户分群：行为数据预处理 + 聚类画像 | 聚类 · 特征画像 |
| [rf-user-interest-classification](projects/rf-user-interest-classification/README.md) | 随机森林用户兴趣分类，合成数据完整案例 | RandomForest · 决策树对照 |

### 时序与优化

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [social-posting-time-optimization](projects/social-posting-time-optimization/README.md) | 社交媒体发布时间优化，避免随机切分的时间泄漏 | 时序划分 XGBoost · 滚动回测 · Prophet |
| [data-mining-labs](https://github.com/jiniyu/data-mining-labs) | 六个数据挖掘实验合集 + 11 个建模项目的完整源码，以及 3 个 Skill 的 README 索引 | 随机森林 · 聚类 · 贝叶斯 · 神经网络 · 文本挖掘 |

### 文本挖掘

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [hotel-review-mining](projects/hotel-review-mining/README.md) | 酒店评论挖掘：自动化 EDA + 关联规则 + 协同过滤 | Apriori · Jaccard · 负面评论词云 |
| [douyin-youth-emotion-analysis](projects/douyin-youth-emotion-analysis/README.md) | 抖音年轻人情绪聚合分析与图表（展示型项目，仅含脚本与聚合结果，不含原始数据） | 情绪分析 · 聚合统计 |

### 可视化

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [bike-sales-dashboard](projects/bike-sales-dashboard/README.md) | Python 指标聚合 + ECharts 8 组件经营数据大屏，生成后浏览器直接打开 | Python · ECharts · HTML |
| [data-viz-gallery](projects/data-viz-gallery/README.md) | 10 类 Matplotlib 图表，含中文字体与词云处理 | Matplotlib · Seaborn · WordCloud |

### 工具与 Skill

| 项目 | 做了什么 | 技术栈 |
|---|---|---|
| [steam-review-crawler](https://github.com/jiniyu/steam-review-crawler) | Steam 评论采集 Skill：按日期 / 版本段采样、限速桶、断点续抓，26 列结构化字段 | Steam Web API · Python |
| [deckkit-slides](https://github.com/jiniyu/deckkit-slides) | 参数化学术汇报版式内核：12 栏栅格、三线表、森林图、中西文逐字量宽与溢出自检 | python-pptx · PIL |
| [leakage-audit](https://github.com/jiniyu/leakage-audit) | 通用时间/分组泄漏审计器：截止后编辑检查、随机 vs 留一分组对照、可疑特征消融与收缩校准 | Python · LightGBM · ECE |

## 关于复现

- 各项目的依赖版本已锁定在各自的 `requirements.txt`，在 Python 3.13 / macOS arm64 上实测通过。
- `loan-default-prediction` 的数据缺口与两套复现方案见 [REPRODUCE.md](projects/loan-default-prediction/REPRODUCE.md)。
- 部分项目的原始数据集受提供方权利限制不入库，附聚合结果或脱敏样本，具体说明见各项目 README。

## 技能栈

Python · pandas · numpy · Polars · DuckDB · scikit-learn · LightGBM · XGBoost · SHAP · Matplotlib · Seaborn · ECharts · 时序分析（STL / Prophet）· 聚类 · 关联规则 · 中文文本处理

## 联系

GitHub: [@jiniyu](https://github.com/jiniyu)
