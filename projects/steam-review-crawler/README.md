> 原仓库：[jiniyu/steam-review-crawler](https://github.com/jiniyu/steam-review-crawler) · 完整脚本、Skill 定义与字段参考见原仓库。

# Steam Review Crawler

面向建模的 Steam 评论采集 Skill —— 走官方接口，按日期 / 版本切段，输出建模就绪的数据集。常规模式固定 **22 列**，版本段模式 **26 列**（+ `_seg/_part/_chunk_start/_day_offset`）。

## 三种采集模式

| 模式 | 触发方式 | 适用场景 | 典型命令片段 |
|---|---|---|---|
| 游标模式 | 默认 | 快速试跑，抓最近 N 条 | `--target 200` |
| 日期分段模式 | `--by-date` | 按日历时间切段，覆盖全生命周期 | `--by-date --start 2016-08-01 --segment-days 90` |
| 版本段模式（v2） | `--by-version` | 按版本更新日切段，更新后头几天抓全、之后铺满整段 | `--by-version`，可选先 `--dry-run` 预览 |

## 快速开始

```bash
python -m venv .venv && source .venv/bin/activate
pip install requests pandas

python scripts/steam_review_crawler.py --appid 275850 --target 200 --out test_reviews
python scripts/steam_review_crawler.py --appid 275850 --by-date --start 2016-08-01 --end 2026-12-31 --segment-days 90 --per-segment 2000 --out nos_full
python scripts/steam_review_crawler.py --appid 275850 --by-version --out nos_v2
```

输出：`<out>.jsonl`（原始全字段）、`<out>.csv`（UTF-8-SIG 扁平表）、`<out>.state.json`（仅版本段模式，断点续抓）。读取用 `pd.read_csv(..., encoding="utf-8-sig")`。

## 建模边界（字段可知性）

| 标记 | 含义 | 典型字段 | 能否作特征 |
|---|---|---|---|
| ✅ | 发布瞬间即确定 | `review`、`author_playtime_at_review`、`voted_up`、`language` | 可以 |
| ⚠️ | 抓取时刻快照 | `author_playtime_forever`、`author_num_reviews` | 慎用 |
| ❌ | 发布后累积互动 | `votes_up`、`comment_count`、`weighted_vote_score` | 禁止 |

按 `timestamp_created` 排序做时间切分，不要随机切分；版本段模式按 `_seg` 分组，让同一版本的 early 与 late 始终在同一折。

完整参数表、22/26 列字段字典、段内采样设计与排查见原仓库 README 与 `references/`。

## 许可

MIT License。
