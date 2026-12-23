> 原仓库：[jiniyu/deckkit-slides](https://github.com/jiniyu/deckkit-slides) · 完整版式内核、示例规格与 API 参考见原仓库。

# DeckKit Slides

参数化学术汇报版式内核 —— 把视觉规则和内容彻底分开，生成不溢出的 PPTX。16:9 画布、12 栏栅格、40/20/12 三档字号、单主色 + 中性灰、三线表与森林图等学术图表原语，生成阶段用中西文逐字量宽提前发现文字溢出。

## 快速开始

```bash
python --version    # 3.9+
pip install python-pptx pillow lxml
python scripts/build_deck.py --spec examples/sample_spec.json --out demo.pptx --strict
```

终端打印 `[DeckKit] 已生成 demo.pptx（8 页，疑似溢出 0 处）` 即环境就绪。

## 两种用法

- **JSON 驱动**（推荐）：`scripts/build_deck.py --spec spec.json [--theme theme.json] [--report check.json] [--strict]`
- **Python 编排**：`from deckkit import Deck, Theme, DeckConfig`

块类型：`text` / `tb_run` / `bullets` / `card_notes` / `rule_table` / `barchart` / `group_bars` / `linechart` / `forest` / `matrix` / `chain` / `legend` / `figure` / `line` / `box`。横向坐标支持绝对英寸或 `{"col": 1}` / `{"span": 6}` 栅格写法。

溢出处理：看 `check.json` 里的 `page`、`text`、`need`、`box_h`，精简文案或加宽/加高文本框；不要把 `tol` 调大掩盖问题。

完整字段表、设计依据与 8 页示例见原仓库 `references/` 与 `examples/`。

## 许可

MIT License.
