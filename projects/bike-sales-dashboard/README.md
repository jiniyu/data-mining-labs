> 原仓库：[jiniyu/bike-sales-dashboard](https://github.com/jiniyu/bike-sales-dashboard) · 完整源码与数据见原仓库。

# 自行车销售经营数据大屏（ECharts）

用 Python 聚合订单 CSV，再用 ECharts 构建离线可用的经营数据大屏（8 个可视化组件），复现 DataV 式「导入数据源 → 创建看板 → 组件绑定字段 → 发布」链路。

## 目录结构

```
├── src/prepare_data.py      # CSV → 指标 JSON
├── src/build_dashboard.py   # 指标注入模板 → index.html
├── src/index_template.html  # 大屏模板（本地 ECharts 优先，缺失自动回退 CDN）
├── examples/data.json       # 预生成聚合指标，可直接演示
├── docs/
├── data/sample/            # 随仓库附带的练习数据与在线预览
└── requirements.txt
```

## 数据说明

原始 `Sales.csv` 不入库；仓库自带聚合后的 `examples/data.json`（仅指标，不含订单明细），可直接生成大屏查看效果。

## 练习数据 · 查看 / 下载

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| `data/sample/Sales.csv` | CSV | 113036 行 × 18 列 | 14883 KB | Kaggle 公开数据集（全量） |
| `data/sample/Sales_preview_200.csv` | CSV | 200 行 × 18 列 | 27 KB | 在线预览（前 200 行） |

## 运行 / 使用

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1) 用仓库自带示例指标直接生成大屏
python src/build_dashboard.py

# 2) 需要完全离线时，手动下载 ECharts 到本地（Apache-2.0）
mkdir -p assets && curl -L -o assets/echarts.min.js \
  https://cdn.jsdelivr.net/npm/echarts@5.5.1/dist/echarts.min.js

# 3) 接入自己的数据重新聚合
python src/prepare_data.py --data data/Sales.csv --out examples/data.json
python src/build_dashboard.py --data examples/data.json --out index.html
```

## 结果摘要

8 个组件：年度营收与利润、类别占比、月度分布、国家排行、年龄结构、季度趋势、国家 × 类别堆叠、热销单品 Top10。示例指标：累计营收 8527 万元、利润 3222 万元、113,036 笔订单、平均利润率 37.79%、平均客单价 754.37 元。

## 复现与注意事项

- 指标以 `const DATA` 内联进 HTML，避免 `file://` 下 fetch 跨域，双击即可打开。
- ECharts 加载：本地 `assets/echarts.min.js` 优先；文件不存在时自动回退到 jsDelivr CDN（`echarts@5.5.1`）。
- pandas 版本已锁定（`2.2.3`），聚合结果可复现。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。
