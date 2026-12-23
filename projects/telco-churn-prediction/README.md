> 原仓库：[jiniyu/telco-churn-prediction](https://github.com/jiniyu/telco-churn-prediction) · 完整源码与数据见原仓库。

# 电信客户流失预测（Telco Churn）

基于 IBM Telco 客户流失公开数据集的可复现建模项目，完整实现 CRISP-DM 流程：业务理解 → EDA → 数据准备 → 特征工程 → 建模（标准化 + SMOTE + 网格搜索）→ 评估 → 业务建议。

## 目录结构

```
├── src/churn_analysis.py   # 完整分析脚本（唯一入口）
├── docs/
│   ├── DATA.md             # 数据来源与处理
│   ├── METHODOLOGY.md      # 流程说明
│   └── ORIGINAL_README.md  # 原始说明文档存档
├── results/metrics.json    # 预生成指标示例
├── data/sample/            # 随仓库附带的练习数据与在线预览
└── requirements.txt
```

## 数据说明

脚本默认读取与自身同目录的 `src/train.csv`（常量 `DATA` 见脚本第 58 行）。请把下载的数据重命名为 `train.csv` 放到 `src/`，或修改该常量指向自定义路径。

## 练习数据 · 查看 / 下载

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| `data/sample/train.csv` | CSV | 7032 行 × 19 列 | 326 KB | IBM Telco 公开数据集（数值化版） |
| `data/sample/train_preview_200.csv` | CSV | 200 行 × 19 列 | 9 KB | 在线预览（前 200 行） |

## 运行 / 使用

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp data/sample/train.csv src/train.csv
python src/churn_analysis.py
```

## 结果摘要

运行后生成 10 张 EDA / 评估图到 `src/figures/`，指标写入 `results/metrics.json`。参考结果：7032 行、去重后 6982 行，流失率 26.58%，18 个原始特征扩展为 36 个，最优模型逻辑回归，测试 AUC ≈ 0.8366、Recall ≈ 0.756。

## 复现与注意事项

- 固定 `random_state=42`，同一依赖版本下结果完全一致。
- 网格搜索约需 2–5 分钟；Mac / Linux 若中文乱码，把脚本中 `Microsoft YaHei` 改为 `PingFang SC` / `SimHei`。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。
