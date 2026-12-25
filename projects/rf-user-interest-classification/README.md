# 随机森林用户兴趣分类（合成数据）

用随机森林对合成用户画像做兴趣分类的入门级完整案例：数据生成 → 特征工程 → 训练评估 → 特征重要性 → 预测新样本。**数据由脚本自己生成，克隆即可运行，无任何外部数据依赖。**

## 目录结构

```
├── src/rf_model.py          # 主流程：生成数据 + 训练 + 评估 + 特征重要性
├── src/decision_bitree.py   # 决策树对照实现
├── src/predict.py           # 加载模型预测新样本
├── src/predict_load_v1.py   # 预测脚本的另一版本
├── src/splitInfo.py         # 数据划分工具
├── data/sample/             # 合成用户画像数据与测试样本
├── results/                 # 特征重要性、测试集预测结果
├── figures/                 # 混淆矩阵、特征重要性、标签分布
└── requirements.txt
```

## 练习数据 · 查看 / 下载

`data/sample/user_behavior_data.csv`（1 万行 × 17 列）与 `test_data.csv` 均由 `src/rf_model.py` **程序合成**，不是真实用户数据；字段为合成画像：年龄、性别、城市等级、设备类型、五类内容阅读量、阅读时长、活跃天数、点赞/评论/转发率、夜间活跃、兴趣标签。

> 随仓库附带的数据均已脱敏、合成或来自公开数据集，不含个人身份信息、密钥或隐私内容。字段字典、数据来源与许可见 [`docs/DATA.md`](docs/DATA.md)。

## 环境准备

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

依赖版本已全部锁定（pandas 3.0.6 / numpy 2.5.3 / scikit-learn 1.9.1 / matplotlib 3.11.2 / seaborn 0.13.2），在 Python 3.13 / macOS arm64 上实测 `RandomForestClassifier`（含 `oob_score`、`class_weight`）、`cross_val_score`、混淆矩阵与热力图全部通过。

## 运行步骤

```bash
cd src
python rf_model.py          # 生成数据 → 训练 → 评估 → 输出特征重要性与图表
python predict.py           # 用 test_data.csv 预测并写出 test_predictions.csv
```

> 脚本使用**当前目录相对路径**读写文件，请在 `src/` 目录下运行。

## 结果摘要

模型输出混淆矩阵、特征重要性排序与标签分布图（见 `figures/`）；`results/feature_importance.csv` 给出各特征贡献度，`results/test_predictions.csv` 为测试集预测结果。

## 复现与注意事项

- 数据是合成的，**不能用于得出任何真实业务结论**，仅用于演示随机森林流程。
- `rf_model.py` 会重新生成 `user_behavior_data.csv` 并覆盖仓库内的版本（随机种子固定，结果一致）。
- 模型文件 `*.pkl` 属运行产物，已被 `.gitignore` 排除，需要时运行脚本重新生成。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。原始数据权利归原提供方所有；第三方库与数据集请遵守各自许可与引用要求。
