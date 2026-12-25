# -*- coding: utf-8 -*-
"""构建《电子产品卖点匹配模型》讲义 —— 需求侧=抖音人群数据，产品侧=京东数据"""
import json

D = json.load(open('demand.json', encoding='utf-8'))
M = D['meta']
PS = D['personas']
CATS = D['cats']
GAP = D['gap']
VER = D['verify']
DATA_JSON = json.dumps(D, ensure_ascii=False)
ECH = open('echarts.min.js', encoding='utf-8').read()

COL = {'性能/算力':'#2f4b8f','屏幕/显示':'#5b8ff9','服务/售后':'#c0392b','存储/内存':'#d97706',
       '价格/补贴':'#389e0d','接口/外设':'#7c3aed','品牌/信任':'#4b5563','续航/电池':'#0891b2',
       '外观/颜值':'#db2777','便携/重量':'#84cc16','文化/情绪故事':'#a8b0bd'}

g = {x['cat']: x for x in GAP}
top_gap = max(GAP, key=lambda x: x['mult'] if x['mult'] is not None else 99)
zero_cat = [x['cat'] for x in GAP if x['supply'] == 0][0]
best_open = [g['续航/电池'], g['服务/售后'], g['便携/重量']]   # 可承诺、可验证、覆盖低的真缺口

# ---------- 表 1：供需缺口 ----------
JUDGE = {
 '性能/算力': ('过度供给', 'p-red'), '屏幕/显示': ('偏饱和', 'p-red'),
 '品牌/信任': ('基本平衡', 'p-amber'), '接口/外设': ('略不足', 'p-green'),
 '存储/内存': ('略不足', 'p-green'), '便携/重量': ('供给不足', 'p-green'),
 '服务/售后': ('供给不足', 'p-green'), '续航/电池': ('明显缺口', 'p-green'),
 '外观/颜值': ('明显缺口', 'p-green'), '价格/补贴': ('表面缺口', 'p-amber'),
 '文化/情绪故事': ('无人区', 'p-green'),
}
def note_of(c):
    x = g[c]
    d, sup, cov, mu = x['demand'], x['supply'], x['cover'], x['mult']
    if c == '性能/算力':   return f"{cov:.1f}% 的机型都在讲，需求权重只有 {d}%"
    if c == '屏幕/显示':   return f"第二话术战场，提及份额是需求的 {mu:.1f} 倍"
    if c == '品牌/信任':   return f"{cov:.1f}% 的机型提品牌，但需求只有 {d}%"
    if c == '接口/外设':   return f"需求本身最低（{d}%），勉强够用"
    if c == '存储/内存':   return "16G/1T 已是标配话术，差口在\u201c不用挑\u201d"
    if c == '便携/重量':   return f"{cov:.1f}% 的机型提便携，但多数是低配轻薄本"
    if c == '服务/售后':   return f"{cov:.1f}% 的机型提服务，只占 {sup}% 的提及份额"
    if c == '续航/电池':   return f"需求 {d}%，只有 {cov:.1f}% 的机型在讲"
    if c == '外观/颜值':   return f"需求 {d}%，仅 {cov:.1f}% 的机型提颜值"
    if c == '价格/补贴':   return "不是\u201c讲\u201d出来的，是做活动做出来的"
    if c == '文化/情绪故事': return f"{M['sku']} 款里 0 次出现，需求权重 {d}%"
    return ''
NOTE = {c: note_of(c) for c in CATS}
rows = []
for x in GAP:
    jt, jc = JUDGE[x['cat']]
    mu = '—' if x['mult'] is None else f"{x['mult']:.2f}"
    mc = 'tag-red' if (x['mult'] or 0) >= 1.4 else ('tag-green' if (x['mult'] or 0) < 0.6 else '')
    rows.append(
        f'<tr><td><b>{x["cat"]}</b></td>'
        f'<td class="num">{x["demand"]:.1f}%</td>'
        f'<td class="num">{x["supply"]:.1f}%</td>'
        f'<td class="num">{x["cover"]:.1f}%</td>'
        f'<td class="num {mc}"><b>{mu}</b></td>'
        f'<td><span class="pill {jc}">{jt}</span></td>'
        f'<td class="sm">{NOTE[x["cat"]]}</td></tr>')
gap_rows = '\n'.join(rows)

# ---------- 人群卡片 ----------
cards = []
for p in PS:
    pills = ' '.join(
        f'<span class="pill" style="background:{COL[c]}18;color:{COL[c]};border:1px solid {COL[c]}40">{c}</span>'
        for c in p['need_top3'])
    kws = ' · '.join(p['top_kw'][:5])
    cards.append(f'''
<div class="pcard">
 <div class="ph"><span class="pname">{p['name']}</span>
  <span class="pn">n={p['n']}（{p['share']}%）</span></div>
 <div class="pneed">「{p['core']}」</div>
 <div class="pmeta">
  <span>负向率 <b>{p['neg']}%</b></span>
  <span>深夜占比 <b>{p['night']}%</b></span>
  <span>主情绪 <b>{p['top_cat']}</b></span>
  <span>主导互动 <b>{p['dom_act']} ×{p['dom_lift']}</b></span>
 </div>
 <div class="plabel">Top3 需求卖点</div>
 <div class="pills">{pills}</div>
 <div class="plabel">高频关键词</div>
 <div class="pk">{kws}</div>
 <div class="pev">{p['core_ev']}</div>
</div>''')
persona_cards = '\n'.join(cards)

# ---------- 便携验证表 ----------
vrows = []
for i, v in enumerate(VER):
    hot = ' class="hl"' if i in (2, 3) else ''
    vrows.append(
        f'<tr{hot}><td>{v["label"]}</td><td class="num">{v["n"]}</td>'
        f'<td class="num">{v["price"]:,}</td><td class="num"><b>{v["sales_med"]:,}</b></td>'
        f'<td class="num">{v["perf_rate"]}%</td></tr>')
verify_rows = '\n'.join(vrows)
v_all, v_po, v_pp = VER[0], VER[2], VER[3]
port_mult = round(v_pp['sales_med'] / v_po['sales_med'], 1)

# ---------- 卖点结构条 ----------
bars = []
for o in sorted(D['overall'] if 'overall' in D else [], key=lambda x: -x['share']):
    pass
struct = []
for c in CATS:
    cov = D['supply_cover'][c]
    struct.append({'cat': c, 'cover': cov, 'sku': round(cov / 100 * M['sku'])})
struct.sort(key=lambda x: -x['cover'])
struct_rows = '\n'.join(
    f'<tr><td><i class="dot" style="background:{COL[s["cat"]]}"></i>{s["cat"]}</td>'
    f'<td class="num">{s["sku"]}</td><td class="num"><b>{s["cover"]:.1f}%</b></td></tr>'
    for s in struct)

HTML = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>电子产品卖点匹配模型</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#eef1f6;color:#1f2937;
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
 font-size:15px;line-height:1.75;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1180px;margin:0 auto;padding:44px 32px 80px}}
/* 封面 */
.hero{{background:#fff;border-radius:18px;padding:46px 48px 40px;box-shadow:0 4px 24px rgba(15,23,42,.07);
 margin-bottom:26px;position:relative;overflow:hidden}}
.hero:before{{content:"";position:absolute;left:0;top:0;width:100%;height:5px;
 background:linear-gradient(90deg,#2f4b8f 0%,#5b8ff9 42%,#c0392b 100%)}}
.kicker{{font-size:12.5px;letter-spacing:.16em;color:#8b95a5;font-weight:700;text-transform:uppercase}}
h1{{font-size:33px;line-height:1.32;margin:12px 0 14px;letter-spacing:-.4px;color:#0f172a;font-weight:800}}
.sub{{font-size:16px;color:#5b6472;max-width:790px}}
.chips{{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}}
.chip{{background:#f5f7fb;border:1px solid #e3e8f0;border-radius:9px;padding:9px 15px;font-size:13px;color:#42506b}}
.chip b{{color:#0f172a;font-size:15px;font-weight:800}}
/* 章节 */
section{{margin-top:44px}}
h2{{font-size:21px;font-weight:800;color:#0f172a;display:flex;align-items:center;gap:13px;
 margin-bottom:8px;letter-spacing:-.2px}}
h2:before{{content:"";width:4px;height:22px;background:#c0392b;border-radius:2px;flex:none}}
h2 .n{{font-size:11.5px;font-weight:800;color:#c0392b;background:#fdecea;border-radius:5px;
 padding:3px 8px;letter-spacing:.1em}}
.lead{{color:#5b6472;font-size:14.5px;margin-bottom:18px;max-width:930px}}
h3{{font-size:16px;font-weight:800;color:#0f172a;margin:26px 0 10px}}
p{{margin-bottom:11px}}
.card{{background:#fff;border-radius:14px;padding:26px 28px;box-shadow:0 2px 14px rgba(15,23,42,.06)}}
.grid2{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.grid3{{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}}
@media(max-width:900px){{.grid2,.grid3{{grid-template-columns:1fr}}}}
/* 表 */
table{{width:100%;border-collapse:collapse;font-size:13.5px}}
th{{text-align:left;font-weight:700;color:#6b7280;font-size:12px;letter-spacing:.04em;
 padding:9px 10px;border-bottom:2px solid #e6eaf1;white-space:nowrap}}
td{{padding:10px;border-bottom:1px solid #eef1f6;vertical-align:middle}}
tr:last-child td{{border-bottom:none}}
.num{{text-align:right;font-variant-numeric:tabular-nums}}
.sm{{font-size:12.5px;color:#6b7280}}
.nowrap{{white-space:nowrap}}
.tag-red{{color:#c0392b}}.tag-green{{color:#389e0d}}
tr.hl{{background:#fffaf0}}
tbody tr:hover{{background:#fafbfd}}
.pill{{display:inline-block;font-size:11.5px;font-weight:700;border-radius:5px;padding:2.5px 8px;white-space:nowrap}}
.p-red{{background:#fdecea;color:#c0392b}}
.p-green{{background:#eaf7e6;color:#2f7a0c}}
.p-amber{{background:#fdf4e3;color:#a86800}}
.dot{{display:inline-block;width:9px;height:9px;border-radius:2.5px;margin-right:7px;vertical-align:1px}}
/* 人群卡 */
.pcard{{background:#fff;border-radius:14px;padding:22px 24px;box-shadow:0 2px 14px rgba(15,23,42,.06);
 border-top:3px solid #2f4b8f}}
.ph{{display:flex;align-items:baseline;justify-content:space-between;gap:10px}}
.pname{{font-size:17px;font-weight:800;color:#0f172a}}
.pn{{font-size:12px;color:#8b95a5;font-variant-numeric:tabular-nums}}
.pneed{{font-size:15px;font-weight:700;color:#c0392b;margin:8px 0 12px}}
.pmeta{{display:flex;flex-wrap:wrap;gap:6px 16px;font-size:12px;color:#6b7280;margin-bottom:14px}}
.pmeta b{{color:#1f2937}}
.plabel{{font-size:11px;font-weight:700;color:#9aa3af;letter-spacing:.08em;margin-bottom:6px}}
.pills{{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px}}
.pk{{font-size:12.5px;color:#42506b;line-height:1.9}}
.pev{{font-size:11.5px;color:#9aa3af;margin-top:10px;padding-top:10px;border-top:1px dashed #e6eaf1}}
/* 图 */
.chart{{width:100%;height:420px}}
.tall{{height:480px}}
.legend{{font-size:12.5px;color:#6b7280;margin-top:12px;line-height:1.8}}
.legend b{{color:#1f2937}}
/* 交互 */
.ctrl{{display:grid;grid-template-columns:280px 1fr;gap:26px}}
@media(max-width:900px){{.ctrl{{grid-template-columns:1fr}}}}
.ctl-group{{margin-bottom:20px}}
.ctl-label{{font-size:11.5px;font-weight:700;color:#8b95a5;letter-spacing:.08em;margin-bottom:8px}}
.seg{{display:flex;flex-wrap:wrap;gap:6px}}
.seg button{{border:1px solid #e3e8f0;background:#fff;border-radius:8px;padding:7px 12px;font-size:13px;
 color:#42506b;cursor:pointer;font-family:inherit;transition:.15s}}
.seg button:hover{{border-color:#c3cddd}}
.seg button.on{{background:#2f4b8f;border-color:#2f4b8f;color:#fff;font-weight:700}}
input[type=range]{{width:100%;accent-color:#c0392b;margin-top:6px}}
.rv{{display:flex;justify-content:space-between;font-size:12px;color:#8b95a5;margin-top:2px}}
.out{{background:#f8fafc;border:1px solid #e8edf5;border-radius:12px;padding:22px 24px}}
.rank{{display:flex;align-items:center;gap:12px;padding:11px 0;border-bottom:1px solid #e8edf5}}
.rank:last-child{{border-bottom:none}}
.rk{{width:24px;height:24px;border-radius:7px;background:#2f4b8f;color:#fff;font-size:12px;font-weight:800;
 display:flex;align-items:center;justify-content:center;flex:none}}
.rk2{{background:#8b95a5}}.rk3{{background:#b6bec9}}
.rname{{font-weight:700;font-size:14.5px;min-width:110px}}
.rbar{{flex:1;height:7px;background:#e8edf5;border-radius:4px;overflow:hidden}}
.rbar i{{display:block;height:100%;border-radius:4px}}
.rval{{font-size:12.5px;color:#6b7280;font-variant-numeric:tabular-nums;min-width:52px;text-align:right}}
.alert{{border-radius:9px;padding:11px 15px;font-size:13px;margin-top:12px;line-height:1.7}}
.a-red{{background:#fdecea;color:#9c2f14;border-left:3px solid #c0392b}}
.a-green{{background:#eaf7e6;color:#2f7a0c;border-left:3px solid #389e0d}}
.a-amber{{background:#fdf4e3;color:#8a5600;border-left:3px solid #d48806}}
.big{{font-size:30px;font-weight:800;color:#0f172a;line-height:1.2}}
.kv{{display:flex;gap:26px;flex-wrap:wrap;margin-bottom:16px}}
.kv div{{font-size:12px;color:#8b95a5}}
.kv b{{display:block;font-size:19px;color:#0f172a;font-weight:800}}
/* 结论 */
.final{{background:#0f172a;color:#e8edf5;border-radius:16px;padding:38px 40px}}
.final h2{{color:#fff}}.final h2:before{{background:#f0b429}}
.final h2 .n{{background:rgba(255,255,255,.1);color:#f0b429}}
.final p{{color:#b6c2d4;font-size:15px}}
.final .q{{font-size:22px;font-weight:800;color:#fff;line-height:1.6;margin:18px 0 8px}}
.final .q em{{color:#f0b429;font-style:normal}}
footer{{text-align:center;color:#9aa3af;font-size:12px;margin-top:44px;line-height:1.9}}
.note{{font-size:12.5px;color:#8b95a5;border-left:2px solid #e3e8f0;padding-left:12px;margin:14px 0}}
</style>
</head>
<body>
<div class="wrap">

<div class="hero">
 <div class="kicker">Electronics · Selling-Point Matching Model</div>
 <h1>电子产品卖点匹配模型</h1>
 <p class="sub">一边是 6 类年轻人的情绪诉求，一边是 349 款笔记本在货架上喊的话。
 把两者对齐，就能看见哪里喊得太多、哪里根本没人喊，以及同一类人为什么在深夜和白天需要不同的卖点。</p>
 <div class="chips">
  <div class="chip">需求侧 <b>{M['persona_n']:,}</b> 条情绪样本</div>
  <div class="chip">人群 <b>6</b> 类</div>
  <div class="chip">产品侧 <b>{M['sku']}</b> 款笔记本</div>
  <div class="chip">累计销量 <b>{M['sales']/10000:.1f} 万</b></div>
  <div class="chip">标签归并覆盖 <b>{M['coverage']}%</b></div>
  <div class="chip">均价 <b>¥{M['median_price']:,}</b></div>
 </div>
</div>

<section>
 <h2><span class="n">01</span>两份数据，各管一段</h2>
 <p class="lead">这个模型不用问卷，也不用把两件事混成一件：人群从情绪数据来，货架从销售数据来。中间那层"把情绪翻译成产品利益"，才是模型真正要做的事。</p>
 <div class="grid2">
  <div class="card">
   <h3 style="margin-top:0">需求侧：年轻人在焦虑什么</h3>
   <p class="sm">来源：抖音年轻人情绪视频明细 <b>{M['persona_n']:,}</b> 条，含情绪主类、情绪极性、互动四件套（赞/评/藏/享）、发布时间、命中关键词。</p>
   <p class="sm">按情绪主类 + 关键词分成 6 类人群。每类的规模、负向率、深夜占比、主导互动行为，全部由数据算出。</p>
   <p class="note">这批人不是"笔记本买家抽样"。它回答的是"这代年轻人在意什么"，而不是"谁买了电脑"。两者之间靠下一节的转译规则连接——这是模型假设，不是观测事实。</p>
  </div>
  <div class="card">
   <h3 style="margin-top:0">产品侧：货架上在喊什么</h3>
   <p class="sm">来源：京东数码销售数据，清洗后锁定 <b>{M['sku']}</b> 款笔记本，累计销量 <b>{M['sales']/10000:.1f} 万</b> 件。原文件混入了手机、平板与配件，已按标题与标签剔除。</p>
   <p class="sm">每款机的卖点标签经关键词字典归并成 11 大类、38 个细分，覆盖 <b>{M['coverage']}%</b> 的标签。平均每款机讲 <b>{M['avg_cats']}</b> 个大类。</p>
   <p class="note">供给 = 讲这个卖点的机型数；需求 = 人群对该卖点的诉求权重。两边都归一化成 100%，才可比。</p>
  </div>
 </div>
</section>

<section>
 <h2><span class="n">02</span>货架的卖点结构</h2>
 <p class="lead">由内向外：品类 → 11 大类 → 38 个细分。面积按销量加权，一眼能看出钱花在哪句话上。</p>
 <div class="card">
  <div style="position:relative">
   <div id="sun" class="chart tall"></div>
   <div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);text-align:center;pointer-events:none;line-height:1.3">
    <div style="color:#fff;font-size:16px;font-weight:800">{M['sku']} 款</div>
    <div style="color:rgba(255,255,255,.75);font-size:10px;margin-top:1px">在售机型</div>
   </div>
  </div>
  <div id="catLegend" style="display:flex;flex-wrap:wrap;gap:6px 15px;margin-top:10px;font-size:12px"></div>
  <div class="legend"><b>性能/算力</b>被 {D['supply_cover']['性能/算力']:.1f}% 的机型提及，是绝对主线；
  <b>{zero_cat}</b>在 {M['sku']} 款里出现 <b>0</b> 次。</div>
 </div>
</section>

<section>
 <h2><span class="n">03</span>六类人群：把"年轻人"拆开</h2>
 <p class="lead">不用"Z 世代""年轻人"这种套话。每一类都由情绪标签、互动行为、发布时间三个维度切出来，并给出他们说出口的话和没说出口的诉求。</p>
 <div class="grid3">
 {persona_cards}
 </div>
 <div class="card" style="margin-top:20px">
  <h3 style="margin-top:0">每一类的 Top3 卖点是怎么来的</h3>
 <p class="sm">规则分两步，都可以逐条复核：</p>
 <p class="sm"><b>第一步，定诉求。</b>看主导互动行为——收藏率高说明"先存下、以后用"，对应能力型诉求；分享率高说明"替我说"，对应身份表达；评论率高说明"有话要说"，对应对话型；点赞为主说明"看过就走"，对应门槛型。再叠核心情绪（负向率、深夜占比）。</p>
 <p class="sm"><b>第二步，落卖点。</b>把诉求翻译成产品利益。例如"要一台不拖后腿的生产力"落到性能、存储、续航、便携；"要一个不用再纠结的选择"落到服务、存储、品牌；"要一个不被评判的空间"落到屏幕、续航、情绪故事。</p>
 <p class="note">这一步是分析判断，不是数据观测。权重 0–10 写在模型里，可以改——改完结果会变，这正是模型该有的样子。</p>
 </div>
</section>

<section>
 <h2><span class="n">04</span>需求与供给的错位</h2>
 <p class="lead">两边都归一化成注意力份额（合计 100%），才能相减。倍数 = 供给 ÷ 需求：大于 1 是"喊得比想要的多"，小于 1 是"想要的没人喊"。</p>
 <div class="card">
  <div id="gapChart" class="chart" style="height:460px"></div>
  <div class="legend"><b>红</b>=过度供给（倍数 &gt; 1.4）　<b>灰</b>=基本平衡　<b>绿</b>=供给不足（倍数 &lt; 0.6）　虚线 = 1.0 倍基准线</div>
 </div>
 <div class="card" style="margin-top:20px">
  <table>
   <thead><tr><th>卖点大类</th><th class="num">需求权重</th><th class="num">供给份额</th><th class="num">机型覆盖</th><th class="num">供给/需求</th><th>判定</th><th>说明</th></tr></thead>
   <tbody>{gap_rows}</tbody>
  </table>
 </div>
 <div class="grid3" style="margin-top:20px">
  <div class="card">
   <div class="kv"><div>最过剩<b>{top_gap['mult']:.2f} 倍</b></div></div>
   <p class="sm"><b>{top_gap['cat']}</b>：{top_gap['cover']:.1f}% 的机型都在讲，需求权重只有 {top_gap['demand']}%。
   它不是差异点，是及格线——不讲会被认为不合格，讲了也不会加分。</p>
  </div>
  <div class="card">
   <div class="kv"><div>最大的空位<b>{zero_cat}</b></div></div>
   <p class="sm">需求权重 {g[zero_cat]['demand']}%，供给 {g[zero_cat]['supply']}%——{M['sku']} 款机型里没有一款用情绪、文化、故事做卖点。
   全行业都在做参数说明书，没人做叙事。</p>
  </div>
  <div class="card">
   <div class="kv"><div>最该补的三项</div></div>
   <p class="sm">{'、'.join(f"{x['cat']}（{x['mult']:.2f} 倍）" for x in best_open)}。按"可承诺、可验证、覆盖低"筛出来的三样。
   都不是参数，而是"用起来舒服"的东西：撑一天、不出事、拿得动。</p>
  </div>
 </div>
</section>

<section>
 <h2><span class="n">05</span>人群 × 卖点：谁最在意什么</h2>
 <p class="lead">行是 6 类人群，列是 11 类卖点。颜色越深表示该类人群越在意。同一列在不同行之间拉开的差距，就是"这个卖点到底属于谁"。</p>
 <div class="card">
  <div id="heat" class="chart" style="height:400px"></div>
  <div class="legend">读法：横向看一个人群——它最亮的几格就是它的 Top 卖点；纵向看一个卖点——最亮的那一行就是它真正的目标人群。
  同一格在不同人群间的差异，比绝对值更有意义。</div>
 </div>
</section>

<section>
 <h2><span class="n">06</span>一个必须修正的判断：便携不是假需求</h2>
 <p class="lead">如果只看销量，"讲便携的机型卖得差"会被误读成"便携没人要"。把机型按"讲不讲性能"再切一刀，结论反过来——不是便携无效，是<b>只讲便携、不讲性能</b>的机器卖不动。</p>
 <div class="grid2">
  <div class="card">
   <table>
    <thead><tr><th>机型分组</th><th class="num">款数</th><th class="num">均价</th><th class="num">销量中位</th><th class="num">带性能卖点</th></tr></thead>
    <tbody>{verify_rows}</tbody>
   </table>
   <p class="note">同样的便携卖点，加上性能一起讲，销量中位从 {v_po['sales_med']:,} 跳到 {v_pp['sales_med']:,}，是 <b>{port_mult} 倍</b>，
   直接追平全市场中位（{v_all['sales_med']:,}）。</p>
  </div>
  <div class="card">
   <div id="portChart" class="chart" style="height:300px"></div>
   <p class="sm" style="margin-top:14px">结论：便携的需求是真的（需求权重 {g['便携/重量']['demand']}%），
   问题出在供给方式——市场把"便携"和"低配"绑在了一起卖。{v_po['n']} 款只讲便携的机器里，
   带性能卖点的<b>一款都没有</b>，价格也没便宜多少（{v_po['price']:,} vs {v_pp['price']:,}）。
   消费者要的是"又轻又能打"，货架上只有"轻但打不动"。</p>
  </div>
 </div>
 <div class="alert a-amber">
  <b>方法论提醒：</b>弱相关不等于无效。做卖点效率分析时，如果某个卖点看起来"讲了没用"，
  先检查它是不是被绑定在了弱势产品上——这是共线性，不是需求的判决书。
 </div>
</section>

<section>
 <h2><span class="n">07</span>动态匹配模型</h2>
 <p class="lead">同一个产品，开学季和双 11、深夜和白天、新品期和清仓期，该讲的卖点必须不一样。下面这个面板就是模型本体：改变任意一个输入，输出的卖点组合会跟着变。</p>
 <div class="card">
  <div class="ctrl">
   <div>
    <div class="ctl-group">
     <div class="ctl-label">人群</div>
     <div class="seg" id="segPersona"></div>
    </div>
    <div class="ctl-group">
     <div class="ctl-label">价格（元）</div>
     <input type="range" id="rPrice" min="2500" max="22000" step="100" value="7000">
     <div class="rv"><span>¥2,500</span><span id="vPrice">¥7,000</span><span>¥22,000</span></div>
    </div>
    <div class="ctl-group">
     <div class="ctl-label">投放时段</div>
     <div class="seg" id="segSlot"></div>
    </div>
    <div class="ctl-group">
     <div class="ctl-label">情绪状态</div>
     <div class="seg" id="segPol"></div>
    </div>
    <div class="ctl-group">
     <div class="ctl-label">产品阶段</div>
     <div class="seg" id="segStage"></div>
    </div>
   </div>
   <div class="out">
    <div class="kv">
     <div>目标人群<b id="oName">—</b></div>
     <div>价格带<b id="oTier">—</b></div>
     <div>该类人群规模<b id="oN">—</b></div>
     <div>该档机型数<b id="oSku">—</b></div>
    </div>
    <div class="ctl-label" style="margin-bottom:10px">动态加权后的 Top3 卖点</div>
    <div id="oRank"></div>
    <div id="oAlert"></div>
   </div>
  </div>
 </div>
 <div class="note" style="margin-top:16px">
  <b>现场可以这样演示：</b>选「精神内耗者」+ 7,000 元，时段从「白天」切到「深夜」——
  Top1 会从「服务/售后」变成「文化/情绪故事」；再切到「清仓期」，价格会顶上来。
  一个人群、一款产品，三种说法。这就是动态匹配和静态表格的区别。
 </div>
 
 <div class="grid2" style="margin-top:20px">
  <div class="card">
   <h3 style="margin-top:0">模型公式</h3>
   <p class="sm" style="font-family:ui-monospace,Menlo,monospace;background:#f8fafc;border:1px solid #e8edf5;
   border-radius:8px;padding:14px 16px;line-height:2;color:#1f2937">
   Score(人群 i, 卖点 j) =<br>
   &nbsp;&nbsp;需求权重(i, j)<br>
   &nbsp;&nbsp;× 时段因子(时段, j)<br>
   &nbsp;&nbsp;× 情绪因子(极性, j)<br>
   &nbsp;&nbsp;× 阶段因子(产品阶段, j)<br>
   &nbsp;&nbsp;× 竞争因子(价位 t, j)</p>
   <p class="sm">竞争因子：该价位下，讲卖点 j 的机型占该价位全部提及的比例。
   占比 ≥ 25% 记 0.75（红海，切进去也难被看见）；15–25% 记 0.88；≤ 3% 记 1.30（空白，讲了就是唯一）；其余 1.0。</p>
  </div>
  <div class="card">
   <h3 style="margin-top:0">因子的取值来源</h3>
   <table>
    <thead><tr><th>因子</th><th>依据</th><th>示例</th></tr></thead>
    <tbody>
     <tr><td class="nowrap"><b>时段</b></td><td>人群深夜活跃度与情绪极性随时间的变化</td><td class="sm">深夜：情绪故事 ×1.55、性能 ×0.70</td></tr>
     <tr><td class="nowrap"><b>情绪</b></td><td>负向 / 正向情绪下的诉求差异</td><td class="sm">负向：服务 ×1.30、文化 ×1.35</td></tr>
     <tr><td class="nowrap"><b>阶段</b></td><td>新品靠参数立信、清仓靠价格走量</td><td class="sm">清仓期：价格 ×1.50、性能 ×0.75</td></tr>
     <tr><td class="nowrap"><b>竞争</b></td><td>该价位各卖点的机型密度（真实计数）</td><td class="sm">学生档性能 33 款，占 26% → ×0.75</td></tr>
    </tbody>
   </table>
   <p class="note">时段因子不看"流量高峰"，看"情绪浓度"。深夜的互动量其实低于傍晚，但负向率高出十多个百分点——
   深夜不是更大的流量池，是更浓的情绪池。</p>
  </div>
 </div>
</section>

<section>
 <h2><span class="n">08</span>供给应该怎么变</h2>
 <p class="lead">不是"多加几个卖点"，而是把预算从过剩的地方挪到缺口的地方。三条动作，按可执行性排序。</p>
 <div class="grid3">
  <div class="card">
   <h3 style="margin-top:0">一、把服务从条款变卖点</h3>
   <p class="sm">需求权重 {g['服务/售后']['demand']}%，供给份额 {g['服务/售后']['supply']}%（{g['服务/售后']['cover']:.1f}% 覆盖），倍数 {g['服务/售后']['mult']}。
   它是唯一一个"高需求 + 低供给 + 可承诺"的卖点。</p>
   <p class="sm">做法：把保修、上门、以换代修从详情页底部条款提到主图第二屏，用一句话说清"坏了怎么办"。</p>
  </div>
  <div class="card">
   <h3 style="margin-top:0">二、把续航和重量从参数变场景</h3>
   <p class="sm">续航倍数 {g['续航/电池']['mult']}、服务 {g['服务/售后']['mult']}、便携 {g['便携/重量']['mult']}，是三个最大的真缺口。
   但现在货架上的写法是"70Wh 大电池""1.3kg"，用户读不懂。</p>
   <p class="sm">做法：换成"从早八到末班车不用找插座""通勤地铁单手拎"。并且必须和性能捆绑——
   第 06 节已经证明，单讲轻薄的机器卖不动。</p>
  </div>
  <div class="card">
   <h3 style="margin-top:0">三、把情绪叙事留给一个人群试</h3>
   <p class="sm">{zero_cat}的需求权重 {g[zero_cat]['demand']}%，供给 0。但本品类整体是参数驱动，
   全线铺开风险高。</p>
   <p class="sm">做法：先在夜行孤岛者（{PS[0]['share']}%，负向 {PS[0]['neg']}%）这一个群体试——
   他们要的不是"快乐"，是"一个不被评判的空间"。别做励志，做陪伴。</p>
  </div>
 </div>
 <div class="card" style="margin-top:20px">
  <h3 style="margin-top:0">不该动的三件事</h3>
  <table>
   <thead><tr><th>卖点</th><th class="num">倍数</th><th>为什么不能撤</th></tr></thead>
   <tbody>
    <tr><td><b>性能/算力</b></td><td class="num tag-red">{g['性能/算力']['mult']:.2f}</td>
     <td class="sm">过度供给不等于可以不做。{g['性能/算力']['cover']:.1f}% 的机型在讲，它已经是及格线——撤掉会被直接判定不合格。
     该做的是<b>降预算、保覆盖</b>：从主推位退到参数区，不再当差异化讲。</td></tr>
    <tr><td><b>屏幕/显示</b></td><td class="num tag-red">{g['屏幕/显示']['mult']:.2f}</td>
     <td class="sm">需求权重 {g['屏幕/显示']['demand']}% 是全部卖点里最高的，确实人人都在意。问题不是不该讲，
     而是讲法同质化（2.5K、高刷、OLED）。它该从"参数"变成"看得见的对比"。</td></tr>
    <tr><td><b>价格/补贴</b></td><td class="num tag-green">{g['价格/补贴']['mult']:.2f}</td>
     <td class="sm">这个倍数低不代表缺口——价格不是靠详情页"讲"出来的，是做活动做出来的。它属于运营动作，不是卖点。</td></tr>
   </tbody>
  </table>
 </div>
</section>

<section>
 <h2><span class="n">09</span>模型能做什么、不能做什么</h2>
 <div class="grid2">
  <div class="card">
   <h3 style="margin-top:0">能做的</h3>
   <p class="sm">· 给定人群、价位、时段、阶段，排出该讲的卖点优先级。</p>
   <p class="sm">· 识别某个价位下"已经被讲烂"的卖点，避免撞车。</p>
   <p class="sm">· 把"某卖点没人讲"和"某卖点讲了没用"区分开——第 06 节就是例子。</p>
   <p class="sm">· 作为内容投放的排期依据：同一款机，开学季推性能、双 11 推价格、清仓推服务。</p>
  </div>
  <div class="card">
   <h3 style="margin-top:0">不能做的</h3>
   <p class="sm">· <b>不能预测销量。</b>卖点只是解释变量之一，价格、渠道、品牌势能、评价数都在里面。</p>
   <p class="sm">· <b>不能证明因果。</b>数据是截面观测，相关不等于因果。</p>
   <p class="sm">· <b>不能代表全部消费者。</b>需求侧来自短视频情绪样本，偏年轻、偏表达欲强，
   对商务采购、企业客户不适用。</p>
   <p class="sm">· <b>权重是可调的判断，不是测量值。</b>换一组权重，结论会变——所以规则必须写出来，让人能反驳。</p>
  </div>
 </div>
</section>

<section>
 <div class="final">
  <h2><span class="n">结</span>卖点之后的人心</h2>
  <p>这份数据里最刺眼的不是某个卖点占了 {g['性能/算力']['cover']:.1f}%，而是 {zero_cat}在 {M['sku']} 款机型里出现了 0 次。
  一个行业把话说到极致的参数上，就意味着它已经不再描述人。</p>
  <p>六类人群给了六个不同的答案：夜行孤岛者要一个不被评判的空间，赶路打工人要一台不拖后腿的机器，
  精神内耗者要一个不用再纠结的选择，向上生长者要一次值得的投资，佛系发疯人要一台够用就行的设备，
  被推着走的人要一个能交代的决定。</p>
  <div class="q">他们买的从来不是参数，是<em>参数能替他们解决的那件心事</em>。</div>
  <p>所以卖点的终点不是"我有什么"，而是"你要的那个东西，我知道是什么"。
  参数会过时，被说中的那句话说出口之后，会留很久。</p>
 </div>
</section>

<footer>
 需求侧：{M['persona_src']}（{M['persona_n']:,} 条）　·　产品侧：{M['product_src']}（{M['sku']} 款，采集于 2026-04-10）<br>
 所有占比与倍数均为真实计算；人群到卖点的权重为公开规则下的分析判断。
</footer>

</div>
<script>{ECH}</script>
<script>
const DATA = {DATA_JSON};
const CATS = DATA.cats, PS = DATA.personas, TIERS = DATA.tiers;
const COL = {json.dumps(COL, ensure_ascii=False)};
const fmt = n => n.toLocaleString('en-US');

// 图例
(function(){{
 const box = document.getElementById('catLegend');
 CATS.forEach(c => {{
  const cov = DATA.supply_cover[c];
  const el = document.createElement('span');
  el.style.cssText = 'display:inline-flex;align-items:center;gap:5px;color:#374151;font-weight:600';
  el.innerHTML = `<i style="width:10px;height:10px;border-radius:3px;background:${{COL[c]}};display:inline-block"></i>${{c}}<span style="color:#9aa3af;font-weight:400">${{cov}}%</span>`;
  box.appendChild(el);
 }});
}})();

// 旭日图
(function(){{
 const TOTAL = DATA.meta.sales;
 const topSub = (DATA.sun_data[0].children||[])[0] || {{name:'—',value:0}};
 echarts.init(document.getElementById('sun')).setOption({{
  tooltip:{{trigger:'item', formatter:p=>`${{p.name}}<br>${{fmt(p.value)}} 件`}},
  series:[{{
   type:'sunburst', center:['50%','50%'], sort:null, radius:['16%','86%'],
   itemStyle:{{borderColor:'#fff',borderWidth:1.5}},
   emphasis:{{focus:'ancestor'}},
   levels:[
    {{r0:'0%',r:'0%'}},
    {{r0:'0%',r:'16%',itemStyle:{{color:'#2f4b8f',borderWidth:0}},
     label:{{position:'center',color:'#fff',fontSize:11,fontWeight:800}}}},
    {{r0:'16%',r:'48%',label:{{rotate:0,color:'#fff',fontSize:11,fontWeight:800}}}},
    {{r0:'48%',r:'86%',label:{{rotate:'radial',color:'#374151',fontSize:8,fontWeight:600}}}}
   ],
   data:[{{name:DATA.meta.sku+' 款', itemStyle:{{color:'#2f4b8f'}}, label:{{show:false}},
    children: DATA.sun_data.map(c=>{{
     const big = c.value/TOTAL > 0.065;
     return {{name:c.name, value:c.value, itemStyle:{{color:COL[c.name]}},
      label:{{show:big, formatter:c.name.split('/')[0]}},
      children:(c.children||[]).map((s,i)=>({{name:s.name, value:s.value,
       itemStyle:{{color:COL[c.name], opacity:0.85-Math.min(i,5)*0.10}},
       label:{{show: s.value/TOTAL > 0.045}}}}))}};
    }})}}]
  }}]
 }});
}})();

// 供需倍数图
(function(){{
 const rows = DATA.gap.slice().reverse();
 echarts.init(document.getElementById('gapChart')).setOption({{
  grid:{{left:106,right:64,top:24,bottom:34}},
  tooltip:{{trigger:'axis',axisPointer:{{type:'shadow'}},
   formatter:p=>{{const d=rows[p[0].dataIndex];
    return `${{d.cat}}<br>供给 ${{d.supply}}%　需求 ${{d.demand}}%<br>倍数 ${{d.mult===null?'—':d.mult.toFixed(2)}}`}}}},
  xAxis:{{type:'value', max:3.6, axisLine:{{lineStyle:{{color:'#dfe4ec'}}}},
   splitLine:{{lineStyle:{{color:'#f0f3f8'}}}}, axisLabel:{{color:'#8b95a5',fontSize:11}}}},
  yAxis:{{type:'category', data:rows.map(d=>d.cat),
   axisLabel:{{color:'#374151',fontSize:12,fontWeight:600}}, axisLine:{{show:false}}, axisTick:{{show:false}}}},
  series:[{{
   type:'bar', barWidth:15,
   data: rows.map(d=>{{
    const m = d.mult===null?0:d.mult;
    const col = m>=1.4 ? '#c0392b' : (m<0.6 ? '#389e0d' : '#9aa3af');
    return {{value:m, itemStyle:{{color:col, borderRadius:[0,4,4,0]}},
      label:{{position: m===0 ? 'insideRight' : 'right'}}}};
   }}),
   label:{{show:true, color:'#374151', fontSize:11.5, fontWeight:700,
    formatter:p=>p.value===0?'0':p.value.toFixed(2)+'×'}},
   markLine:{{silent:true, symbol:'none', data:[{{xAxis:1}}],
    lineStyle:{{color:'#8b95a5',type:'dashed',width:1}},
    label:{{formatter:'1.0 基准',position:'end',color:'#8b95a5',fontSize:10.5}}}}
  }}]
 }});
}})();

// 热力图：人群 × 卖点
(function(){{
 const names = PS.map(p=>p.name);
 const d = [];
 PS.forEach((p,i)=>CATS.forEach((c,j)=>d.push([j,i,p.need[c]])));
 echarts.init(document.getElementById('heat')).setOption({{
  grid:{{left:96,right:30,top:16,bottom:76}},
  tooltip:{{formatter:p=>`${{names[p.value[1]]}} × ${{CATS[p.value[0]]}}<br>需求权重 ${{p.value[2]}}%`}},
  xAxis:{{type:'category',data:CATS,splitArea:{{show:true}},
   axisLabel:{{color:'#374151',fontSize:10.5,interval:0,rotate:32}},
   axisLine:{{show:false}},axisTick:{{show:false}}}},
  yAxis:{{type:'category',data:names,inverse:true,splitArea:{{show:true}},
   axisLabel:{{color:'#374151',fontSize:11.5,fontWeight:600}},
   axisLine:{{show:false}},axisTick:{{show:false}}}},
  visualMap:{{min:4.5,max:11,calculable:false,orient:'horizontal',left:'center',bottom:6,
   itemWidth:12,itemHeight:90,textStyle:{{color:'#8b95a5',fontSize:10.5}},
   inRange:{{color:['#f4f7fc','#c9d9f0','#7ba3dd','#2f4b8f']}}}},
  series:[{{type:'heatmap',data:d,
   label:{{show:true,color:'#1f2937',fontSize:10,formatter:p=>p.value[2]}},
   itemStyle:{{borderColor:'#fff',borderWidth:2}},
   emphasis:{{itemStyle:{{shadowBlur:8,shadowColor:'rgba(47,75,143,.4)'}}}}}}]
 }});
}})();

// 便携验证
(function(){{
 const v = DATA.verify;
 echarts.init(document.getElementById('portChart')).setOption({{
  grid:{{left:62,right:24,top:42,bottom:58}},
  tooltip:{{trigger:'axis',formatter:p=>{{const d=v[p[0].dataIndex];
   return `${{d.label}}<br>款数 ${{d.n}}　均价 ¥${{fmt(d.price)}}<br>销量中位 ${{fmt(d.sales_med)}}`}}}},
  xAxis:{{type:'category',data:v.map(d=>d.label.replace('、','\\n')),
   axisLabel:{{color:'#374151',fontSize:10.5,interval:0,width:76,overflow:'break'}},
   axisLine:{{lineStyle:{{color:'#dfe4ec'}}}},axisTick:{{show:false}}}},
  yAxis:{{type:'value',name:'销量中位（件）',nameLocation:'end',nameGap:12,
   nameTextStyle:{{color:'#8b95a5',fontSize:10.5,align:'left'}},
   splitLine:{{lineStyle:{{color:'#f0f3f8'}}}},axisLabel:{{color:'#8b95a5',fontSize:10.5}}}},
  series:[{{type:'bar',barWidth:38,
   data:v.map((d,i)=>({{value:d.sales_med,
    itemStyle:{{color: i===2?'#c0392b':(i===3?'#389e0d':'#c9d2e0'),borderRadius:[5,5,0,0]}}}})),
   label:{{show:true,position:'top',color:'#374151',fontSize:10.5,fontWeight:700,
    formatter:p=>fmt(p.value)}}}}]
 }});
}})();

// ---------- 动态匹配 ----------
const stageNames = ['新品期','成长期','清仓期'];
let cur = {{persona:'夜行孤岛者', price:7000, slot:'白天 7-17', pol:'混合', stage:'新品期'}};

function tierOf(p){{ return TIERS.find(t=>p>=t.lo && p<t.hi) || TIERS[4]; }}

function compute(){{
 const p = PS.find(x=>x.name===cur.persona);
 const tier = tierOf(cur.price);
 const compRow = DATA.comp[tier.key];
 const compTotal = CATS.reduce((a,c)=>a+(compRow[c]||0),0) || 1;
 const rows = CATS.map(c=>{{
  const base = p.need[c];
  const tf = DATA.time[cur.slot][c];
  const pf = DATA.pol[cur.pol][c];
  const sf = DATA.stage[cur.stage][c];
  const cs = (compRow[c]||0)/compTotal;
  let cf = 1.0;
  if(cs >= 0.25) cf = 0.75; else if(cs >= 0.15) cf = 0.88; else if(cs <= 0.03) cf = 1.30;
  const score = base*tf*pf*sf*cf;
  return {{c, base, tf, pf, sf, cf, cs, score, sku: compRow[c]||0}};
 }}).sort((a,b)=>b.score-a.score);
 const mx = rows[0].score;
 return {{rows, tier, p, mx}};
}}

function render(){{
 const {{rows, tier, p, mx}} = compute();
 document.getElementById('oName').textContent = p.name;
 document.getElementById('oTier').textContent = tier.key + '（' + tier.name + '）';
 document.getElementById('oN').textContent = p.n + '（' + p.share + '%）';
 document.getElementById('oSku').textContent = DATA.tier_n[tier.key] + ' 款';

 const top = rows.slice(0,3);
 document.getElementById('oRank').innerHTML = top.map((r,i)=>{{
  const w = Math.round(r.score/mx*100);
  const col = COL[r.c];
  const rk = ['rk','rk rk2','rk rk3'][i];
  return `<div class="rank"><div class="${{rk}}">${{i+1}}</div>
   <div class="rname">${{r.c}}</div>
   <div class="rbar"><i style="width:${{w}}%;background:${{col}}"></i></div>
   <div class="rval">${{w}} 分</div>
   <div class="rval" style="min-width:66px;font-size:11.5px">${{r.sku}} 款竞品</div></div>`;
 }}).join('');

 // 预警
 const alerts = [];
 const t0 = top[0];
 if(t0.cs >= 0.25) alerts.push(`<div class="alert a-red"><b>红海预警：</b>${{t0.c}}在该价位已有 ${{t0.sku}} 款机型在讲（占该价位提及的 ${{(t0.cs*100).toFixed(0)}}%）。
  它仍是这类人群的第一诉求，但<b>不能当差异化讲</b>——建议保覆盖、降预算，把差异化预算转给第 2、3 位。</div>`);
 if(cur.stage==='清仓期' && t0.c!=='价格/补贴')
  alerts.push(`<div class="alert a-amber"><b>阶段提醒：</b>清仓期的核心是走量，价格权重已被放大 1.5 倍，但它没进 Top3。
   说明这类人群对该价位不敏感，或该价位的价格战已无空间。</div>`);
 const blank = rows.filter(r=>r.sku===0 && r.base>=7).slice(0,2);
 if(blank.length) alerts.push(`<div class="alert a-green"><b>空白机会：</b>
  ${{blank.map(r=>r.c).join('、')}} 在该价位一款机型都没讲，而这群人对它的诉求权重在 7 以上——讲了就是唯一。</div>`);
 const near = rows.slice(3,6).map(r=>r.c).filter(c=>!blank.some(b=>b.c===c)).slice(0,2);
 if(near.length) alerts.push(`<div class="alert a-amber"><b>次选：</b>${{near.join('、')}}。主卖点预算不足时从这里补位，比硬推更后面的安全。</div>`);
 const heavy = CATS.map(c=>({{c, sku:DATA.comp[tier.key][c]||0}})).sort((a,b)=>b.sku-a.sku)[0];
 alerts.push(`<div class="alert a-amber"><b>该价位最挤的赛道：</b>${{heavy.c}}，${{heavy.sku}} 款机型在讲（占该档 ${{DATA.tier_n[tier.key]}} 款的 ${{(heavy.sku/DATA.tier_n[tier.key]*100).toFixed(0)}}%）。切进去要想清楚凭什么被看见。</div>`);
 document.getElementById('oAlert').innerHTML = alerts.join('');
}}

function buildSeg(id, items, key, label){{
 const box = document.getElementById(id);
 box.innerHTML = '';
 items.forEach(v=>{{
  const b = document.createElement('button');
  b.textContent = label?label(v):v;
  if(cur[key]===v) b.classList.add('on');
  b.onclick = ()=>{{ cur[key]=v; buildSeg(id,items,key,label); render(); }};
  box.appendChild(b);
 }});
}}

buildSeg('segPersona', PS.map(p=>p.name), 'persona');
buildSeg('segSlot', DATA.slots, 'slot', v=>v.replace(' ',''));
buildSeg('segPol', ['负向','混合','正向'], 'pol');
buildSeg('segStage', stageNames, 'stage');

const rp = document.getElementById('rPrice');
rp.oninput = ()=>{{
 cur.price = +rp.value;
 document.getElementById('vPrice').textContent = '¥' + (+rp.value).toLocaleString('en-US');
 render();
}};
render();

window.addEventListener('resize',()=>{{
 document.querySelectorAll('.chart').forEach(el=>{{
  const c = echarts.getInstanceByDom(el); if(c) c.resize();
 }});
}});
</script>
</body>
</html>'''

open('电子产品卖点匹配模型.html', 'w', encoding='utf-8').write(HTML)
print('written', len(HTML), 'chars')
