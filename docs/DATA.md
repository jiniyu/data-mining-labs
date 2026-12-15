# 数据来源与处理说明

## 数据来源

六个实验分别使用以下数据：
- **forest**：广告点击日志（`raw_sample1.csv`、`ad_feature.csv`）、幸福度调查（`happiness_train_abbr.csv`）、信贷记录（`train_public.csv`）——均为公开赛题数据，字段已匿名化。
- **cluster**：KMeans / KMeans++ / 层次聚类教学示例数据。
- **bayes**：古诗题材（`poem.csv`）、电影评论（`film.csv`）、印度糖尿病（`Indian diabetes.csv`，公开医学数据集）。
- **neural**：股票行情数据（`daoqiongsi.csv`，公开行情口径）。
- **textmining**：新闻分类语料、新闻正文语料、餐饮评论（`comment.csv`）、公开报告文本、停用词表。
- **housing**：杭州租房房源数据（`链家租房数据.csv`，GBK 编码），字段为城市、行政区、商圈、小区、厅室数、面积、装修、租金、整租、朝向、楼层、电梯、车位、水电燃气采暖——**不含房源联系方式**。

## 随仓库附带的数据文件

| 文件 | 规模 | 大小 |
|---|---|---|
| `data/sample/forest/raw_sample1.csv` | 广告点击日志 | 1.2 MB |
| `data/sample/forest/ad_feature.csv` | 广告特征 | 29.8 MB |
| `data/sample/forest/happiness_train_abbr.csv` | 幸福度调查 | 919 KB |
| `data/sample/forest/train_public.csv` | 信贷记录 | 2.0 MB |
| `data/sample/cluster/kmeans.csv` | KMeans 示例 | 60 KB |
| `data/sample/cluster/kmeans++.csv` | KMeans++ 示例 | 882 KB |
| `data/sample/cluster/层次聚类data.csv` | 层次聚类示例 | 572 KB |
| `data/sample/bayes/poem.csv` | 古诗语料 | 67 KB |
| `data/sample/bayes/film.csv` | 影评语料 | 5.5 MB |
| `data/sample/bayes/Indian diabetes.csv` | 糖尿病数据 | 23 KB |
| `data/sample/neural/daoqiongsi.csv` | 股票行情 | 868 KB |
| `data/sample/textmining/comment.csv` | 餐饮评论 | 994 KB |
| `data/sample/textmining/news_classification.txt` | 新闻分类语料 | 4.6 MB |
| `data/sample/textmining/二十大报告.txt` | 公开报告文本 | 43 KB |
| `data/sample/textmining/cn_stopwords.txt` | 中文停用词 | 5 KB |
| `data/sample/textmining/stopwords.txt` | 停用词表 | 17 KB |
| `data/sample/housing/链家租房数据.csv` | 租房房源（GBK） | 284 KB |

## 字段字典

各实验数据字段差异较大，完整列名以数据文件表头为准。核心字段如下：

**forest** — `user, time_stamp, adgroup_id, pid, nonclk, clk`（点击日志）；`adgroup_id, cate_id, campaign_id, customer, brand, price`（广告特征）；`happiness` 为幸福度目标，配套人口学与收入字段；`loan_id, user_id, total_loan, interest, monthly_payment, class, employer_type, industry, work_year, house_exist, issue_date` 等（信贷记录）。

**cluster** — `ID, Sex, Marital status, Age, Education, Income, Occupation, Settlement size`（KMeans 示例）；`CUST_ID, BALANCE, PURCHASES, ...`（信用卡行为）；`qid, text_a`（文本对）。

**bayes** — `label, category, content`（古诗）；`label, comment`（影评）；`Pregnancies, Glucose, BloodPressure, SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age, Outcome`（糖尿病）。

**neural** — `公司代码, 证券代码, 指数代码, 交易日期, 昨收盘, 开盘价, 最高价, 最低价, 收盘价, 成交量, 涨跌幅`（股票行情）。

**textmining** — `label, comment`（餐饮评论，制表符分隔）；新闻语料为「标题 + 类别」制表符分隔。

**housing** — `城市, 行政区, 商圈, 小区, 房屋厅室数, 房间面积, 是否精装修, 租金, 是否整租, 朝向, 楼层, 电梯, 车位, 用水, 用电, 燃气, 采暖`。

## 处理方式

各实验流程独立：数据读取与清洗 → 特征构造 → 算法建模 → 评估与可视化 → 输出结果表与实验报告。文本实验额外包含分词、停用词过滤与词云生成。

## 使用注意事项

- **`textmining/comment.csv` 中检出的手机号已脱敏**；如使用自备评论数据，请先完成脱敏。
- **未随仓库分发的文件**：`明朝那些事儿.txt`（版权图书）、`simhei.ttf`（字体）、`news_data.txt`（9.5MB 新闻语料）。词云环节需要中文字体，可自行安装系统字体并在脚本内指定路径。
- `housing/链家租房数据.csv` 为 **GBK 编码**，用其他工具打开请注意编码。
- 各实验数据来自公开赛题或课程示例，仅供学习与练习，不得商用。

## 隐私与合规

- 仓库内只有源代码、文档、聚合统计结果与已脱敏/合成的练习数据；不含原始明细、密钥、身份信息或临时缓存。
- 整理时已移除源文件中的姓名、学号、本机绝对路径等标识；所有路径改为项目内相对路径。
- 使用课程 / 竞赛 / 第三方数据时，请先向提供方取得授权并遵守其许可与引用要求。
- 若自备数据含用户生成内容（评论、账号、联系方式），请自行完成脱敏后再运行。

> 缺少上述未分发文件时，`textmining` 的部分环节（词云、新闻正文处理）会跳过或报错，其余实验可正常运行。
