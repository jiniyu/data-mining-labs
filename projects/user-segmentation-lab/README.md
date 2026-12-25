# 用户行为分群实验（KMeans）

基于电商行为日志的用户分群完整实验：环境自检 → 数据读取与清洗 → 行为特征聚合 → KMeans 分群 → 群体画像对比 → 输出分群表与图表。配套实验指导书式的脚本结构，适合作为分群入门案例。

## 目录结构

```
├── src/lab_student.py        # 实验主脚本（含全部任务与图表生成）
├── src/check_env.py          # 运行环境自检
├── data/sample/              # 行为日志数据 + 200 行预览
├── results/用户分群表.csv     # 分群结果
├── figures/                  # 兴趣强度分布、群体对比、分群散点
├── docs/                     # 数据说明与方法
└── requirements.txt
```

## 练习数据 · 查看 / 下载

`data/sample/user_behavior.csv`（约 26.6 万行 × 6 列）为匿名化电商行为日志，字段为 `user_id, timestamp, item_id, category, behavior_type, amount`；`user_id` 与 `item_id` 均为匿名编号，不含真实用户标识。另有 `user_behavior_preview_200.csv` 前 200 行预览，便于在线查看。

> 随仓库附带的数据均已脱敏、合成或来自公开数据集，不含个人身份信息、密钥或隐私内容。字段字典、数据来源与许可见 [`docs/DATA.md`](docs/DATA.md)。

## 运行 / 使用

### 环境准备

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 运行步骤

```bash
python src/check_env.py     # 环境自检
python src/lab_student.py   # 运行全流程，输出分群表与图表
```

> 脚本以**当前目录**为工作目录读取 `user_behavior.csv`，请在项目根目录运行。

## 结果摘要

输出 `results/用户分群表.csv`（每用户所属分群）与三张图：兴趣强度分布、群体对比、分群散点（见 `figures/`）。

## 复现与注意事项

- 脚本默认读取项目根目录的 `user_behavior.csv`（常量 `DATA`），请把数据放到根目录或修改该常量。
- `user_behavior.csv` 约 13MB，GitHub 不渲染超过 1MB 的 CSV，请用 `Raw` / `Download` 下载，在线查看用预览文件。
- 分群数量与特征选择需按业务调整；脚本内的 k 值是示例设定。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。原始数据权利归原提供方所有；第三方库与数据集请遵守各自许可与引用要求。
