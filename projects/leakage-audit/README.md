> 原仓库：[jiniyu/leakage-audit](https://github.com/jiniyu/leakage-audit) · 完整审计器、方法论与字段规范见原仓库。

# Leakage Audit

先审计，再建模 —— 通用时间/分组泄漏审计与基线稳健性评估工具。输入一张 CSV 和列名配置，一次性查清：特征在预测截止时刻是否可知、随机切分是否虚高、可疑特征是否带来虚假增益、复杂模型是否真的跑得赢简单基线。

## 快速开始

```bash
pip install pandas numpy scikit-learn
# 可选：pip install lightgbm（不装或加 --no-lgbm 也能跑）

python scripts/make_demo_data.py --out examples/demo_table.csv
python scripts/leakage_audit.py \
  --data examples/demo_table.csv \
  --label late_rate --group app_id --time start \
  --cutoff cutoff_ts --edit-rate edit_rate --window-days window_days \
  --features early_rate,log_len,log_playtime,free_ratio,ea_ratio,author_num_reviews,votes_up \
  --baseline-feature early_rate --suspect votes_up,author_num_reviews \
  --strict-features early_rate_strict,log_len_strict,log_playtime,free_ratio,ea_ratio \
  --out-dir audit_out
```

输出 `report.md`（风险清单 + 可得性诊断 + 三种切分 × 三套特征集 × 五种方法 RMSE 对照 + 收缩校准）、`report.json`、`predictions.csv`。

## 判读顺序

1. 先看 `HIGH` 风险：`POST_CUTOFF_EDIT*` 说明特征可能混入未来信息；`RANDOM_GROUP_GAP` 说明随机切分虚高。
2. 只读 `group` 与 `time` 两列，把 `random` 当泄漏探测器，不当结论。
3. 对比 `all` / `safe` / `strict`：去掉可疑特征后更好 → 直接删；加入后更好 → 先证明预测时刻可知，否则是泄漏。
4. 看复杂模型是否跑赢 `global_mean` 与 `shrink_calibration`。
5. 看校准系数与 ECE：`b < 1` 表示早期极端值要向均值收缩。

完整参数表、8 条风险规则与统计依据见原仓库 `references/`。

## 许可

MIT License.
