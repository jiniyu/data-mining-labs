# 数据来源与处理说明

## 数据来源

IBM Telco Customer Churn（Kaggle 公开数据集，7032 行 × 19 列），字段含 customerID、gender、SeniorCitizen、Partner、Dependents、tenure、PhoneService、InternetService、Contract、MonthlyCharges、TotalCharges、Churn 等。

## 获取方式

在 Kaggle 搜索 `Telco Customer Churn` 下载官方 CSV（常见文件名 `WA_Fn-UseC_-Telco-Customer-Churn.csv` 或 `Telco_Customer_Churn.csv`），重命名为 `train.csv` 放入 `src/`。若使用已拆分版本，保持列名一致即可。

**随仓库附带的练习数据**（`data/sample/`）均已脱敏、合成或来自公开数据集，不含任何个人身份信息、密钥或隐私内容；不含凭据、缓存或含个人信息的样本。

## 字段与规模

7032 行 × 19 列，目标变量 `Churn`（流失率 26.58%）；数值字段 tenure、MonthlyCharges、TotalCharges，其余为类别字段。

## 处理方式

TotalCharges 转数值、缺失与重复检查、去重（6982 行）→ 类别编码 → 构造 18 个派生特征（共 36 个）→ 分层 80/20 划分 → 标准化 + SMOTE + GridSearchCV → ROC / PR / 混淆矩阵 / 特征重要性与排列重要性 → 业务建议。

## 隐私与合规

- 仓库内只有源代码、文档与聚合统计结果；不含原始明细数据、密钥、身份信息或临时缓存。
- 整理时已移除源文件中的姓名、学号、本机绝对路径等标识；所有路径改为项目内相对路径。
- 使用课程 / 竞赛 / 第三方数据时，请先向提供方取得授权并遵守其许可与引用要求。
- 若自备数据含用户生成内容（评论、账号、联系方式），请自行完成脱敏后再运行。


---

# 随仓库附带的练习数据

> 文件位于 `data/sample/`，可直接在 GitHub 页面查看（预览 CSV 会渲染成表格）或下载。

## 文件清单

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| `data/sample/train.csv` | CSV | 7032 行 × 19 列 | 326 KB | IBM Telco 公开数据集（数值化版） |
| `data/sample/train_preview_200.csv` | CSV | 200 行 × 19 列 | 9 KB | 在线预览（前 200 行） |

## 字段字典

### `train.csv`

| 字段 | 含义 | 类型 / 取值 |
|---|---|---|
| `SeniorCitizen` | 是否老年客户 | 0/1 |
| `Partner` | 是否有伴侣 | 0/1 |
| `Dependents` | 是否有受抚养人 | 0/1 |
| `tenure` | 是否老客户（已二值化） | 0/1 |
| `PhoneService` | 是否开通电话 | 0/1 |
| `MultipleLines` | 是否多线路 | 0/1 |
| `InternetService` | 是否光纤宽带 | 0/1 |
| `OnlineSecurity` | 是否开通在线安全 | 0/1 |
| `OnlineBackup` | 是否在线备份 | 0/1 |
| `DeviceProtection` | 是否设备保护 | 0/1 |
| `TechSupport` | 是否技术支持 | 0/1 |
| `StreamingTV` | 是否流媒体电视 | 0/1 |
| `StreamingMovies` | 是否流媒体电影 | 0/1 |
| `Contract` | 是否长期合同 | 0/1 |
| `PaperlessBilling` | 是否电子账单 | 0/1 |
| `PaymentMethod` | 是否电子支票支付 | 0/1 |
| `MonthlyCharges` | 月费 | 连续数值 |
| `TotalCharges` | 累计总费用 | 连续数值 |
| `Churn` | 目标：是否流失 | 0/1 |

## 数据来源与许可

IBM Telco Customer Churn（Kaggle 公开数据集）的数值化版本：7032 行 × 19 列，分类变量已 0/1 编码，**已去除 customerID 等标识列**。

## 文件格式与编码

CSV，UTF-8；`train_preview_200.csv` 为前 200 行预览，UTF-8 with BOM。

## 使用注意事项

- 这是数值化编码版，与 Kaggle 原始 CSV（含 customerID、gender 等文本列）不同；本仓库脚本正是针对该编码版编写，可直接运行。
- 如需复现原始 CRISP-DM 的类别编码步骤，请自行从 Kaggle 下载官方原始 CSV 并另做预处理。
- 公开数据集请遵守其许可与引用要求；本数据不含个人身份信息。

- 所有附带文件均已通过敏感信息扫描：不含姓名、学号、手机号、身份证号、邮箱、密钥、账号或本机绝对路径。
- 数据仅供学习与练习，不得用于商业用途，也不得据此得出真实业务结论。
