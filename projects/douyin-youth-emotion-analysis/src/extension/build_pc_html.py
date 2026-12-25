# -*- coding: utf-8 -*-
import json
P = json.load(open('product.json', encoding='utf-8'))
M = json.load(open('match.json', encoding='utf-8'))
meta = P['meta']; cfg = meta['cfg']

D = {'cats': P['cats'], 'overall': P['overall'], 'sun': P['sun_data'],
     'tier': M['tier_tab'], 'eff_sets': M['eff_sets'], 'lift': M['lift'],
     'prof_all': M['prof_all'], 'overall_top': M['overall_top'],
     'tier_med': M['tier_med'], 'elastic': M['elastic'], 'meta': meta,
     'gap': M['gap_rows'], 'r2_match': M['r2_match']}
DATA_JSON = json.dumps(D, ensure_ascii=False)

COL = {'性能/算力':'#2f4b8f','屏幕/显示':'#5b8ff9','服务/售后':'#c0392b','存储/内存':'#d97706',
       '价格/补贴':'#389e0d','接口/外设':'#7c3aed','品牌/信任':'#4b5563','续航/电池':'#0891b2',
       '外观/颜值':'#db2777','便携/重量':'#84cc16','文化/情绪故事':'#94a3b8'}

def fnum(n):
    return f'{n:,}'
def wan(n):
    return f'{n/10000:.0f} 万' if n >= 10000 else f'{n:,}'

# ---- 动态生成：卖点结构表 ----
NOTE = {'性能/算力':'绝对主线，几乎是入场券','屏幕/显示':'第二战场，高刷与 OLED 是主力话术',
        '服务/售后':'讲的人最少，卖得却不少','存储/内存':'16G/1T 已成标配话术',
        '价格/补贴':'国补券，转化利器','接口/外设':'小众但稳定','品牌/信任':'讲得最多、转化最差',
        '续航/电池':'被高估的焦虑点','外观/颜值':'叫好不叫座','便携/重量':'最典型的"讲了没用"',
        '文化/情绪故事':'无人区，但在本品类需谨慎'}
rows_struct = []
for o in sorted(P['overall'], key=lambda x: -x['share']):
    c = o['cat']
    cls = ' tag-red' if o['share'] == 0 else ''
    rows_struct.append(
        f'<tr><td><b>{c}</b></td><td class="num{cls}">{o["share"]:.2f}%</td>'
        f'<td class="num">{o["sku"]}</td><td class="num">{o["sku"]/meta["laptop_sku"]*100:.1f}%</td>'
        f'<td>{NOTE.get(c,"")}</td></tr>')
struct_rows = '\n'.join(rows_struct)

# ---- 动态生成：供需表 ----
ZONE_LABEL = {'lightblue':'<span class="pill p-green">被低估</span>',
              'blue':'<span class="pill p-green">蓝海</span>',
              'gray':'<span class="pill p-amber">边缘</span>',
              'red':'<span class="pill p-red">高估</span>'}
JUDGE = {'服务/售后':('被严重低估','p-green'),'性能/算力':('及格线，非差异点','p-amber'),
         '价格/补贴':('促销刚需，非差异点','p-amber'),'存储/内存':('稳健','p-amber'),
         '屏幕/显示':('已饱和','p-amber'),'接口/外设':('边缘化','p-amber'),
         '外观/颜值':('高估','p-red'),'续航/电池':('高估','p-red'),
         '便携/重量':('最被高估','p-red'),'品牌/信任':('喊了没用','p-red'),
         '文化/情绪故事':('空位','p-amber')}
rows_gap = []
for g in sorted(M['gap_rows'], key=lambda x: -(x['gap'] or 0)):
    c = g['cat']; gap = g['gap']
    jt, jc = JUDGE.get(c, ('—','p-amber'))
    gc = 'tag-green' if gap > 0 else ('tag-red' if gap < -1 else '')
    ec = 'tag-green' if (g['eff'] or 0) >= 1.5 else ('tag-red' if (g['eff'] or 1) < 0.6 else '')
    rows_gap.append(
        f'<tr><td><b>{c}</b></td><td class="num">{g["supply"]:.1f}%</td>'
        f'<td class="num">{g["demand"]:.1f}%</td>'
        f'<td class="num {gc}">{gap:+.1f}</td>'
        f'<td class="num {ec}">{"—" if g["eff"] is None else f"{g['eff']:.2f}"}</td>'
        f'<td><span class="pill {jc}">{jt}</span></td></tr>')
gap_rows = '\n'.join(rows_gap)

# ---- 动态生成：价位表（按价位内效率） ----
TIER_LABEL = {'<4k':('&lt;4k','学生'),'4-6.5k':('4–6.5k','职场新人'),'6.5-9.5k':('6.5–9.5k','创作者'),
              '9.5-15k':('9.5–15k','商务'),'>15k':('&gt;15k','旗舰')}
rows_tier = []
for t, v in M['tier_tab'].items():
    effs = sorted([r for r in v['rows'] if r['eff']], key=lambda x: -x['eff'])
    top = ' / '.join(r['cat'] for r in effs[:3])
    bad = ' / '.join(r['cat'] for r in reversed(effs[-2:]) if r['eff'] < 0.5) or '—'
    lab, nm = TIER_LABEL[t]
    rows_tier.append(f'<tr><td><b>{lab}</b> {nm}</td><td class="num">{v["n"]}</td>'
                     f'<td>{top}</td><td style="color:#8c2b20">{bad}</td></tr>')
tier_rows = '\n'.join(rows_tier)

# 关键数字
top_sub = P['sun_data'][0]['children'][0] if P['sun_data'][0]['children'] else {'name':'处理器','value':0}
perf_share = next(o['share'] for o in P['overall'] if o['cat']=='性能/算力')
serv = next(g for g in M['gap_rows'] if g['cat']=='服务/售后')
store_lift = M['lift']['存储/内存']; scr_lift = M['lift']['屏幕/显示']
serv_lift = M['lift']['服务/售后']; perf_lift = M['lift']['性能/算力']
port_lift = M['lift']['便携/重量']; brand_lift = M['lift']['品牌/信任']

echarts_js = open('echarts.min.js', encoding='utf-8').read()

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>电子产品卖点供需匹配模型 · 笔记本品类</title>
<script>__ECHARTS__</script>
<style>
:root{
 --bg:#eef1f6; --panel:#fff; --panel2:#f6f8fc; --line:#e3e8ef;
 --ink:#1f2937; --ink2:#374151; --muted:#6b7280; --muted2:#9aa3af;
 --red:#c0392b; --red-soft:#fdf0ee; --red-line:#f3c8c2;
 --green:#2f7d32; --green-soft:#eef7ee; --green-line:#b7d9b8;
 --amber:#b7791f; --amber-soft:#fdf6e7; --amber-line:#f0dcae;
 --blue:#2f4b8f; --cyan:#0e7490;
 --shadow:0 2px 10px rgba(31,41,55,.06), 0 1px 3px rgba(31,41,55,.08);
}
*{box-sizing:border-box;}
body{margin:0;background:var(--bg);color:var(--ink);
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei","Segoe UI",sans-serif;
 line-height:1.75;font-size:15px;-webkit-font-smoothing:antialiased;}
.wrap{max-width:1160px;margin:0 auto;padding:0 28px 80px;}
.hero{background:linear-gradient(135deg,#fff 0%,#f4f7fb 100%);border:1px solid var(--line);
 border-radius:0 0 18px 18px;box-shadow:var(--shadow);padding:40px 40px 32px;margin-bottom:8px;}
.hero .kicker{font-size:12.5px;letter-spacing:2px;color:var(--red);font-weight:700;}
.hero h1{font-size:29px;margin:8px 0 4px;font-weight:800;line-height:1.35;letter-spacing:.2px;}
.hero .sub{color:var(--muted);font-size:14px;margin:10px 0 0;max-width:840px;}
.hero .meta-row{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;}
.hero .chip{background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 12px;
 font-size:12.5px;color:var(--ink2);box-shadow:var(--shadow);}
.hero .chip b{color:var(--red);}
h2{font-size:21px;margin:46px 0 4px;padding:13px 18px;background:var(--panel);border:1px solid var(--line);
 border-left:5px solid var(--red);border-radius:10px;box-shadow:var(--shadow);font-weight:750;}
h3{font-size:16px;margin:22px 0 8px;color:var(--ink2);font-weight:700;}
.sub2{color:var(--muted);font-size:13.5px;margin:10px 2px 12px;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px;
 margin:14px 0;box-shadow:var(--shadow);}
.chart{width:100%;height:420px;}
.chart.tall{height:620px;}
.chart.sm{height:340px;}
table{width:100%;border-collapse:separate;border-spacing:0;margin:8px 0;font-size:13px;}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top;}
th{background:var(--panel2);color:var(--ink2);font-weight:700;border-top:1px solid var(--line);}
tr:first-child th:first-child{border-top-left-radius:8px;}
tr:first-child th:last-child{border-top-right-radius:8px;}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;}
td.ctr,th.ctr{text-align:center;}
.tag-red{color:var(--red);font-weight:800;}
.tag-green{color:var(--green);font-weight:800;}
.pill{display:inline-block;padding:1px 8px;border-radius:20px;font-size:11.5px;font-weight:600;}
.p-red{background:var(--red-soft);color:var(--red);border:1px solid var(--red-line);}
.p-green{background:var(--green-soft);color:var(--green);border:1px solid var(--green-line);}
.p-amber{background:var(--amber-soft);color:var(--amber);border:1px solid var(--amber-line);}
.note{background:var(--amber-soft);border:1px solid var(--amber-line);border-left:4px solid var(--amber);
 border-radius:8px;padding:12px 16px;color:#7a5b06;font-size:13px;margin:14px 0;line-height:1.7;}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;}
.grid3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;}
@media(max-width:860px){.grid,.grid3{grid-template-columns:1fr;}}
.legend{font-size:12px;color:var(--muted);margin-top:6px;line-height:1.7;}
.hl{color:var(--red);font-weight:700;}
.dl{background:var(--panel2);border:1px solid var(--line);border-left:4px solid var(--red);
 border-radius:8px;padding:12px 18px;margin:12px 0;line-height:1.85;font-size:13.5px;}
.dl b{color:var(--red);}
footer{color:var(--muted);font-size:12px;margin-top:46px;border-top:1px solid var(--line);
 padding-top:16px;line-height:1.7;}
.ctl{display:grid;grid-template-columns:310px 1fr;gap:16px;}
@media(max-width:860px){.ctl{grid-template-columns:1fr;}}
.tierbtns{display:flex;flex-direction:column;gap:6px;}
.tierbtns button{text-align:left;border:1px solid var(--line);background:#fff;border-radius:8px;
 padding:8px 12px;font-size:13px;cursor:pointer;color:var(--ink2);font-weight:600;transition:.15s;}
.tierbtns button.on{background:var(--blue);border-color:var(--blue);color:#fff;}
.tierbtns button small{display:block;font-weight:400;opacity:.78;font-size:11.5px;}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;}
.chip2{border:1px solid var(--line);background:#fff;border-radius:20px;padding:4px 11px;font-size:12.5px;
 cursor:pointer;color:var(--ink2);font-weight:600;transition:.15s;user-select:none;}
.chip2.on{color:#fff;border-color:transparent;}
.out{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;}
@media(max-width:860px){.out{grid-template-columns:1fr;}}
.stat{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:12px 14px;}
.stat .k{font-size:11.5px;color:var(--muted);font-weight:600;}
.stat .v{font-size:25px;font-weight:800;font-variant-numeric:tabular-nums;line-height:1.25;}
.stat .v small{font-size:13px;color:var(--muted);font-weight:600;margin-left:2px;}
.bar{height:8px;background:#e5e9f0;border-radius:6px;overflow:hidden;margin-top:6px;}
.bar i{display:block;height:100%;background:var(--blue);border-radius:6px;transition:width .3s;}
.verdict{margin-top:12px;border-radius:9px;padding:11px 14px;font-size:13px;line-height:1.7;}
.v-ok{background:var(--green-soft);border:1px solid var(--green-line);color:#1f5f22;}
.v-warn{background:var(--amber-soft);border:1px solid var(--amber-line);color:#7a5b06;}
.v-bad{background:var(--red-soft);border:1px solid var(--red-line);color:#8c2b20;}
.formula{font-family:"SF Mono",Consolas,monospace;font-size:12px;background:#f4f6f9;border:1px solid var(--line);
 border-radius:8px;padding:11px 14px;color:#1e3a5f;line-height:1.75;white-space:pre-wrap;}
</style>
</head>
<body>
<div class="wrap">

<div class="hero">
 <div class="kicker">PRODUCT · DEMAND · MATCH</div>
 <h1>电子产品卖点供需匹配模型</h1>
 <p class="sub">以京东笔记本品类为样本：把商品详情页里"卖家在喊的"与销售数据里"买家真实在买的"对齐，找出被高估与被低估的卖点，并给出一个可计算的匹配与预测模型。</p>
 <div class="meta-row">
  <span class="chip">在售机型 <b>__SKU__</b> 款</span>
  <span class="chip">累计销量 <b>__SALES__</b> 件</span>
  <span class="chip">卖点归并 <b>11</b> 大类 / 38 细分</span>
  <span class="chip">中位价 <b>__MEDIAN__</b> 元</span>
 </div>
</div>

<div class="note">
<b>两份数据是什么。</b><br>
<b>产品侧</b>：抓取京东笔记本搜索与详情页（标题、价格、销量、评论数、卖点标签、店铺），保留同时具备价格、卖点与销量的 <b>__SKU__</b> 款机型，采集于 2026-04-10。上千个原始标签经关键词字典归并为 11 个大类、38 个二级细分，覆盖率 <b>__COV__%</b>。<br>
<b>需求侧</b>：不用问卷，用<b>销量行为</b>反推——<b>供给份额</b>＝讲该卖点的机型数占比（卖家在喊什么），<b>需求份额</b>＝该卖点机型的销量占比（买家在买什么）。行为数据不会撒谎，比意向调研更可靠。
</div>

<h2>一 · 卖点结构：一款笔记本平均讲 __AVG__ 个卖点</h2>
<p class="sub2">把"i7-13620H""2.8K OLED""军标认证"这类原始标签归并成 11 大类，再由大类下钻到二级细分。下图内环是大类、外环是细分，扇形面积按<b>销量加权</b>——它反映的不是"多少款在讲"，而是"这些卖点带走了多少销量"。</p>
<div class="card"><div style="position:relative">
  <div id="sunChart" class="chart tall"></div>
  <div style="position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);text-align:center;pointer-events:none;line-height:1.3">
   <div style="color:#fff;font-size:16px;font-weight:800">__SKU__ 款</div>
   <div style="color:rgba(255,255,255,.75);font-size:10px;margin-top:1px">在售机型</div>
  </div>
 </div>
 <div id="catLegend" style="display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:10px;font-size:12px"></div>
 <div class="legend">读法：由内向外是"品类 → 大类 → 细分"。<b>性能/算力</b>一类就吃掉 __PERF__% 的销量注意力，其中「__TOPSUB__」单项 __TOPSUBV__ 件；<b>文化/情绪故事</b>在 __SKU__ 款机型里出现 0 次。</div></div>

<div class="card">
<table>
<tr><th>卖点大类</th><th class="num">销量加权占比</th><th class="num">机型数</th><th class="num">机型占比</th><th>一句话</th></tr>
__STRUCT__
</table>
</div>

<h2>二 · 供需错配：谁被高估，谁被低估</h2>
<p class="sub2">左边是"多少款产品在讲这个卖点"（供给），右边是"这个卖点带走了多少销量"（需求）。两条之差就是错配。<b>效率 = 需求份额 ÷ 供给份额</b>：大于 1 说明讲这个卖点的机型平均更能卖，小于 1 说明讲了也白讲。</p>
<div class="card"><div id="gapChart" class="chart"></div>
 <div class="legend">灰色=供给（机型占比），深蓝=需求（销量占比），右侧标注效率倍数。</div></div>

<div class="card">
<table>
<tr><th>卖点大类</th><th class="num">供给</th><th class="num">需求</th><th class="num">缺口</th><th class="num">效率</th><th>判定</th></tr>
__GAP__
</table>
<div class="legend">注：品牌类中含"热销/已售/种草/达人"等平台营销话术，本身转化力弱；便携类多集中在高价轻薄本，销量天然偏小。这两项的低效率部分是结构性的，但结论一致：<b>它们在走量逻辑里不是好卖点</b>。</div>
</div>

<h2>三 · 畅销机在讲什么，普通机在讲什么</h2>
<p class="sub2">挑出每个价位销量前 20% 的机型，看其卖点构成，再与全市场对比，得到 <b>lift</b>（畅销机出现率 ÷ 全市场出现率）。</p>
<div class="card"><div id="liftChart" class="chart sm"></div>
 <div class="legend">绿色=畅销机更常讲，红色=更少讲。<b>存储 __STORE__、屏幕 __SCR__、服务 __SERV__</b> 是三个与销量同向的卖点；<b>便携仅 __PORT__</b>——讲轻薄的机型几乎挤不进畅销榜。</div></div>
<div class="dl">
<b>这页最反直觉。</b>行业把最多的文案预算压在性能上，但性能的 lift 只有 __PERFL__——它确实是入场券，却不是拉开差距的地方。真正把机型与畅销榜绑在一起的是<b>存储（__STORE__）、屏幕（__SCR__）、服务（__SERV__）</b>：前两个是"买回去立刻有感"的配置，第三个是"敢下单"的担保。<br>
反过来，<b>便携（__PORT__）、品牌（__BRAND__）</b>在畅销机里出现率远低于全市场——不是消费者不想要，而是<b>讲这些的机型多半是高价轻薄本，本身就不走量</b>。要做量，别把主文案押在这两项上。
</div>

<div class="grid">
 <div class="card"><div id="heatChart" class="chart"></div>
  <div class="legend">价位 × 卖点的<b>价位内效率</b>（绿色=在该价位讲这个卖点更有效，红色=讲了没用）。这是匹配系统判定"有效卖点"的同一口径。</div></div>
 <div class="card">
  <h3 style="margin-top:0">价位：该讲什么、该少讲什么</h3>
  <table>
  <tr><th>价位</th><th class="num">机型</th><th>最有效（效率&gt;1）</th><th>应避免（效率&lt;0.5）</th></tr>
  __TIER__
  </table>
  <div class="legend" style="margin-top:8px">低价位靠"便宜 + 有保障"破冰，中价位靠"屏幕 + 存储"堆体验，高价位才轮到品牌。</div>
 </div>
</div>

<h2>四 · 匹配系统：给定价位和卖点，算出它能卖多少</h2>
<p class="sub2">两步：先确定<b>该价位真正有效的卖点集合</b>（价位内效率 &gt; 1 的项），再看产品覆盖了几个。覆盖度越高，匹配分越高。</p>

<div class="card">
<div class="ctl">
 <div>
  <div style="font-size:12px;color:var(--muted);font-weight:700;margin-bottom:6px">① 选价位</div>
  <div class="tierbtns" id="tiers"></div>
  <div style="font-size:12px;color:var(--muted);font-weight:700;margin:14px 0 6px">② 勾选产品具备的卖点</div>
  <div class="chips" id="chips"></div>
  <div style="margin-top:12px;font-size:12px;color:var(--muted);line-height:1.7" id="effTip"></div>
 </div>
 <div>
  <div class="out">
   <div class="stat"><div class="k">匹配分</div><div class="v" id="vMatch">—<small>/100</small></div><div class="bar"><i id="barMatch" style="width:0"></i></div></div>
   <div class="stat"><div class="k">预期销量（中位）</div><div class="v" id="vSales">—</div><div class="k" id="kSales" style="margin-top:4px"></div></div>
   <div class="stat"><div class="k">该价位中位销量</div><div class="v" id="vBase">—</div><div class="k" id="kBase"></div></div>
  </div>
  <div class="verdict" id="verdict">—</div>
  <div class="formula" id="formula"></div>
  <div style="font-size:12.5px;color:var(--ink2);line-height:1.9;margin-top:10px" id="advice"></div>
 </div>
</div>
</div>

<div class="card">
<h3 style="margin-top:0">模型怎么算，以及它有多准</h3>
<div class="formula">匹配分 = 命中数 ÷ 该价位有效卖点数 × 100
（命中数 = 产品卖点中，属于该价位有效卖点的个数）

预期销量 = 该价位销量中位数 × (匹配分 ÷ 50) ^ __ELAS__

__ELAS__ 为 log(销量) 对 log(匹配分) 的回归弹性（n=__SKU__）
匹配分与 log(销量) 相关系数 r = __CORR__</div>
<div class="grid3" style="margin-top:12px">
 <div class="card" style="border-left:4px solid var(--red);margin:0">
  <div style="font-weight:800;font-size:14px">R² 只有 __R2M__</div>
  <p style="font-size:12.5px;color:#4b5563;margin:4px 0 0">匹配分只能解释 __R2MPCT__% 的销量差异，剩下九成是品牌力、评价数、促销节奏与算法推荐。<b>它能排序"哪个配置更容易卖"，不能预测"这款能卖多少台"。</b></p>
 </div>
 <div class="card" style="border-left:4px solid var(--amber);margin:0">
  <div style="font-weight:800;font-size:14px">这是相关，不是因果</div>
  <p style="font-size:12.5px;color:#4b5563;margin:4px 0 0">"讲便携的机型销量低"不等于"便携没人要"。高价轻薄本天然低量，属结构差异。<b>模型成立的范围是走量型产品</b>，做高端小众时便携与外观依然是核心。</p>
 </div>
 <div class="card" style="border-left:4px solid var(--green);margin:0">
  <div style="font-weight:800;font-size:14px">有效卖点按价位单独算</div>
  <p style="font-size:12.5px;color:#4b5563;margin:4px 0 0">没有用全市场统一标准，而是每个价位内单独计算（需求份额÷供给份额&gt;1）。这样自动控制了价格这个最大的混淆变量。</p>
 </div>
</div>
</div>

<h2>五 · 趋势判断：硬件已经过剩，话术还没跟上</h2>
<div class="grid3">
 <div class="card" style="border-top:4px solid var(--blue)">
  <div style="font-weight:800">配置端：已经过剩</div>
  <p style="font-size:13px;color:#4b5563;margin:6px 0 0"><b>32G 内存 __G32__ 款、16G __G16__ 款</b>；<b>1T 存储 __S1T__ 款</b>；<b>16 寸级大屏 __I16__ 款</b>。中位价 __MEDIAN__ 元 —— 大内存与大存储已经下探到主流价位，<b>堆配置不再是差异点，是底线</b>。</p>
 </div>
 <div class="card" style="border-top:4px solid var(--amber)">
  <div style="font-weight:800">话术端：极度同质</div>
  <p style="font-size:13px;color:#4b5563;margin:6px 0 0">性能覆盖 <b>__PERFSKU__%</b> 的机型、屏幕覆盖 <b>__SCRFREE__%</b>，且在每个价位都是 Top2。<b>消费者翻十页看到的都是同一句话</b>，比较成本被推到极高，最后只能比价格。</p>
 </div>
 <div class="card" style="border-top:4px solid var(--green)">
  <div style="font-weight:800">需求端：为"确定性"付钱</div>
  <p style="font-size:13px;color:#4b5563;margin:6px 0 0">效率最高的两项是<b>服务/售后 __SERVEFF__</b> 与<b>价格/补贴 __PRICEEFF__</b>——都不是参数，而是"买了不会出事"和"现在买划算"。不过两者性质不同：服务在畅销机里的 lift 是 __SERV__，属<b>可差异化</b>；价格补贴的 lift 只有 0.74，是<b>普适促销</b>——不做不行，做了不拉开差距。<b>消费者在参数之外，买的是风险对冲。</b></p>
 </div>
</div>

<h3>供给应该怎么变：三条具体动作</h3>
<div class="card">
<table>
<tr><th style="width:22%">动作</th><th style="width:40%">具体做法</th><th>数据依据</th></tr>
<tr><td><b>① 把服务从"条款"做成"卖点"</b></td><td>把"3 年质保 / 上门维修 / 意外保 / 24 小时响应"提到主图第一屏，而不是详情页第 8 屏</td><td>仅 __SERVSUP__% 机型在讲，却拿到 __SERVDEM__% 销量；效率 __SERVEFF__ 为全类最高</td></tr>
<tr><td><b>② 用存储替代部分性能叙事</b></td><td>主推"32G + 1T 一步到位，四年不用换"，把容量焦虑前置到标题</td><td>存储在畅销机 lift __STORE__，为全类最高；32G 机型已达 __G32__ 款</td></tr>
<tr><td><b>③ 收缩便携、续航、外观的主推位</b></td><td>三项保留在参数页即可，不再作为标题主钩子；预算移向屏幕规格与服务承诺</td><td>便携 lift __PORT__、续航 __BATT__、外观 __LOOK__，均为畅销机显著低频</td></tr>
</table>
</div>

<div class="note">
<b>分价位差异化（不要一套话术打全价位）：</b><br>
<b>&lt;4k</b>：价格补贴 + 服务承诺（学生最怕买错）。<b>4–6.5k</b>：性能及格 + 服务 + 屏幕，主打"第一台不踩坑"。<b>6.5–9.5k</b>：屏幕（高刷/OLED）+ 存储 + 性能，主打"剪得动、存得下"。<b>9.5–15k</b>：服务 + 屏幕 + 便携，主打"出差不出事"。<b>&gt;15k</b>：品牌 + 屏幕 + 性能——只有这一档，品牌才是有效卖点。
</div>

<h2>六 · 结论</h2>
<div class="card" style="border-left:5px solid var(--blue)">
<p style="font-size:15px;line-height:1.95;margin-top:0">这个品类的真实状态是：<b>产品端已经把硬件堆到过剩，营销端却还在用几年前的话术分配预算</b>。__PERF_SKU__% 的机型都在讲性能，因为所有人都怕"配置不够"；但数据说，性能只是入场券（效率 __PERFEFF__），真正把机型推上畅销榜的是<b>存储、屏幕、服务</b>这三件"买回去立刻有感、且敢下单"的事。</p>
<p style="font-size:15px;line-height:1.95">所以供给要变的不是"讲得更多"，而是<b>把预算从"证明我强"移到"证明我可靠"</b>。</p>
<div style="background:linear-gradient(135deg,#f4f7fb,#eef4ff);border:1px solid #cdd9ec;border-radius:10px;
 padding:14px 18px;font-size:16.5px;font-weight:800;color:var(--blue);line-height:1.6">
 不卷"我能跑多少分"，卷"你用四年不出事"——前者 __PERF_SKU__% 的机型都在喊，后者只有 __SERVSUP__% 的机型在喊，却拿走了 __SERVDEM__% 的销量。</div>
</div>

<footer>
数据来源：京东笔记本品类商品页（__SKU__ 款，采集于 2026-04-10；字段含标题、价格、销量、评论数、卖点标签、店铺）· 卖点归并覆盖率 __COV__% · 需求侧以销量行为反推，未使用问卷 · 模型：log(销量) ~ log(匹配分) 单变量回归 · 全部数值由 product_side.py / demand_match.py 计算，可复现。
</footer>
</div>

<script>
const DATA = __DATA__;
const CATS = DATA.cats, COL = __COL__;
const CT='#1f2937', CM='#6b7280', CL='#e3e8ef', CS='#eef1f5';
const RED='#c0392b', GREEN='#2f7d32', AMBER='#b7791f', BLUE='#2f4b8f';
const fmt = n => Math.round(n).toLocaleString();
const TOTAL = DATA.meta.laptop_sales;

// ---------- 旭日图（中心实心 → 大类 → 细分）----------
echarts.init(document.getElementById('sunChart')).setOption({
 backgroundColor:'transparent',
 tooltip:{trigger:'item', formatter:p=>`${p.name}<br>销量 ${fmt(p.value)} 件（${(p.value/TOTAL*100).toFixed(2)}%）`},

 series:[{
  type:'sunburst', center:['50%','50%'], sort:null,
  emphasis:{focus:'ancestor'},
  itemStyle:{borderColor:'#fff', borderWidth:1.5},
  levels:[
   {r0:'0%', r:'0%'},
   {r0:'0%', r:'15%', itemStyle:{color:BLUE, borderWidth:0, borderRadius:4},
    label:{position:'center', color:'#fff', fontSize:11, fontWeight:800, lineHeight:16}},
   {r0:'15%', r:'47%', label:{rotate:0, color:'#fff', fontSize:11, fontWeight:800}},
   {r0:'47%', r:'92%', label:{rotate:'radial', color:'#374151', fontSize:8, fontWeight:600}}
  ],
  data:[{name:DATA.meta.laptop_sku+' 款', itemStyle:{color:BLUE}, label:{show:false},
   children: DATA.sun.map(c=>{
     const big = c.value/TOTAL > 0.065;
     return {name:c.name, value:c.value, itemStyle:{color:COL[c.name]},
       label:{show:big, formatter:c.name.split('/')[0]},
       children:(c.children||[]).map((s,i)=>({name:s.name, value:s.value,
         itemStyle:{color:COL[c.name], opacity:0.85-Math.min(i,5)*0.10},
         label:{show: s.value/TOTAL > 0.05}}))};
   })}]
 }]
});

// 色块图例
(function(){
 const box=document.getElementById('catLegend');
 DATA.cats.forEach(c=>{
  const sh=(DATA.overall.find(o=>o.cat===c)||{}).share||0;
  const el=document.createElement('span');
  el.style.cssText='display:inline-flex;align-items:center;gap:5px;color:#374151;font-weight:600';
  el.innerHTML=`<i style="width:10px;height:10px;border-radius:3px;background:${COL[c]};display:inline-block"></i>${c}<span style="color:#9aa3af;font-weight:400">${sh}%</span>`;
  box.appendChild(el);
 });
})();

// ---------- 供需对比 ----------
(function(){
 const rows = DATA.gap.slice().sort((a,b)=>a.supply-b.supply);
 echarts.init(document.getElementById('gapChart')).setOption({
  backgroundColor:'transparent',
  title:{text:'供给份额 vs 需求份额（按供给升序）', left:'center', textStyle:{color:CT,fontSize:15,fontWeight:700}},
  tooltip:{trigger:'axis', axisPointer:{type:'shadow'}, valueFormatter:v=>v+'%'},
  legend:{bottom:0, textStyle:{color:CM,fontSize:11.5}, itemWidth:12, itemHeight:8},
  grid:{left:100, right:64, top:52, bottom:52},
  xAxis:{type:'value', name:'%', axisLabel:{color:CM}, splitLine:{lineStyle:{color:CS}}},
  yAxis:{type:'category', data:rows.map(r=>r.cat),
   axisLabel:{color:CT,fontWeight:600,fontSize:11.5}, axisLine:{lineStyle:{color:CL}}},
  series:[
   {name:'供给（机型占比）', type:'bar', barWidth:'32%',
    itemStyle:{color:'#c3cbd8',borderRadius:[0,3,3,0]}, data:rows.map(r=>r.supply)},
   {name:'需求（销量占比）', type:'bar', barWidth:'32%',
    itemStyle:{color:BLUE,borderRadius:[0,3,3,0]}, data:rows.map(r=>r.demand),
    label:{show:true, position:'right', color:CT, fontSize:11, fontWeight:700,
     formatter:p=>{const r=rows[p.dataIndex]; return r.eff? '×'+r.eff : '';}}}
  ]
 });
})();

// ---------- 畅销 lift ----------
(function(){
 const rows = Object.keys(DATA.lift).filter(k=>DATA.lift[k]>0)
   .map(k=>({cat:k, lift:DATA.lift[k]})).sort((a,b)=>a.lift-b.lift);
 echarts.init(document.getElementById('liftChart')).setOption({
  backgroundColor:'transparent',
  title:{text:'畅销机卖点 lift（>1 = 畅销机更常讲）', left:'center', textStyle:{color:CT,fontSize:14.5,fontWeight:700}},
  tooltip:{trigger:'axis', axisPointer:{type:'shadow'},
   formatter:p=>{const r=rows[p[0].dataIndex];
    return `${r.cat}<br>lift ${r.lift}<br>全市场 ${DATA.prof_all[r.cat]}%<br>畅销机 ${DATA.overall_top[r.cat]}%`;}},
  grid:{left:104, right:66, top:50, bottom:40},
  xAxis:{type:'value', name:'lift', axisLabel:{color:CM}, splitLine:{lineStyle:{color:CS}}},
  yAxis:{type:'category', data:rows.map(r=>r.cat),
   axisLabel:{color:CT,fontWeight:600,fontSize:11.5}, axisLine:{lineStyle:{color:CL}}},
  series:[{type:'bar', barWidth:'58%',
   data:rows.map(r=>({value:r.lift,
     itemStyle:{color: r.lift>=1?GREEN:(r.lift<0.5?RED:AMBER), borderRadius:[0,3,3,0]}})),
   label:{show:true, position:'right', color:CT, fontWeight:700, fontSize:11.5, formatter:'{c}'},
   markLine:{silent:true, symbol:'none', lineStyle:{color:'#9aa3af', type:'dashed'},
    data:[{xAxis:1, label:{formatter:'基准 1.0', color:CM, fontSize:10}}]}}]
 });
})();

// ---------- 价位 × 卖点：价位内效率 ----------
(function(){
 const tiers = Object.keys(DATA.tier), data=[];
 tiers.forEach((t,i)=>DATA.tier[t].rows.forEach((r,j)=>{
   if(r.eff!==null) data.push({value:[CATS.indexOf(r.cat), i, r.eff]});
 }));
 echarts.init(document.getElementById('heatChart')).setOption({
  backgroundColor:'transparent',
  title:{text:'价位 × 卖点的价位内效率', left:'center', textStyle:{color:CT,fontSize:13.5,fontWeight:700}},
  tooltip:{formatter:p=>`${DATA.tier[tiers[p.value[1]]].name} × ${CATS[p.value[0]]}<br>效率 ${p.value[2]}`},
  grid:{left:76, right:20, top:58, bottom:78},
  xAxis:{type:'category', data:CATS,
   axisLabel:{color:CT,fontSize:9.5,rotate:40,fontWeight:600,interval:0}, splitArea:{show:true}},
  yAxis:{type:'category', inverse:true, data:tiers.map(t=>DATA.tier[t].name),
   axisLabel:{color:CT,fontSize:11,fontWeight:600}, splitArea:{show:true}},
  visualMap:{min:0.2, max:2.0, orient:'horizontal', left:'center', bottom:2, calculable:false,
   textStyle:{color:CM,fontSize:10}, text:['更有效','无效'],
   inRange:{color:['#c0392b','#e8a89e','#f5f2ee','#b9d5ba','#2f7d32']}},
  series:[{type:'heatmap', data:data,
   label:{show:true, fontSize:9.5, color:'#1f2937', fontWeight:700,
    formatter:p=>p.value[2]>=0.2? p.value[2].toFixed(1) : ''},
   itemStyle:{borderColor:'#fff', borderWidth:1.5}}]
 });
})();

// ================= 匹配系统 =================
const TIER_INFO = {
 '<4k':{label:'< 4,000 元', name:'学生 / 预算敏感'},
 '4-6.5k':{label:'4,000 – 6,500', name:'职场新人 / 第一台'},
 '6.5-9.5k':{label:'6,500 – 9,500', name:'创作者 / 重度使用'},
 '9.5-15k':{label:'9,500 – 15,000', name:'商务 / 出差'},
 '>15k':{label:'15,000 以上', name:'旗舰 / 发烧'}
};
let cur = {tier:'6.5-9.5k', sel:new Set()};

function effSet(t){ return DATA.eff_sets[t] || []; }
function initSel(t){
 // 默认只选 2 个最常见的卖点，让用户看到"没打满"的状态
 const pool = ['性能/算力','屏幕/显示','存储/内存','服务/售后','价格/补贴'];
 cur.sel = new Set(pool.slice(0,2));
}
function buildTiers(){
 const box=document.getElementById('tiers'); box.innerHTML='';
 Object.keys(TIER_INFO).forEach(t=>{
  const b=document.createElement('button');
  const n=(DATA.tier[t]||{}).n||0, med=DATA.tier_med[t]||0;
  b.innerHTML=`${TIER_INFO[t].label} 元<small>${TIER_INFO[t].name} · ${n} 款 · 中位销量 ${fmt(med)}</small>`;
  if(t===cur.tier) b.classList.add('on');
  b.onclick=()=>{cur.tier=t; buildTiers(); render();};
  box.appendChild(b);
 });
}
function buildChips(){
 const box=document.getElementById('chips'); box.innerHTML='';
 CATS.forEach(c=>{
  const el=document.createElement('span');
  el.className='chip2'+(cur.sel.has(c)?' on':'');
  el.textContent=c;
  if(cur.sel.has(c)) el.style.background=COL[c];
  el.onclick=()=>{ cur.sel.has(c)?cur.sel.delete(c):cur.sel.add(c); buildChips(); render(); };
  box.appendChild(el);
 });
}
function render(){
 const t=cur.tier, eff=effSet(t);
 const hit=[...cur.sel].filter(c=>eff.includes(c));
 const miss=eff.filter(c=>!cur.sel.has(c));
 const match = eff.length? Math.round(hit.length/eff.length*100) : 0;
 const base = DATA.tier_med[t]||0;
 const pred = base*Math.pow(Math.max(match,5)/50, DATA.elastic);

 document.getElementById('vMatch').innerHTML = match+'<small>/100</small>';
 const bar=document.getElementById('barMatch');
 bar.style.width=match+'%';
 bar.style.background = match>=70?GREEN:(match>=40?AMBER:RED);
 document.getElementById('vSales').innerHTML = fmt(pred)+'<small>件</small>';
 document.getElementById('kSales').textContent=`匹配分 ${match} 对应的典型水平`;
 document.getElementById('vBase').textContent = fmt(base);
 document.getElementById('kBase').textContent = `${DATA.tier[t].n} 款机型中位数`;

 document.getElementById('effTip').innerHTML =
  `<b>该价位有效卖点：</b>${eff.map(c=>`<span style="color:${COL[c]};font-weight:700">${c}</span>`).join(' / ')}`;

 const v=document.getElementById('verdict');
 if(match>=75){ v.className='verdict v-ok';
  v.innerHTML=`<b>配置结构健康。</b>该价位有效的 ${eff.length} 个卖点里覆盖了 ${hit.length} 个，预期销量高于价位中位。`; }
 else if(match>=40){ v.className='verdict v-warn';
  v.innerHTML=`<b>及格但没打透。</b>还缺 <b>${miss.join('、')||'—'}</b>。在「${TIER_INFO[t].name}」这个人群里，这几项是别人正在用、你却没讲的位置。`; }
 else { v.className='verdict v-bad';
  v.innerHTML=`<b>卖点结构偏离该价位。</b>有效卖点只覆盖 ${hit.length}/${eff.length}，讲的多数是该价位不奏效的项，预算会打空。`; }

 document.getElementById('formula').textContent =
`匹配分 = ${hit.length} ÷ ${eff.length} = ${match}
预期销量 = ${fmt(base)} × (${match} ÷ 50) ^ ${DATA.elastic} ≈ ${fmt(pred)} 件`;

 const adv=[];
 if(miss.length) adv.push(`<b>建议补：</b>${miss.map(c=>`<span style="color:${COL[c]};font-weight:700">${c}</span>`).join('、')}——该价位效率&gt;1 但未覆盖。`);
 const surplus=[...cur.sel].filter(c=>{const g=DATA.gap.find(x=>x.cat===c); return g&&g.eff&&g.eff<0.5;});
 if(surplus.length) adv.push(`<b>建议撤：</b>${surplus.join('、')}——全市场效率低于 0.5，投入产出比最差。`);
 if(t==='>15k') adv.push('<b>注意：</b>这是品牌卖点唯一真正有效的价位，品牌投入不要省。');
 if(t==='<4k') adv.push('<b>注意：</b>低价位用户最怕买错，服务承诺比参数更能促成下单。');
 document.getElementById('advice').innerHTML = adv.join('<br>');
}

initSel(cur.tier); buildTiers(); buildChips(); render();
window.addEventListener('resize',()=>{document.querySelectorAll('.chart').forEach(el=>{
 const c=echarts.getInstanceByDom(el); if(c) c.resize();});});
</script>
</body>
</html>'''

perf_sku = next(o['sku'] for o in P['overall'] if o['cat']=='性能/算力')
scr = next(o for o in P['overall'] if o['cat']=='屏幕/显示')
price_eff = next(g for g in M['gap_rows'] if g['cat']=='价格/补贴')
perf_eff = next(g for g in M['gap_rows'] if g['cat']=='性能/算力')

rep = {
 '__ECHARTS__': echarts_js,
 '__DATA__': DATA_JSON,
 '__COL__': json.dumps(COL, ensure_ascii=False),
 '__SKU__': str(meta['laptop_sku']),
 '__SALES__': fnum(meta['laptop_sales']),
 '__MEDIAN__': fnum(meta['median_price']),
 '__COV__': str(meta['coverage']),
 '__AVG__': str(meta['avg_cats']),
 '__PERF__': f'{perf_share:.2f}',
 '__TOPSUB__': top_sub['name'],
 '__TOPSUBV__': fnum(top_sub['value']),
 '__STRUCT__': struct_rows,
 '__GAP__': gap_rows,
 '__TIER__': tier_rows,
 '__STORE__': f'{store_lift:.2f}',
 '__SCR__': f'{scr_lift:.2f}',
 '__SERV__': f'{serv_lift:.2f}',
 '__PORT__': f'{port_lift:.2f}',
 '__BRAND__': f'{brand_lift:.2f}',
 '__PERFL__': f'{perf_lift:.2f}',
 '__BATT__': f'{M["lift"]["续航/电池"]:.2f}',
 '__LOOK__': f'{M["lift"]["外观/颜值"]:.2f}',
 '__ELAS__': f'{M["elastic"]:.3f}',
 '__CORR__': f'{M["corr_match"]:.2f}',
 '__R2M__': f'{M["r2_match"]:.3f}',
 '__R2MPCT__': f'{M["r2_match"]*100:.1f}',
 '__G32__': str(cfg['g32']), '__G16__': str(cfg['g16']),
 '__S1T__': str(cfg['s1t']), '__I16__': str(cfg['i16']),
 '__PERFSKU__': f'{perf_sku/meta["laptop_sku"]*100:.0f}',
 '__PERF_SKU__': f'{perf_sku/meta["laptop_sku"]*100:.1f}',
 '__SCRFREE__': f'{scr["sku"]/meta["laptop_sku"]*100:.0f}',
 '__SERVEFF__': f'{serv["eff"]:.2f}',
 '__SERVSUP__': f'{serv["supply"]:.1f}',
 '__SERVDEM__': f'{serv["demand"]:.1f}',
 '__PRICEEFF__': f'{price_eff["eff"]:.2f}',
 '__PERFEFF__': f'{perf_eff["eff"]:.2f}',
}
for k, v in rep.items():
    HTML = HTML.replace(k, v)
open('电子产品卖点匹配模型.html', 'w', encoding='utf-8').write(HTML)
print('written', len(HTML), '| SKU', meta['laptop_sku'])
left = [x for x in ['__SKU__','__GAP__','__TIER__','__DATA__'] if x in HTML]
print('unreplaced:', left or 'none')
