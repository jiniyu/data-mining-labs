# 练习数据 · 查看 / 下载

这里的文件可直接在 GitHub 页面上查看（CSV 会渲染成表格）；进入文件详情页后用 `Raw` 或 `Download` 下载，或 `git clone` 整个仓库一次性取回。

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| [`Sales.csv`](Sales.csv) | CSV | 113036 行 × 18 列 | 14883 KB | Kaggle 公开数据集（全量） |
| [`Sales_preview_200.csv`](Sales_preview_200.csv) | CSV | 200 行 × 18 列 | 27 KB | 在线预览（前 200 行） |

## 放到脚本能读的位置

```bash
python src/prepare_data.py --data data/sample/Sales.csv --out examples/data.json
python src/build_dashboard.py
```

## 合规说明

- 所有文件已脱敏 / 合成 / 来自公开数据集，不含姓名、学号、手机号、身份证、邮箱、密钥、账号或本机路径。
- 仅供学习与练习，不得用于商业用途或作为真实业务结论。
- 完整字段含义、数据来源与许可见 [`../../docs/DATA.md`](../../docs/DATA.md)。
