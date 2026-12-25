# 数据来源与处理说明

## 数据来源

Kaggle 公开数据集 Bike Sales in Europe 的 `Sales.csv`（113,036 条订单、18 字段、2011–2016 年、6 个国家、130 款产品），字段含 Date、Year、Month、Country、State、Product_Category、Sub_Category、Product、Age_Group、Customer_Gender、Order_Quantity、Unit_Cost、Unit_Price、Profit、Cost、Revenue；公开数据集。

## 获取方式

向课程方获取，或准备字段结构一致的 CSV 放到 `data/Sales.csv`。仓库只附带聚合后的 `examples/data.json`，不含任何订单级明细。

**随仓库附带的练习数据**（`data/sample/`）均已脱敏、合成或来自公开数据集，不含任何个人身份信息、密钥或隐私内容；不含凭据、缓存或含个人信息的样本。

## 字段与规模

113,036 行 × 18 列，时间跨度 2011–2016；数值字段 Order_Quantity、Unit_Cost、Unit_Price、Profit、Cost、Revenue，维度字段见上。

## 处理方式

`pd.read_csv(..., encoding="gbk")` → 按年 / 月 / 国家 / 类别 / 年龄段 / 季度分组聚合 → 计算 10 项 KPI 与 8 组图表序列 → 输出 JSON → `build_dashboard.py` 注入 HTML 内联常量。

## 隐私与合规

- 仓库内只有源代码、文档与聚合统计结果；不含原始明细数据、密钥、身份信息或临时缓存。
- 整理时已移除源文件中的姓名、学号、本机绝对路径等标识；所有路径改为项目内相对路径。
- 使用课程 / 竞赛 / 第三方数据时，请先向提供方取得授权并遵守其许可与引用要求。
- 若自备数据含用户生成内容（评论、账号、联系方式），请自行完成脱敏后再运行。
- ECharts 5.5.1 采用 Apache-2.0 许可，请保留其许可声明；本仓库不内置该库。

---

# 随仓库附带的练习数据

> 文件位于 `data/sample/`，可直接在 GitHub 页面查看（预览 CSV 会渲染成表格）或下载。

## 文件清单

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| `data/sample/Sales.csv` | CSV | 113036 行 × 18 列 | 14883 KB | Kaggle 公开数据集（全量） |
| `data/sample/Sales_preview_200.csv` | CSV | 200 行 × 18 列 | 27 KB | 在线预览（前 200 行） |

## 字段字典

### `Sales.csv`

| 字段 | 含义 | 类型 / 取值 |
|---|---|---|
| `Date` | 订单日期 | 日期 |
| `Day` | 日 | 整数 |
| `Month` | 月份名称 | 字符串 |
| `Year` | 年份 | 整数 |
| `Customer_Age` | 客户年龄 | 整数 |
| `Age_Group` | 年龄段 | 字符串 |
| `Customer_Gender` | 客户性别 | M/F |
| `Country` | 国家 | 字符串 |
| `State` | 州/省 | 字符串 |
| `Product_Category` | 产品大类 | 字符串 |
| `Sub_Category` | 产品子类 | 字符串 |
| `Product` | 产品名称 | 字符串 |
| `Order_Quantity` | 订购数量 | 整数 |
| `Unit_Cost` | 单位成本 | 数值 |
| `Unit_Price` | 单价 | 数值 |
| `Profit` | 利润 | 数值 |
| `Cost` | 成本 | 数值 |
| `Revenue` | 营收 | 数值 |

## 数据来源与许可

Kaggle 公开数据集 **Bike Sales in Europe**（113,036 条订单，2011–2016，6 个国家，130 款产品）。字段全为订单级聚合属性，**无姓名、联系方式、账号或设备标识**。

## 文件格式与编码

CSV，UTF-8 with BOM，18 列；`Sales_preview_200.csv` 为前 200 行预览，便于在线查看。

## 使用注意事项

- 全量 14.5MB，GitHub 不渲染超过 1MB 的 CSV，请用 `Raw` / `Download` 下载；在线查看请用预览文件。
- `prepare_data.py` 以 GBK 方式读取，该文件为纯 ASCII 内容，可直接读取。
- 公开数据集请遵守 Kaggle 许可与引用要求；数据不含个人身份信息。

- 所有附带文件均已通过敏感信息扫描：不含姓名、学号、手机号、身份证号、邮箱、密钥、账号或本机绝对路径。
- 数据仅供学习与练习，不得用于商业用途，也不得据此得出真实业务结论。
