# 练习数据 · 查看 / 下载

这里的文件可直接在 GitHub 页面上查看（CSV 会渲染成表格）；进入文件详情页后用 `Raw` 或 `Download` 下载，或 `git clone` 整个仓库一次性取回。

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| [`train.csv`](train.csv) | CSV | 7032 行 × 19 列 | 326 KB | IBM Telco 公开数据集（数值化版） |
| [`train_preview_200.csv`](train_preview_200.csv) | CSV | 200 行 × 19 列 | 9 KB | 在线预览（前 200 行） |

## 放到脚本能读的位置

```bash
cp data/sample/train.csv src/train.csv
python src/churn_analysis.py
```

## 合规说明

- 所有文件已脱敏 / 合成 / 来自公开数据集，不含姓名、学号、手机号、身份证、邮箱、密钥、账号或本机路径。
- 仅供学习与练习，不得用于商业用途或作为真实业务结论。
- 完整字段含义、数据来源与许可见 [`../../docs/DATA.md`](../../docs/DATA.md)。
