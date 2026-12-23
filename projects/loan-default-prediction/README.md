> 原仓库：[jiniyu/loan-default-prediction](https://github.com/jiniyu/loan-default-prediction) · 完整源码、数据与结果图见原仓库。

# 大数据处理与风控建模 · 贷款违约预测（Loan Default Prediction）

基于公开贷款违约赛题数据的完整建模 pipeline：数据概览与引擎基准测试 → EDA → 特征工程与建模 → SHAP 解释 → 阈值与 ROC-KS 分析 → 自动生成实验报告。脚本按 `00`–`07` 编号，可逐步运行也可整体复现。

> **复现前必读 [REPRODUCE.md](https://github.com/jiniyu/loan-default-prediction/blob/main/REPRODUCE.md)**：脚本依赖 `data/testA.csv`（仓库未提供），且输出目录与预置结果目录不同，两处坑不提前处理会导致直接报错。

## 目录结构

```
├── src/                    # 00_overview → 07_docx 共 8 个脚本
├── data/sample/            # 练习数据：20 万行抽样子集 + 提交样例 + 预览
├── results/                # 预生成的聚合结果（CSV / JSON，历史存档）
├── figures/                # 15 张结果图（含 SHAP / ROC-KS / 阈值曲线，历史存档）
├── docs/EXPERIMENT_REPORT.html   # 完整实验报告（历史存档）
├── requirements.txt        # 已锁定全部依赖版本
└── REPRODUCE.md            # 复现指南（数据准备 + 运行顺序 + 常见报错）
```

## 练习数据 · 查看 / 下载

`data/sample/train_sample_200k.csv` 是从原始 80 万行训练集中**随机抽取的 20 万行子集**（固定随机种子），字段与原表完全一致；`train_preview_200.csv` 为前 200 行，便于在线查看结构；`sample_submit.csv` 是提交格式样例。

> **随仓库附带的数据均已脱敏、合成或来自公开数据集，不含个人身份信息、密钥或隐私内容。** 字段字典、数据来源与许可见 [`docs/DATA.md`](https://github.com/jiniyu/loan-default-prediction/blob/main/docs/DATA.md)。

**注意**：sample 中**不含 `testA.csv`**，仅用随仓库数据无法跑通全部脚本。完整复现需自行下载全量数据，或用子集占位（仅练流程）——具体见 REPRODUCE.md 的「坑 1」。

## 环境准备

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

依赖版本已全部锁定（pandas 3.0.6 / xgboost 3.4.1 / lightgbm 4.7.0 / polars 2.0.0 等），在 Python 3.13 / macOS arm64 上实测通过。

## 运行步骤

```bash
# 先按 REPRODUCE.md 准备 data/ 下的 train.csv、testA.csv、sample_submit.csv
mkdir -p data
cp data/sample/train_sample_200k.csv data/train.csv

python src/00_overview.py     # 数据概览与字段画像
python src/01_engine_bench.py # 三引擎读取基准（需 polars）
python src/02_eda.py          # 探索性分析（9 张图）
python src/03_model.py        # 建模 + SHAP + 生成 submission.csv
python src/05_threshold.py    # 阈值与 ROC-KS
python src/06_report.py       # 生成 HTML 实验报告（依赖前序全部产出）
```

> 脚本输出到 `out/`（指标）与 `figs/`（图），与仓库预置的 `results/`、`figures/` 是两套目录，不会自动同步。

## 结果摘要

预生成结果见 `results/`：`model_metrics.csv`、`feature_importance.csv`、`threshold_analysis.csv`、`field_profile.csv`、`engine_bench.csv`、`submission.csv`。完整论述与图表见 `docs/EXPERIMENT_REPORT.html`。

## 复现与注意事项

- 脚本用 DuckDB 读取大文件，20 万行子集可在普通笔记本上快速跑完；全量 80 万行需 8GB 以上内存。
- `03_model.py` 需要 `data/testA.csv` 才能生成提交文件。
- 随机种子固定（42），依赖版本锁定，同一份数据下结果可复现。
- 阈值分析给出的最优阈值基于验证集，实际业务需结合成本矩阵重新标定。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。原始数据权利归原提供方所有。
