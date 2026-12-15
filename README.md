# 数据挖掘实验合集（6 个算法主题）

覆盖决策树 / 随机森林、KMeans 与层次聚类、朴素贝叶斯与贝叶斯网络、BP 神经网络与 LSTM、文本预处理与文本挖掘、租房决策回归六个实验。每个实验都保留「课程代码修改版 + 运行脚本 + 实验报告内容 + 报告生成脚本」四层结构，适合作为数据挖掘算法对照学习的材料。

## 目录结构

```
├── src/<实验>/run_*.py          # 各实验运行脚本
├── src/<实验>/code/*.py         # 课程代码修改版
├── data/sample/<实验>/          # 各实验配套数据集
├── docs/<实验>/                 # 实验报告内容与报告生成脚本
├── results/<实验>/              # 预生成结果表
└── requirements.txt
```

## 练习数据 · 查看 / 下载

每个实验的数据放在 `data/sample/<实验名>/` 下，脚本以相对脚本位置推导实验根目录。数据均为公开数据集或课程示例数据：广告点击、幸福度调查、信贷记录、聚类示例、古诗与影评、糖尿病、股票行情、新闻语料、餐饮评论、租房房源。**`comment.csv` 中的手机号已脱敏。**

> 随仓库附带的数据均已脱敏、合成或来自公开数据集，不含个人身份信息、密钥或隐私内容。字段字典、数据来源与许可见 [`docs/DATA.md`](docs/DATA.md)。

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
