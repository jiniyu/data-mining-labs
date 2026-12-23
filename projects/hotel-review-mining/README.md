> 原仓库：[jiniyu/hotel-review-mining](https://github.com/jiniyu/hotel-review-mining) · 完整源码与数据见原仓库。

# 酒店评论挖掘：EDA / Apriori / Jaccard 推荐

酒店评论数据的完整挖掘实战：自动化 EDA 报告、Apriori 关联规则、Jaccard 用户协同过滤与负面评论词云，并附课程讲义式方法笔记。

## 目录结构

```
├── src/                 # 6 个分析脚本
├── docs/
│   ├── DATA.md
│   ├── METHODOLOGY.md
│   └── COURSE_NOTES.md  # 课程讲义式方法笔记
├── results/jaccard_recommendations.csv  # 输出示例
├── data/sample/            # 随仓库附带的练习数据与在线预览
└── requirements.txt
```

## 数据说明

脚本按相对路径读取项目根下的 `hotel_review_data_mini.csv`，请在**项目根目录**运行脚本。

## 练习数据 · 查看 / 下载

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| `data/sample/hotel_preview_200.csv` | CSV | 200 行 × 12 列 | 15 KB | 在线预览（前 200 行） |
| `data/sample/hotel_review_data_mini.csv` | CSV | 5000 行 × 12 列 | 368 KB | 脱敏抽样（userid 已匿名化） |

## 运行 / 使用

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp data/sample/hotel_review_data_mini.csv ./hotel_review_data_mini.csv
python src/eda_hotel_reviews.py        # → hotel_review_eda_report.html
python src/apriori_hotel_analysis.py   # → hotel_apriori_report.html
python src/jaccard_recommendation.py   # → jaccard_recommendations.csv
python src/negative_wordcloud.py       # → negative_wordcloud.png
```

## 结果摘要

EDA / 关联规则 HTML 报告与词云、分布图为运行产物（不入库）；`results/jaccard_recommendations.csv` 提供一份推荐结果示例。

## 复现与注意事项

- 4 个主脚本各自生成独立报告，可单独运行。
- 词云需要中文字体；如遇缺字，脚本内可指定字体路径。
- `docs/COURSE_NOTES.md` 保留课程讲义脉络，便于理解每个环节的动机。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。
