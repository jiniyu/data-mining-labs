# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, json

FP = ".抖音年轻人情绪数据.xlsx"
df = pd.read_excel(FP, sheet_name='01_视频明细')
df['dt'] = pd.to_datetime(df['发布时间'], errors='coerce')
df['hour'] = df['dt'].dt.hour
N = len(df)
neg_pct = round((df['情绪极性'] == '负向').mean() * 100, 1)

main = df['情绪主类'].value_counts()
lean = {'抑郁低落':'neg','学业职场':'neu','治愈向上':'pos','自我成长':'pos','焦虑':'neg','压力疲惫':'neg',
        '躺平摆烂':'neu','内耗':'neg','婚恋家庭':'neu','孤独疏离':'neg','经济焦虑':'neg',
        '迷茫无意义':'neg','愤怒破防':'neg','未分类':'neu','无关内容':'neu'}
colmap = {'neg':'#d4380d','pos':'#389e0d','neu':'#9ca3af'}
main_dist = [{'cat':k,'n':int(v),'color':colmap[lean.get(k,'neu')]} for k,v in main.items() if k not in ('未分类','无关内容')]

hour_neg=[]
for h in range(24):
    sub=df[df['hour']==h]
    if len(sub): hour_neg.append({'h':h,'neg':round((sub['情绪极性']=='负向').mean()*100,1),'n':int(len(sub))})

T = json.load(open('trend.json', encoding='utf-8'))

DATA = {
    'N': N, 'neg_pct': neg_pct, 'main_dist': main_dist, 'hour_neg': hour_neg,
    'hours': T['hours'], 'slot_rows': T['slot_rows'], 'cluster_rows': T['cluster_rows'],
    'heat_gap': T['heat_gap'], 'heat_supply': T['heat_supply'],
    'personas': T['personas'], 'years': T['years'], 'yshare': T['yshare'], 'yr_n': T['yr_n'],
    'model': T['model'], 'global_ratio': T['global_ratio'], 'raw': T['raw'],
    'slot_data': T.get('slot_data', []),
}
DATA_JSON = json.dumps(DATA, ensure_ascii=False)
echarts_js = open('echarts.min.js', encoding='utf-8').read()

# 时间双层环所需：时段 × 主需情绪（沿用统计口径，从明细现算）
NCL = ['核心情绪','现实压力','负面状态','态度选择','治愈调节']
d2 = df.copy()
def _slot(h):
    if pd.isna(h): return None
    if 0<=h<=6: return '深夜 0–6'
    if 7<=h<=17: return '白天 7–17'
    return '傍晚 18–23'
d2['_slot'] = d2['hour'].apply(_slot)
slot_data=[]
for sl in ['深夜 0–6','白天 7–17','傍晚 18–23']:
    s=d2[d2['_slot']==sl]
    cats=s['情绪主类'].value_counts().head(5)
    ch=[{'name':k,'value':int(v)} for k,v in cats.items() if k not in ('未分类','无关内容')]
    rem=int(len(s))-sum(c['value'] for c in ch)
    if rem>0: ch.append({'name':'其他','value':rem})
    slot_data.append({'name':sl,'value':int(len(s)),'children':ch})
DATA['slot_data']=slot_data
DATA_JSON = json.dumps(DATA, ensure_ascii=False)

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>抖音年轻人情绪数据 · 卖点、人心与需求预测</title>
<script>__ECHARTS__</script>
<style>
:root{
 --bg:#eef1f6; --panel:#ffffff; --panel2:#f6f8fc; --line:#e3e8ef;
 --ink:#1f2937; --ink2:#374151; --muted:#6b7280; --muted2:#9aa3af;
 --red:#d4380d; --red-soft:#fff1f0; --red-line:#ffccc7;
 --green:#389e0d; --green-soft:#f6ffed; --green-line:#b7eb8f;
 --amber:#d48806; --amber-soft:#fffbe6; --amber-line:#ffe58f;
 --cyan:#0e7490; --blue:#1d4ed8; --accent:#c0392b;
 --shadow:0 2px 10px rgba(31,41,55,.06), 0 1px 3px rgba(31,41,55,.08);
}
*{box-sizing:border-box;}
body{margin:0;background:var(--bg);color:var(--ink);
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei","Segoe UI",sans-serif;
 line-height:1.75;font-size:15px;-webkit-font-smoothing:antialiased;}
.wrap{max-width:1140px;margin:0 auto;padding:0 28px 80px;}
.hero{background:linear-gradient(135deg,#ffffff 0%,#f4f7fb 100%);border:1px solid var(--line);
 border-radius:0 0 18px 18px;box-shadow:var(--shadow);padding:40px 40px 32px;margin-bottom:8px;}
.hero h1{font-size:28px;margin:0 0 6px;letter-spacing:.2px;color:var(--ink);font-weight:800;line-height:1.35;}
.hero .tagline{display:inline-block;margin-top:10px;background:var(--red-soft);color:var(--red);
 border:1px solid var(--red-line);border-radius:999px;padding:4px 14px;font-size:13px;font-weight:600;}
.hero .sub{color:var(--muted);font-size:14px;margin:12px 0 0;max-width:800px;}
.hero .meta-row{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;}
.hero .chip{background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 12px;font-size:12.5px;color:var(--ink2);box-shadow:var(--shadow);}
.hero .chip b{color:var(--accent);}
h2{font-size:21px;margin:46px 0 4px;padding:13px 18px;background:var(--panel);border:1px solid var(--line);
 border-left:5px solid var(--accent);border-radius:10px;box-shadow:var(--shadow);font-weight:750;color:var(--ink);}
h3{font-size:16px;margin:22px 0 8px;color:var(--ink2);font-weight:700;}
h4{font-size:14.5px;margin:14px 0 6px;color:var(--ink);font-weight:700;}
.sub2{color:var(--muted);font-size:13.5px;margin:10px 2px 12px;}
.note{background:var(--amber-soft);border:1px solid var(--amber-line);border-left:4px solid var(--amber);
 border-radius:8px;padding:12px 16px;color:#7a5b06;font-size:13px;margin:14px 0;line-height:1.7;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:14px 0;box-shadow:var(--shadow);}
.chart{width:100%;height:400px;}
.chart.sm{height:320px;}
table{width:100%;border-collapse:separate;border-spacing:0;margin:8px 0;font-size:13px;}
th,td{border-bottom:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top;}
th{background:var(--panel2);color:var(--ink2);font-weight:700;border-top:1px solid var(--line);}
tr:first-child th:first-child{border-top-left-radius:8px;}
tr:first-child th:last-child{border-top-right-radius:8px;}
td.ctr,th.ctr{text-align:center;}
td.num{text-align:right;font-variant-numeric:tabular-nums;}
.tag-red{color:var(--red);font-weight:800;}
.tag-green{color:var(--green);font-weight:800;}
.tag-amber{color:var(--amber);font-weight:800;}
.code{background:#f4f6f9;border:1px solid var(--line);border-radius:8px;padding:13px 15px;
 font-family:"SF Mono",Consolas,"Liberation Mono",monospace;font-size:12px;color:#1e3a5f;white-space:pre-wrap;margin:10px 0;line-height:1.65;}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:14px;}
.grid3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;}
@media(max-width:820px){.grid,.grid3{grid-template-columns:1fr;}}
.pill{display:inline-block;padding:1px 8px;border-radius:20px;font-size:11.5px;margin:1px 2px;font-weight:600;}
.p-red{background:var(--red-soft);color:var(--red);border:1px solid var(--red-line);}
.p-green{background:var(--green-soft);color:var(--green);border:1px solid var(--green-line);}
.p-amber{background:var(--amber-soft);color:var(--amber);border:1px solid var(--amber-line);}
.p-blue{background:#eff6ff;color:var(--blue);border:1px solid #bfdbfe;}
.heart{color:var(--cyan);font-style:italic;border-left:3px solid var(--cyan);padding-left:10px;margin:5px 0;font-size:13px;}
.warn{background:var(--red-soft);border:1px solid var(--red-line);border-radius:10px;padding:12px 16px;color:#a8071a;font-size:13.5px;margin:8px 0;line-height:1.7;}
.dl{background:var(--panel2);border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:8px;padding:11px 16px;margin:10px 0;line-height:1.8;font-size:13.5px;}
.dl b{color:var(--accent);}
footer{color:var(--muted);font-size:12px;margin-top:46px;border-top:1px solid var(--line);padding-top:16px;line-height:1.7;}
.legend{font-size:12px;color:var(--muted);margin-top:6px;}
.hl{color:var(--accent);font-weight:700;}
.slogan{background:linear-gradient(135deg,#f0f9ff,#e6fffb);border:1px solid #bae3ef;border-radius:10px;padding:14px 18px;font-size:17px;font-weight:800;color:#0e7490;line-height:1.55;}
.def{border-top:4px solid var(--accent);}
.def .k{font-size:15px;font-weight:800;color:var(--ink);margin-bottom:6px;}
.def p{margin:0;font-size:13px;color:#4b5563;}
/* 预测器 */
.panel-ctl{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:14px 16px;}
.ctl-row{margin:10px 0;}
.ctl-row label{display:block;font-size:12.5px;color:var(--muted);font-weight:600;margin-bottom:5px;}
select,input[type=range]{width:100%;}
select{appearance:none;background:#fff;border:1px solid var(--line);border-radius:7px;padding:8px 10px;font-size:13.5px;color:var(--ink);font-weight:600;}
input[type=range]{-webkit-appearance:none;height:5px;border-radius:4px;background:#dfe5ee;outline:none;}
input[type=range]::-webkit-slider-thumb{-webkit-appearance:none;width:17px;height:17px;border-radius:50%;
 background:var(--accent);cursor:pointer;border:3px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.25);}
.seg{display:flex;gap:6px;flex-wrap:wrap;}
.seg button{flex:1;min-width:62px;border:1px solid var(--line);background:#fff;border-radius:7px;padding:6px 4px;
 font-size:12.5px;color:var(--ink2);cursor:pointer;font-weight:600;transition:.15s;}
.seg button.on{background:var(--accent);border-color:var(--accent);color:#fff;}
.out{display:grid;grid-template-columns:1.15fr 1fr;gap:14px;}
@media(max-width:820px){.out{grid-template-columns:1fr;}}
.big-num{font-size:32px;font-weight:800;color:var(--ink);line-height:1.15;font-variant-numeric:tabular-nums;}
.big-num span{font-size:14px;color:var(--muted);font-weight:600;margin-left:4px;}
.kv{display:flex;justify-content:space-between;font-size:12.5px;padding:4px 0;border-bottom:1px dashed var(--line);}
.kv:last-child{border-bottom:none;}
.kv b{font-variant-numeric:tabular-nums;}
.play{background:#fff;border:1px solid var(--green-line);border-left:4px solid var(--green);border-radius:8px;padding:11px 14px;margin-top:10px;}
.play .t{font-size:15px;font-weight:800;color:#237804;}
.play .s{font-size:12.5px;color:#4b5563;margin-top:3px;}
.avoid{background:#fff;border:1px solid var(--red-line);border-left:4px solid var(--red);border-radius:8px;padding:9px 13px;margin-top:8px;font-size:12.5px;color:#a8071a;}
</style>
</head>
<body>
<div class="wrap">

<div class="hero">
 <h1>抖音年轻人情绪数据 · 卖点、人心与需求预测</h1>
 <span class="tagline">课堂报告 · 全部数字来自 2250 条视频真实计算</span>
 <p class="sub">把「卖点」拆成可计算的量：需求从互动结构里挖，红蓝海用供需缺口判定，卖点随时间和情绪动态切换——最后给出可拖动预测的模型。</p>
 <div class="meta-row">
  <span class="chip">有效样本 <b>2250</b> 条</span>
  <span class="chip">典型互动 <b>5.9 万</b>（几何均值）</span>
  <span class="chip">负向情绪 <b>52.1%</b></span>
  <span class="chip">模型解释力 <b>R²=0.069</b></span>
 </div>
</div>

<div class="note">
<b>数据边界。</b>源表 2256 条，剔除 0 互动与无发布时间后 <b>2250 条</b>进入分析。播放数全为 0（未采集），改用<b>互动总量 = 点赞+评论+收藏+分享</b>作为需求代理。时间跨度 2018–2026，其中 <b>2026 年占 61%</b>——近期视频互动尚未累积（右删失），故趋势只讲<b>结构份额</b>，不拿绝对互动量比年份高低。
</div>

<!-- 1 定义 -->
<h2>一 · 三个定义（可计算版）</h2>
<div class="grid3" style="margin-top:14px">
 <div class="card def"><div class="k">卖点</div><p>内容向用户交付的价值承诺，分两层：<b>表层功能</b>（能拿到什么：模板/清单/方法）与<b>深层情绪</b>（拿到后变成谁：被看见/被允许/被陪伴）。</p></div>
 <div class="card def" style="border-top-color:var(--cyan)"><div class="k">人心</div><p>点赞转发时没说出口的那句话。卖点是说明书，人心是动机——它不在标题里，在评论区里。</p></div>
 <div class="card def" style="border-top-color:var(--green)"><div class="k">红海 / 蓝海</div><p>不靠感觉，靠口径：<b>供给份额</b>=该类内容条数占比，<b>需求份额</b>=该类互动总量占比。<br><span class="tag-red">缺口为负 = 红海</span>（做的人多、分到的注意力少）；<span class="tag-green">缺口为正 = 蓝海</span>。</p></div>
</div>

<!-- 2 需求挖掘 -->
<h2>二 · 把"需求"挖出来：四类互动 = 四种需求</h2>
<p class="sub2">互动总量是个混合指标。拆开看，<b>点赞 = 认同、评论 = 表达欲、收藏 = 工具需求、分享 = 身份表达</b>——同一个 10 万互动，需求完全不同。下表按"相对全站基准的偏离倍数"判定每类人群的主导需求。</p>
<div class="card"><div id="demandChart" class="chart sm"></div>
 <div class="legend">四条线的交叉点即"全站基准"（赞 64.4% / 评 4.1% / 藏 11.8% / 享 19.7%）。线凸起的那个方向，就是该人群真正在"用"内容做什么。</div></div>
<div class="card">
<table>
<tr><th>人群</th><th class="ctr">赞</th><th class="ctr">评</th><th class="ctr">藏</th><th class="ctr">享</th><th>主导需求（偏离倍数）</th><th>这意味着卖点要交付</th></tr>
<tr><td><b>夜行孤岛者</b></td><td class="num">69.2</td><td class="num">4.8</td><td class="num">9.8</td><td class="num">16.2</td><td><span class="pill p-amber">表达共鸣 ×1.16</span></td><td>让他们<b>说得出话</b>的评论区，不是结论</td></tr>
<tr><td><b>赶路打工人</b></td><td class="num">62.3</td><td class="num">4.2</td><td class="num">11.8</td><td class="num">21.6</td><td><span class="pill p-blue">身份表达 ×1.10</span></td><td>能转发给同事/同学"这就是我"的标签</td></tr>
<tr><td><b>精神内耗者</b></td><td class="num">65.2</td><td class="num">2.7</td><td class="num">16.2</td><td class="num">15.9</td><td><span class="pill p-green">实用工具 ×1.38</span></td><td><b>可存下来照做</b>的动作，不是安慰</td></tr>
<tr><td><b>向上生长者</b></td><td class="num">64.6</td><td class="num">3.1</td><td class="num">13.1</td><td class="num">19.2</td><td><span class="pill p-green">实用工具 ×1.11</span></td><td>能打卡记录的<b>最小单位</b></td></tr>
<tr><td><b>佛系发疯人</b></td><td class="num">62.2</td><td class="num">6.5</td><td class="num">8.2</td><td class="num">23.1</td><td><span class="pill p-amber">表达共鸣 ×1.57</span></td><td>一个能<b>一起喊出来</b>的梗，最不需要道理</td></tr>
<tr><td><b>被推着走的人</b></td><td class="num">58.0</td><td class="num">5.4</td><td class="num">10.5</td><td class="num">26.2</td><td><span class="pill p-blue">身份表达 ×1.33</span></td><td><b>能甩给家人看</b>的那条，替他们说话</td></tr>
</table>
</div>
<div class="dl"><b>挖出来的结论：</b>这 6 类人里没有一类是"想学知识"——评论率全部低于基准，收藏率只有两类高于基准。<b>年轻人刷情绪内容，不是在求解释，是在求"被允许"和"能转出去"。</b>所以卖点若只做"讲道理"，就撞在了需求最弱的那根柱子上。</div>

<!-- 3 人群 -->
<h2>三 · 六类人群（情绪标签 × 互动结构 × 发布时间）</h2>
<div class="grid">
 <div class="card" style="border-left:4px solid var(--red)">
  <div style="font-weight:800">① 夜行孤岛者</div>
  <div style="font-size:12px;color:var(--muted);margin:4px 0 8px">517 条 · 负向 77.8% · 深夜占比 13.7%（全站 7.7%）</div>
  <div style="font-size:13px"><b>触发：</b>孤独疏离、抑郁低落、破防<br><b>行为：</b>深夜高发，赞多评论多，分享低——自己消化<br><b>关键词：</b>emo、深夜emo、孤独感、情绪崩溃、社恐</div>
  <div class="heart">"有人懂我，我不是一个人。"</div>
 </div>
 <div class="card" style="border-left:4px solid var(--amber)">
  <div style="font-weight:800">② 赶路打工人</div>
  <div style="font-size:12px;color:var(--muted);margin:4px 0 8px">416 条 · 负向 58.9% · 峰值 17 点</div>
  <div style="font-size:13px"><b>触发：</b>学业职场、压力疲惫、经济焦虑<br><b>行为：</b>白天+傍晚活跃，分享率高——转给同类<br><b>关键词：</b>考研、就业、打工人、消费降级、内卷</div>
  <div class="heart">"给我一条能走通的路，别再灌鸡汤。"</div>
 </div>
 <div class="card" style="border-left:4px solid var(--cyan)">
  <div style="font-weight:800">③ 精神内耗者</div>
  <div style="font-size:12px;color:var(--muted);margin:4px 0 8px">193 条 · 负向 52.2% · 峰值 20 点</div>
  <div style="font-size:13px"><b>触发：</b>内耗、精神内耗，带"想自救"动机<br><b>行为：</b>收藏率 16.2%（全站最高），评论率最低——只存不说<br><b>关键词：</b>内耗、精神内耗、情绪管理、自救、心理学</div>
  <div class="heart">"我想停下来，不再和自己打架。"</div>
 </div>
 <div class="card" style="border-left:4px solid var(--green)">
  <div style="font-weight:800">④ 向上生长者</div>
  <div style="font-size:12px;color:var(--muted);margin:4px 0 8px">731 条 · 负向仅 13.2% · 峰值 18 点</div>
  <div style="font-size:13px"><b>触发：</b>治愈向上、自我成长<br><b>行为：</b>体量最大、互动最稳，收藏与分享双高<br><b>关键词：</b>治愈、情绪价值、自我成长、认知</div>
  <div class="heart">"我想变好，但别催我。"</div>
 </div>
 <div class="card" style="border-left:4px solid var(--muted2)">
  <div style="font-weight:800">⑤ 佛系发疯人</div>
  <div style="font-size:12px;color:var(--muted);margin:4px 0 8px">147 条 · 负向 39.9% · 平均互动 21.2 万（最低）</div>
  <div style="font-size:13px"><b>触发：</b>躺平摆烂、反内卷、发疯文学<br><b>行为：</b>评论率最高、收藏率最低——喊完就走<br><b>关键词：</b>躺平、发疯、佛系、辞职、卷</div>
  <div class="heart">"我不想被标准定义，想喘口气。"</div>
 </div>
 <div class="card" style="border-left:4px solid #b91c1c">
  <div style="font-weight:800">⑥ 被推着走的人</div>
  <div style="font-size:12px;color:var(--muted);margin:4px 0 8px">246 条 · 负向 82.2%（最高）· 分享率 26.2%（最高）</div>
  <div style="font-size:13px"><b>触发：</b>婚恋家庭、经济焦虑<br><b>行为：</b>不评论、只转发——把内容当武器发给家人<br><b>关键词：</b>催婚、买房、消费降级、恋爱、钱</div>
  <div class="heart">"我不想被比较，想按自己的节奏活。"</div>
 </div>
</div>
<p class="sub2" style="margin-top:6px">注：分群按"情绪主类 + 关键词 + 簇"规则筛选，<b>允许重叠</b>——一条视频可同时命中"内耗"与"治愈"。年轻人情绪本就层叠，重叠是数据事实。</p>

<!-- 4 红蓝海 -->
<h2>四 · 红海 / 蓝海：用供需缺口判定</h2>
<div class="card">
<table>
<tr><th>情绪簇</th><th class="ctr">供给份额</th><th class="ctr">需求份额</th><th class="ctr">缺口</th><th class="ctr">平均互动</th><th class="ctr">判定</th></tr>
<tr><td><b>混合簇</b>（负向×治愈交叉）</td><td class="num">11.7%</td><td class="num">20.9%</td><td class="num tag-green">+9.2</td><td class="num">65.6 万</td><td class="ctr"><span class="pill p-green">蓝海核心</span></td></tr>
<tr><td><b>治愈调节</b></td><td class="num">12.0%</td><td class="num">20.4%</td><td class="num tag-green">+8.4</td><td class="num">62.5 万</td><td class="ctr"><span class="pill p-green">蓝海</span></td></tr>
<tr><td><b>负面状态</b></td><td class="num">17.1%</td><td class="num">16.4%</td><td class="num">-0.7</td><td class="num">35.4 万</td><td class="ctr"><span class="pill p-amber">均衡</span></td></tr>
<tr><td><b>核心情绪</b></td><td class="num">23.6%</td><td class="num">20.7%</td><td class="num">-2.8</td><td class="num">32.5 万</td><td class="ctr"><span class="pill p-amber">均衡</span></td></tr>
<tr><td><b>现实压力</b></td><td class="num">18.6%</td><td class="num">13.7%</td><td class="num tag-red">-4.9</td><td class="num">27.2 万</td><td class="ctr"><span class="pill p-red">偏红</span></td></tr>
<tr><td><b>态度选择</b>（吐槽/摆烂/发疯）</td><td class="num">17.0%</td><td class="num">7.9%</td><td class="num tag-red">-9.1</td><td class="num">17.1 万</td><td class="ctr"><span class="pill p-red">最红海</span></td></tr>
</table>
<div class="legend">缺口 = 需求份额 − 供给份额（百分点）。<b>态度选择</b>用 17% 的供给只换回 7.9% 的注意力，是全场最典型的"内卷区"；<b>混合簇</b>用 11.7% 的供给拿走 20.9%，是唯一被数据证实的空白区。</div>
</div>

<div class="card">
<table>
<tr><th style="width:12%">人群</th><th style="width:26%">红海卖点（表层 / 深层）</th><th style="width:34%">蓝海卖点（表层 / 深层）</th><th style="width:28%">数据依据</th></tr>
<tr><td><b>夜行孤岛者</b></td><td>深夜陪伴歌单、ASMR<br><span style="color:#6b7280">"抱抱你，你不是一个人"</span></td><td>凌晨 3 点能做的 10 件小事 / 一人食一人住<br><span class="tag-green">"允许你脆弱，不必假装坚强"</span></td><td>孤独疏离互动 55.1 万（第二）却仅 105 条；评论率 ×1.16 说明要"说得出口的场"</td></tr>
<tr><td><b>赶路打工人</b></td><td>考研时间表、求职模板<br><span style="color:#6b7280">"努力就会有回报"</span></td><td>已上岸者踩坑清单 / "工资够不够活"算账<br><span class="tag-green">"承认累也可以，不必硬扛"</span></td><td>经济焦虑平均互动仅 15.7 万但 104 条真实需求；分享率 ×1.10 要"可转发的标签"</td></tr>
<tr><td><b>精神内耗者</b></td><td>"5 个停止内耗的方法"标题党<br><span style="color:#6b7280">"要爱自己、接纳自己"</span></td><td>内耗时的身体信号 + 3 个打断动作<br><span class="tag-green">"内耗不是你的错，是环境太卷"</span></td><td>收藏率 16.2% 全站最高（×1.38）——<b>只存不做</b>，说明要"可照做的动作"</td></tr>
<tr><td><b>向上生长者</b></td><td>每日早安语录、正能量短片<br><span style="color:#6b7280">"你要变得更好"</span></td><td>100 天小习惯记录模板 / 与创作者共同成长<br><span class="tag-green">"成长不必赶进度"</span></td><td>治愈向上 250 条、自我成长 206 条，供给充足；收藏 ×1.11 需"最小可记录单位"</td></tr>
<tr><td><b>佛系发疯人</b></td><td>发疯文学表情包、吐槽段子<br><span style="color:#6b7280">"躺平有理"</span></td><td>合法摸鱼的 5 个姿势 / 低成本快乐清单<br><span class="tag-green">"发疯是缓冲，不是放弃"</span></td><td>评论率 ×1.57 最高、收藏 ×0.70 最低——喊完就走；态度选择缺口 -9.1 最红海</td></tr>
<tr><td><b>被推着走的人</b></td><td>"催婚反击 / 不婚宣言"宣泄<br><span style="color:#6b7280">"我的生活我做主"</span></td><td>和家人谈钱的 3 句实操话术 / 独居生活证据<br><span class="tag-green">"不必按别人的时间表活"</span></td><td>分享率 26.2% 全站最高（×1.33）——把内容当武器发给家人；婚恋家庭负向 82.2%</td></tr>
</table>
</div>

<!-- 5 预测模型 -->
<h2>五 · 预测模型：这里，可以拖</h2>
<p class="sub2">模型不是一段公式，是下面这个东西。它把「人群 → 主导情绪 → 时段 → 情绪极性」映射成一个可计算的预期互动，并同步告诉你这个方向的供需状态。</p>

<div class="card">
<div class="code">预期典型互动 = 全站典型值(gmean=59,139) × 时段倍率(slot) × 极性倍率(polarity) × 情绪主类倍率(cat)
倍率全部由 log(1+互动) 的组均值相对全站均值估出，共 2250 条样本 · R²=0.069
供需状态 = 该(时段×情绪)的需求份额 − 供给份额</div>

<div class="out" style="margin-top:14px">
<div class="panel-ctl">
 <div class="ctl-row">
  <label>① 人群（决定主导情绪）</label>
  <select id="selPersona"></select>
 </div>
 <div class="ctl-row">
  <label>② 发布时段 <b id="hourTxt" style="color:var(--accent)">21 点</b></label>
  <input type="range" id="rngHour" min="0" max="23" value="21" step="1">
 </div>
 <div class="ctl-row">
  <label>③ 情绪极性</label>
  <div class="seg" id="segPol">
   <button data-v="负向">负向</button><button data-v="中性">中性</button>
   <button data-v="正向">正向</button><button data-v="混合" class="on">混合</button>
  </div>
 </div>
 <div class="ctl-row">
  <label>④ 情绪主类（可换）</label>
  <select id="selCat"></select>
 </div>
</div>

<div>
 <div style="font-size:12px;color:var(--muted);font-weight:600">预期典型互动（该条件下"一条普通内容"的量级）</div>
 <div class="big-num" id="outEng">—<span>互动</span></div>
 <div style="font-size:12.5px;color:var(--muted);margin:2px 0 10px" id="outBand">—</div>
 <div class="kv"><span>相对全站典型值</span><b id="outLift">—</b></div>
 <div class="kv"><span>该时段 × 该情绪 供给份额</span><b id="outSup">—</b></div>
 <div class="kv"><span>该时段 × 该情绪 需求份额</span><b id="outDem">—</b></div>
 <div class="kv"><span>供需缺口</span><b id="outGap">—</b></div>
 <div style="margin-top:10px" id="outBadge">—</div>
 <div class="play"><div class="t" id="playT">—</div><div class="s" id="playS">—</div></div>
 <div class="avoid" id="avoidT">—</div>
</div>
</div>
</div>

<div class="card"><div id="curveChart" class="chart"></div>
 <div class="legend">该情绪主类在 24 小时的真实典型互动（绿线，左轴）与内容供给条数（灰柱，右轴）。拖动上面的滑块，红点会跟着走——<b>供给曲线和需求曲线的峰不在同一个位置</b>，那个错位就是窗口。</div></div>

<h3>模型读得准不准？三条必须自己先说清的话</h3>
<div class="grid3">
 <div class="card" style="border-left:4px solid var(--red)">
  <div style="font-weight:800;font-size:14px">R² 只有 0.069</div>
  <p style="font-size:12.5px;color:#4b5563;margin:4px 0 0">环境和人群只解释了 6.9% 的互动差异，剩下的 93% 是创意、账号、算法随机性。<b>所以模型不能用来预测"会不会爆"，只能用来排序"哪个方向相对更优"。</b>说它能预测爆款，就是骗人。</p>
 </div>
 <div class="card" style="border-left:4px solid var(--amber)">
  <div style="font-weight:800;font-size:14px">均值 36.9 万 ≠ 典型 5.9 万</div>
  <p style="font-size:12.5px;color:#4b5563;margin:4px 0 0">算术均值被极少数爆款拉高 6.2 倍（最高单条 1555 万）。<b>盯均值做策略，等于拿别人的爆款当自己的目标。</b>模型全程用几何均值（典型值）口径。</p>
 </div>
 <div class="card" style="border-left:4px solid var(--green)">
  <div style="font-weight:800;font-size:14px">"红海惩罚"没被验证</div>
  <p style="font-size:12.5px;color:#4b5563;margin:4px 0 0">控制时段与情绪后，供给密度对<b>单条</b>互动的净效应 r=0.05（不显著）。红海不惩罚"单条能不能爆"，它惩罚的是<b>整类能分到多少注意力</b>——即上表的缺口。</p>
 </div>
</div>

<!-- 6 供需趋势 -->
<h2>六 · 动态看趋势：需求在动，供给也在动</h2>

<h3>① 一天之内：供给峰 ≠ 需求峰</h3>
<div class="card"><div id="supplyChart" class="chart"></div>
 <div class="legend">灰柱=供给份额（这个点发内容的人多不多），蓝柱=需求份额（这个点被分走的注意力多不多）。<b>17–18 点供给最挤（17 点 11.8%、18 点 13.0%）但需求没跟上</b>；<b>19–22 点需求才真正起来（合计 36.6%）</b>——内容发早了。</div></div>

<div class="grid">
 <div class="card"><div id="gapChart" class="chart sm"></div>
  <div class="legend">时段 × 情绪簇 的供需缺口。最深蓝海：<b>傍晚 × 治愈调节 +11.6</b>；最深红海：<b>白天 × 态度选择 -11.1</b>。</div></div>
 <div class="card" style="display:flex;flex-direction:column;justify-content:center">
  <h4 style="margin-top:0">从图里读出的三件事</h4>
  <div style="font-size:13.5px;color:#374151;line-height:2">
   <p><b>1. 深夜是浓度窗口，不是规模窗口。</b>0–6 点供给只占 7.7%，负向占比 63.8%（全站最高），但需求只分到 5.6%、均互动 26.5 万（低于傍晚 41 万）。做深夜是为了<b>打透情绪</b>，不是为了<b>冲量</b>。</p>
   <p><b>2. 1–2 点是效率缝隙。</b>供给仅 2.8%，均互动 37.1 万，接近傍晚水平——人少、效果不差。</p>
   <p><b>3. 傍晚是唯一"需求 > 供给"的时段</b>（+5.8），且缺口集中在治愈调节。不是发内容的人少，是<b>发对情绪的人少</b>。</p>
  </div>
 </div>
</div>

<h3>② 三年之内：供给在撤离"表演情绪"</h3>
<div class="card"><div id="yearChart" class="chart"></div>
 <div class="legend">各情绪簇的内容供给份额按年变化（份额口径，不受近期互动未累积影响）。样本：2023 年 155 条 / 2024 年 153 条 / 2025 年 487 条 / 2026 年 1375 条。</div></div>
<div class="dl">
<b>供给到底怎么变了：</b>「态度选择」（躺平、发疯、吐槽）从 2023 年的 <b>41.3% 一路退到 2026 年的 12.9%</b>——靠玩梗表达情绪的内容在批量退场；同时「核心情绪」从 9.8% 涨到 <b>26.6%</b>、「现实压力」从 14.8% 涨到 <b>21.5%</b>。<b>供给正从"表演情绪"转向"真实压力"。</b><br>
<b>更关键的是反向信号：</b>「治愈调节」的供给从 2024 年 20.3% 退到 2026 年 <b>9.7%</b>，但需求份额仍占 20.4%（缺口 +8.4）。<b>供给在退、需求没退</b>——这才是真正的窗口，不是"治愈很火所以我也做"，而是"做治愈的人在减少，而人还需要治愈"。
</div>

<!-- 7 人货场 -->
<h2>七 · 人 · 货 · 场</h2>
<div class="grid">
 <div class="card"><div id="renhuoChart" class="chart sm"></div>
  <div class="legend">内环=人 / 货 / 场 三视角，外环=细分。方向：<b style="color:#1d4ed8">人（谁在情绪）</b> → <b style="color:#389e0d">货（给什么卖点）</b> → <b style="color:#d97706">场（什么时候）</b>。场是切换货的开关，不是起点。</div></div>
 <div class="card"><div id="slotChart" class="chart sm"></div>
  <div class="legend">内环=时段（按条量），外环=该时段 Top 情绪主类。深夜抑郁低落/孤独占主导，白天学业职场，傍晚治愈与成长回升。</div></div>
</div>
<div class="card">
<table>
<tr><th>场</th><th class="ctr">负向占比</th><th>人更需要什么</th><th>该给的货</th></tr>
<tr><td><b>深夜 0–6</b></td><td class="ctr tag-red">63.8%</td><td>被接住，别要求我行动</td><td>深夜陪伴：不劝睡、不劝想开</td></tr>
<tr><td><b>白天 7–17</b></td><td class="ctr">51.5%</td><td>一条能走通的具体路</td><td>务实解压：模板、话术、算账</td></tr>
<tr><td><b>傍晚 18–23</b></td><td class="ctr">50.9%</td><td>卸下累，也想要一点向上</td><td>治愈陪伴 + 小进步记录</td></tr>
<tr><td><b>开学季 8–9 月</b></td><td class="ctr">—</td><td>被比较的体面</td><td>务实解压 + 被理解</td></tr>
<tr><td><b>春节 / 年末</b></td><td class="ctr">—</td><td>不想被盘问、不想被比较</td><td>婚恋经济话术（可转发的）</td></tr>
</table>
</div>

<!-- 8 红线 -->
<h2>八 · 风险红线（五条，不能踩）</h2>
<div class="warn">
<p><b>1. 不美化抑郁与自伤。</b>抑郁低落类负向占比 84.6%，不能把痛苦当人设；涉及危机须附心理援助热线。</p>
<p><b>2. 不贩卖恐惧。</b>经济焦虑、焦虑类禁止"再不 XX 就完了"。</p>
<p><b>3. 不批判躺平。</b>⑤类族群的"摆烂"是缓冲不是堕落，不做反向鞭打。</p>
<p><b>4. 不冒充诊疗。</b>无资质不诊断、不开药方，须标注"非医疗建议"。</p>
<p><b>5. 不引导深夜线下见面、不煽动代际与性别对立。</b>深夜用户最脆弱；婚恋类去对立化。</p>
</div>

<!-- 9 PPT -->
<h2>九 · PPT 汇报大纲（10 页）</h2>
<div class="dl">
<p><b>1</b> 封面 + 数据边界（2250 条 / 互动代理 / 删失说明）</p>
<p><b>2</b> 三个定义：卖点 / 人心 / 红蓝海（用供需缺口定义）</p>
<p><b>3</b> 需求挖掘：四类互动 = 四种需求（本课第一个亮点）</p>
<p><b>4</b> 六类人群画像（每类一句"没说出口的话"）</p>
<p><b>5</b> 红海蓝海判定表 + 每类人群卖点对照</p>
<p><b>6</b> 预测模型：现场拖动滑块演示（本课核心）</p>
<p><b>7</b> 模型的三条诚实边界（R²、均值陷阱、红海未验证）</p>
<p><b>8</b> 供需趋势：一天的错位 + 三年的撤离</p>
<p><b>9</b> 人货场 + 时间匹配矩阵</p>
<p><b>10</b> 风险红线 + 题眼</p>
</div>

<!-- 10 Prompt -->
<h2>十 · 可复用 Prompt 子模块</h2>
<div class="code">【情绪 · 卖点 · 需求 拆解器｜换数据集可直接复用】

你是[平台/品类]的情绪-卖点策略分析师。所有结论必须引用字段与数值，不得编造；样本清洗与字段缺失须显式说明。

1｜定义可计算化
- 卖点 = 表层功能卖点 + 深层情绪价值卖点
- 人心 = 用户未说出口的诉求
- 红海/蓝海用供需缺口判定：供给份额（条数占比）− 需求份额（互动占比），负=红海，正=蓝海。禁止用"感觉拥挤"下判断。

2｜需求挖掘
把互动拆成 点赞/评论/收藏/分享，分别对应 认同/表达/工具/身份 四类需求；按"相对全站基准的偏离倍数"判定每类人群的主导需求。

3｜人群分群（≥5 类）
仅用[情绪标签 + 互动结构 + 发布时间]三维推导，禁止代际套话。每类输出：命名、触发情绪、行为特征、高频关键词、未说出口的诉求、消费场景、主导需求类型。说明是否允许重叠。

4｜红蓝海卖点
每类拆 红海(表层/深层) vs 蓝海(表层/深层)，每条标注数据依据（样本量/互动/缺口）。

5｜预测模型（必须可运行）
给出乘法模型：预期值 = 全站典型值 × 时段倍率 × 极性倍率 × 情绪主类倍率，倍率由 log(1+指标) 组均值相对均值估出。
必须报告：R²、样本量、几何均值与算术均值的差距、以及哪些假设未被数据支持。
禁止把 R² 很低的模型包装成"精准预测"。

6｜供需趋势
按小时、按年（或季度）分别算供给份额与需求份额，指出峰位错配与结构迁移。若近期样本存在互动未累积（右删失），只讲份额不讲绝对量。

7｜风险红线 + 不可用的卖点
不美化痛苦、不贩卖恐惧、不道德批判、不冒充专业、不诱导脆弱人群线下接触、不煽动对立。

8｜输出
课堂大纲（10 页内）+ 可交互预测器（滑块：人群/时段/极性）+ 本 Prompt 的完整复述。</div>

<!-- 题眼 -->
<h2><span style="background:var(--cyan);color:#fff;padding:2px 10px;border-radius:5px;font-size:12px;font-weight:700;margin-right:10px;vertical-align:middle">题眼</span>卖点之后的人心是什么？</h2>
<div class="card" style="border-left:5px solid var(--cyan)">
 <p style="font-size:15px;line-height:1.95;margin-top:0">数据给的答案很朴素：<b>评论率全部低于基准、收藏率只有两类高于基准、分享率却在两类人身上冲到 26%</b>。也就是说，年轻人刷这些内容，多数时候<b>不想说话、不想学东西，只想把它转出去</b>——转给同事看"这就是我"，转给家人看"你别再问"。</p>
 <p style="font-size:15px;line-height:1.95">所以卖点之后的人心，不是"被治愈"，而是<b>「替我说」</b>。</p>
 <div class="slogan">卖点是我告诉你我有什么；人心是你替我把我没法说的话说出口。<br>当所有人都在教年轻人"怎么变好"时，真正稀缺的是替他说一句：<b style="color:#0e7490">"你这样，也可以。"</b></div>
</div>

<footer>
数据：抖音年轻人情绪视频明细 · 有效样本 2250 条（原始 2256，剔除 0 互动与无发布时间）· 需求代理：互动总量=点赞+评论+收藏+分享（播放数未采集）· 模型：log(1+互动) 乘法主效应，R²=0.069 · 全部数值由 stats_trend.py 真实计算，可复现。
</footer>
</div>

<script>
const DATA = __DATA__;
const M = DATA.model;
const CT='#1f2937', CM='#6b7280', CA='#9ca3af', CL='#e3e8ef', CS='#eef1f5';
const RED='#d4380d', GREEN='#389e0d', AMBER='#d48806', BLUE='#1d4ed8', CYAN='#0e7490';
const fmt = n => n>=10000 ? (n/10000).toFixed(1)+'万' : Math.round(n).toLocaleString();

// ---------- 需求结构（四类互动）----------
(function(){
 const P = DATA.personas, names = P.map(p=>p.name);
 const mk=(name,key,color)=>({name,type:'line',smooth:true,symbolSize:7,lineStyle:{width:2.2,color},itemStyle:{color},
   data:P.map(p=>p[key])});
 echarts.init(document.getElementById('demandChart')).setOption({
  backgroundColor:'transparent',
  title:{text:'六类人群的互动结构（% of 互动总量）',left:'center',textStyle:{color:CT,fontSize:14,fontWeight:700}},
  tooltip:{trigger:'axis'},
  legend:{bottom:0,textStyle:{color:CM,fontSize:11},itemWidth:14,itemHeight:8},
  grid:{left:60,right:30,top:46,bottom:52},
  xAxis:{type:'category',data:names,axisLabel:{color:CT,fontSize:11,fontWeight:600},axisLine:{lineStyle:{color:CL}}},
  yAxis:{type:'value',name:'%',axisLabel:{color:CM},splitLine:{lineStyle:{color:CS}}},
  series:[mk('点赞（认同）','like','#94a3b8'),mk('评论（表达）','cmt',AMBER),mk('收藏（工具）','fav',GREEN),mk('分享（身份）','shr',BLUE)]
 });
})();

// ---------- 24h 供给 vs 需求 ----------
(function(){
 const H=DATA.hours;
 echarts.init(document.getElementById('supplyChart')).setOption({
  backgroundColor:'transparent',
  title:{text:'24 小时：谁在发内容，注意力在哪',left:'center',textStyle:{color:CT,fontSize:15,fontWeight:700}},
  tooltip:{trigger:'axis',axisPointer:{type:'shadow'},
   formatter:p=>{const h=H[p[0].dataIndex];return `${h.h} 点<br>供给份额 ${h.supply_share}%（${h.supply} 条）<br>需求份额 ${h.demand_share}%<br>均互动 ${fmt(h.eng)}`;}},
  legend:{bottom:0,textStyle:{color:CM,fontSize:11},itemWidth:12,itemHeight:8},
  grid:{left:56,right:30,top:50,bottom:52},
  xAxis:{type:'category',data:H.map(d=>d.h+'点'),axisLabel:{color:CM,fontSize:10,interval:1},axisLine:{lineStyle:{color:CL}}},
  yAxis:{type:'value',name:'份额 %',axisLabel:{color:CM},splitLine:{lineStyle:{color:CS}}},
  series:[
   {name:'供给份额',type:'bar',barWidth:'42%',itemStyle:{color:'#cbd5e1',borderRadius:[2,2,0,0]},data:H.map(d=>d.supply_share)},
   {name:'需求份额',type:'bar',barWidth:'42%',itemStyle:{color:BLUE,borderRadius:[2,2,0,0]},data:H.map(d=>d.demand_share)}
  ]
 });
})();

// ---------- 时段×情绪 缺口热力 ----------
(function(){
 const SL=['深夜 0–6','白天 7–17','傍晚 18–23'], CLS=['核心情绪','现实压力','负面状态','态度选择','治愈调节'];
 const vals=DATA.heat_gap.map(d=>({value:[d[1],d[0],d[2]]}));
 const sup=DATA.heat_supply;
 echarts.init(document.getElementById('gapChart')).setOption({
  backgroundColor:'transparent',
  title:{text:'供需缺口热力图（需求份额 − 供给份额）',left:'center',textStyle:{color:CT,fontSize:13,fontWeight:700}},
  tooltip:{formatter:p=>{const i=p.value[1],j=p.value[0];const s=sup.find(x=>x[0]===i&&x[1]===j);
   return `${SL[i]} × ${CLS[j]}<br>缺口 ${p.value[2]>0?'+':''}${p.value[2]} 个百分点<br>样本 ${s?s[2]:0} 条`;}},
  grid:{left:80,right:24,top:58,bottom:56},
  xAxis:{type:'category',data:CLS,axisLabel:{color:CT,fontSize:11,fontWeight:600},splitArea:{show:true}},
  yAxis:{type:'category',data:SL,axisLabel:{color:CT,fontSize:11,fontWeight:600},splitArea:{show:true}},
  visualMap:{min:-12,max:12,calculable:false,orient:'horizontal',left:'center',bottom:0,
   textStyle:{color:CM,fontSize:10},text:['蓝海','红海'],
   inRange:{color:['#d4380d','#fca5a5','#ffffff','#a7e08a','#389e0d']}},
  series:[{type:'heatmap',data:vals,label:{show:true,color:'#1f2937',fontWeight:700,fontSize:11,
   formatter:p=>(p.value[2]>0?'+':'')+p.value[2]},
   itemStyle:{borderColor:'#fff',borderWidth:2}}]
 });
})();

// ---------- 年度供给结构 ----------
(function(){
 const Y=DATA.years, C=['#1d4ed8','#d97706','#d4380d','#6b7280','#389e0d'];
 echarts.init(document.getElementById('yearChart')).setOption({
  backgroundColor:'transparent',
  title:{text:'内容供给结构按年变化（占当年样本 %）',left:'center',textStyle:{color:CT,fontSize:15,fontWeight:700}},
  tooltip:{trigger:'axis',axisPointer:{type:'shadow'},valueFormatter:v=>v+'%'},
  legend:{bottom:0,textStyle:{color:CM,fontSize:11},itemWidth:12,itemHeight:8},
  grid:{left:56,right:30,top:50,bottom:52},
  xAxis:{type:'category',data:Y.map(y=>y+' 年'),axisLabel:{color:CT,fontWeight:600},axisLine:{lineStyle:{color:CL}}},
  yAxis:{type:'value',name:'%',max:100,axisLabel:{color:CM},splitLine:{lineStyle:{color:CS}}},
  series:DATA.yshare.map((s,i)=>({name:s.name,type:'bar',stack:'a',barWidth:'46%',
    itemStyle:{color:C[i]},emphasis:{focus:'series'},
    label:{show:i===3,color:'#fff',fontSize:10,fontWeight:700,formatter:p=>p.value>10?p.value+'%':''},
    data:s.data}))
 });
})();

// ---------- 人货场 ----------
(function(){
 const pc=DATA.personas.map(p=>({name:p.name,value:p.n}));
 const goods={'核心情绪':'深夜陪伴型'};
 const g={};
 DATA.personas.forEach(p=>{g[p.name]=p.n});
 const G=[{'name':'深夜陪伴型','value':517},{'name':'务实解压型','value':416},{'name':'自我成长型','value':924},
          {'name':'情绪宣泄型','value':147},{'name':'婚恋经济话术型','value':246}];
 const F=[{'name':'深夜 0-6','value':174},{'name':'白天 7-17','value':909},{'name':'傍晚 18-23','value':1167}];
 echarts.init(document.getElementById('renhuoChart')).setOption({
  backgroundColor:'transparent',
  tooltip:{trigger:'item',formatter:p=>p.name+'：'+p.value+' 条'},
  series:[{type:'sunburst',center:['50%','52%'],sort:null,emphasis:{focus:'ancestor'},
   itemStyle:{borderColor:'#ffffff',borderWidth:1.5},
   levels:[{r0:'0%',r:'12%',label:{show:false}},
           {r0:'12%',r:'42%',label:{rotate:0,color:'#fff',fontWeight:800,fontSize:12}},
           {r0:'42%',r:'92%',label:{rotate:'radial',color:'#1f2937',fontSize:9,fontWeight:600}}],
   data:[{name:'人·货·场',children:[
     {name:'人',value:2250,itemStyle:{color:BLUE},children:pc},
     {name:'货',value:2250,itemStyle:{color:GREEN},children:G},
     {name:'场',value:2250,itemStyle:{color:AMBER},children:F}]}]}]
 });
})();

// ---------- 时间双层环 ----------
(function(){
 const col=[['#1d4ed8','#3b82f6','#60a5fa','#93c5fd','#bfdbfe','#dbeafe'],
            ['#d97706','#f59e0b','#fbbf24','#fcd34d','#fde68a','#fef3c7'],
            ['#389e0d','#4ade80','#86efac','#bbf7d0','#d9f99d','#ecfccb']];
 const inner=DATA.slot_data.map((s,i)=>({name:s.name,value:s.value,itemStyle:{color:col[i][0]}}));
 const outer=[];
 DATA.slot_data.forEach((s,si)=>s.children.forEach((c,ci)=>outer.push({name:c.name,value:c.value,itemStyle:{color:col[si][ci%6]}})));
 echarts.init(document.getElementById('slotChart')).setOption({
  backgroundColor:'transparent',
  tooltip:{trigger:'item',formatter:p=>p.name+'：'+p.value+' 条'},
  series:[
   {type:'pie',radius:['26%','48%'],center:['50%','52%'],itemStyle:{borderColor:'#fff',borderWidth:2},
    label:{position:'inner',formatter:'{b}\n{d}%',color:'#fff',fontWeight:700,fontSize:10.5},data:inner},
   {type:'pie',radius:['52%','78%'],center:['50%','52%'],itemStyle:{borderColor:'#fff',borderWidth:1.5},
    label:{formatter:'{b}',color:'#374151',fontSize:9},labelLine:{length:8,length2:8,lineStyle:{color:'#cbd5e1'}},data:outer}
  ]
 });
})();

// ================= 预测器 =================
const PLAY = {
 '夜行孤岛者':{
  '深夜 0-6':['陪你到天亮的那条视频','不劝你睡，也不劝你想开，只是有人在。','早睡打卡 / 自律作息表'],
  '白天 7-17':['白天也在假装没事的人','允许你低电量运行，不追问原因。','"你要阳光一点"'],
  '傍晚 18-23':['今天你已经撑得够久了','把今天的累先放下，明天再说。','加班励志 / 逆袭故事']},
 '赶路打工人':{
  '深夜 0-6':['明天还要上班，但今晚先不想','睡前 3 分钟把待办清空。','深夜给你做职业规划'],
  '白天 7-17':['这周就能用上的 3 个模板','周报、汇报、述职，直接抄。','"努力就会有回报"'],
  '傍晚 18-23':['下班后的 20 分钟是自己的','通勤、做饭、洗澡的仪式感。','副业搞钱焦虑']},
 '精神内耗者':{
  '深夜 0-6':['内耗的人，半夜都在重播白天','你不是想太多，是太在意。','"5 步停止内耗"'],
  '白天 7-17':['停止内耗的具体动作清单','3 个身体信号 + 3 个打断动作。','"爱自己"口号'],
  '傍晚 18-23':['今天那件事，其实没那么多人在看','把聚光灯关掉，你就能松一点。','社交复盘到自责']},
 '向上生长者':{
  '深夜 0-6':['不用每天的进步都被看见','慢慢来，也算在走。','打卡焦虑'],
  '白天 7-17':['100 天小习惯记录模板','可记录的最小单位，一天一格。','"自律即自由"'],
  '傍晚 18-23':['今天有一件小事做成了','睡前记一件，不用记十件。','宏大目标 / 人生规划']},
 '佛系发疯人':{
  '深夜 0-6':['发疯文学：明天继续上班版','笑一下再睡，明天照样要上班。','说教式劝努力'],
  '白天 7-17':['合法摸鱼的 5 个姿势','战略性休息不是放弃。','"卷起来才有出路"'],
  '傍晚 18-23':['下班后的 1 小时属于你自己','低成本快乐清单，不花钱。','"搞副业才是正事"']},
 '被推着走的人':{
  '深夜 0-6':['被催婚的人，半夜都在想什么','不是你不够好，是时间表不同。','劝分 / 劝婚'],
  '白天 7-17':['和家人谈钱的 3 句实操话术','把天聊下去，不吵起来。','"断绝关系"式宣泄'],
  '傍晚 18-23':['一个人吃饭也可以很好','独居生活的真实证据。','贩卖孤独与遗憾']}
};
const PRI = {
 '夜行孤岛者':'孤独疏离','赶路打工人':'学业职场','精神内耗者':'内耗',
 '向上生长者':'治愈向上','佛系发疯人':'躺平摆烂','被推着走的人':'婚恋家庭'};

const $=id=>document.getElementById(id);
const P_MAP = {}; DATA.personas.forEach(p=>P_MAP[p.name]=p);
let cur = {persona:'精神内耗者', hour:21, pol:'混合', cat:'内耗'};

// 填下拉
DATA.personas.forEach(p=>{
 const o=document.createElement('option'); o.value=p.name; o.textContent=p.name+`（主导：${p.top_cat}）`;
 if(p.name===cur.persona) o.selected=true; $('selPersona').appendChild(o);
});
M.cats.forEach(c=>{
 const o=document.createElement('option'); o.value=c; o.textContent=c;
 if(c===cur.cat) o.selected=true; $('selCat').appendChild(o);
});

function slotOf(h){ return h<=6?'深夜 0-6':(h<=17?'白天 7-17':'傍晚 18-23'); }
function catHourStat(cat,h){
 const arr = M.cat_hour[cat] || [];
 const row = arr.find(x=>x.h===h);
 return row || {n:0,geo:null};
}
function heatCell(slotIdx, cat){
 const CLS=['核心情绪','现实压力','负面状态','态度选择','治愈调节'];
 const j=CLS.indexOf(cat); if(j<0) return null;
 const g=DATA.heat_gap.find(d=>d[0]===slotIdx&&d[1]===j);
 return g ? g[2] : null;
}

function render(){
 const slot = slotOf(cur.hour);
 const sm = M.slot[slot] || 1, pm = M.pol[cur.pol] || 1, cm = M.cat_mult[cur.cat] || 1;
 const pred = M.gmean * sm * pm * cm;
 $('hourTxt').textContent = cur.hour + ' 点';

 const band = M.cell_band[slot+'|'+cur.cat];
 $('outEng').innerHTML = fmt(pred) + '<span>互动</span>';
 $('outBand').textContent = band
   ? `该条件下真实样本 ${band.n} 条，中位 ${fmt(band.med)}，中间 50% 落在 ${fmt(band.p25)} – ${fmt(band.p75)}`
   : `该条件样本不足 5 条，无法给区间（模型外推，谨慎使用）`;
 $('outLift').textContent = (pred / M.gmean).toFixed(2) + ' ×';
 $('outLift').style.color = pred/ M.gmean >= 1 ? GREEN : RED;

 const slotIdx = cur.hour<=6?0:(cur.hour<=17?1:2);
 const cell = DATA.heat_supply.find(d=>d[0]===slotIdx);
 // 供给/需求份额：按时段整体 × 该情绪的占比近似
 const sr = DATA.slot_rows[slotIdx];
 const gap = heatCell(slotIdx, cur.cat);
 // 该情绪在此时段内的份额（用热力条数推算）
 const totCell = DATA.heat_supply.filter(d=>d[0]===slotIdx).reduce((a,b)=>a+b[2],0);
 const myCell  = DATA.heat_supply.find(d=>d[0]===slotIdx&&d[1]===['核心情绪','现实压力','负面状态','态度选择','治愈调节'].indexOf(cur.cat));
 const supShare = (myCell&&totCell) ? (myCell[2]/totCell*100) : null;

 $('outSup').textContent = supShare!==null ? supShare.toFixed(1)+'%' : '—';
 $('outDem').textContent = (supShare!==null && gap!==null) ? (supShare+gap).toFixed(1)+'%' : '—';
 const gEl=$('outGap');
 if(gap===null){ gEl.textContent='—'; }
 else { gEl.textContent=(gap>0?'+':'')+gap+' pt'; gEl.style.color = gap>0?GREEN:RED; }

 const badge=$('outBadge');
 if(gap===null){ badge.innerHTML='<span class="pill p-amber">该情绪在此档样本不足</span>'; }
 else if(gap>=6){ badge.innerHTML='<span class="pill p-green">蓝海窗口</span> 需求明显跑赢供给，同类内容还不多'; }
 else if(gap>=2){ badge.innerHTML='<span class="pill p-green">偏蓝</span> 供给略有缺口，可以试'; }
 else if(gap>-2){ badge.innerHTML='<span class="pill p-amber">均衡</span> 竞争与需求基本持平'; }
 else if(gap>-6){ badge.innerHTML='<span class="pill p-red">偏红</span> 供给已超过需求，需靠差异化切口'; }
 else { badge.innerHTML='<span class="pill p-red">红海预警</span> 供给严重过剩，同一说法已被讲完'; }

 const pl = (PLAY[cur.persona]||{})[slot] || ['—','—','—'];
 $('playT').textContent = pl[0];
 $('playS').textContent = pl[1];
 $('avoidT').textContent = '不推：' + pl[2];

 // 曲线高亮点
 const ch = echarts.getInstanceByDom($('curveChart'));
 if(ch){
  const st = catHourStat(cur.cat, cur.hour);
  ch.setOption({series:[{name:'当前时段',data:[[cur.hour, st.geo]]}]});
 }
}

// 曲线图
function buildCurve(){
 const arr = M.cat_hour[cur.cat] || [];
 const ch = echarts.init($('curveChart'));
 const st = arr.find(x=>x.h===cur.hour) || {};
 ch.setOption({
  backgroundColor:'transparent',
  title:{text:'该情绪主类的一天：需求曲线 vs 供给曲线',left:'center',textStyle:{color:CT,fontSize:14,fontWeight:700}},
  tooltip:{trigger:'axis',formatter:p=>{
    const h=p[0].dataIndex; const a=arr[h]||{};
    return `${h} 点<br>典型互动 ${a.geo?fmt(a.geo):'样本不足'}<br>供给 ${a.n||0} 条`;}},
  legend:{bottom:0,textStyle:{color:CM,fontSize:11},itemWidth:12,itemHeight:8},
  grid:{left:62,right:58,top:50,bottom:52},
  xAxis:{type:'category',data:arr.map(x=>x.h),axisLabel:{color:CM,fontSize:10,interval:1},axisLine:{lineStyle:{color:CL}}},
  yAxis:[
   {type:'value',name:'典型互动',axisLabel:{color:CM,formatter:v=>v>=10000?(v/10000).toFixed(0)+'万':v},splitLine:{lineStyle:{color:CS}}},
   {type:'value',name:'供给条数',axisLabel:{color:CA},splitLine:{show:false}}
  ],
  series:[
   {name:'供给条数',type:'bar',yAxisIndex:1,barWidth:'46%',itemStyle:{color:'#e2e8f0',borderRadius:[2,2,0,0]},
    data:arr.map(x=>x.n)},
   {name:'典型互动',type:'line',smooth:true,connectNulls:true,symbolSize:6,
    lineStyle:{width:2.6,color:GREEN},itemStyle:{color:GREEN},areaStyle:{color:'rgba(56,158,13,.08)'},
    data:arr.map(x=>x.geo)},
   {name:'当前时段',type:'scatter',symbolSize:13,itemStyle:{color:RED,borderColor:'#fff',borderWidth:2},
    data:[[cur.hour, st.geo]]}
  ]
 });
}
function rebuildCurve(){ const ch=echarts.getInstanceByDom($('curveChart')); if(ch) ch.dispose(); buildCurve(); render(); }

$('selPersona').addEventListener('change',e=>{
 cur.persona=e.target.value;
 cur.cat = PRI[cur.persona] || P_MAP[cur.persona].top_cat;
 $('selCat').value = cur.cat;
 rebuildCurve();
});
$('selCat').addEventListener('change',e=>{ cur.cat=e.target.value; rebuildCurve(); });
$('rngHour').addEventListener('input',e=>{ cur.hour=+e.target.value; render(); });
Array.from($('segPol').children).forEach(b=>{
 b.addEventListener('click',()=>{
  Array.from($('segPol').children).forEach(x=>x.classList.remove('on'));
  b.classList.add('on'); cur.pol=b.dataset.v; render();
 });
});

buildCurve(); render();

window.addEventListener('resize',()=>{document.querySelectorAll('.chart').forEach(el=>{
 const c=echarts.getInstanceByDom(el); if(c) c.resize();});});
</script>
</body>
</html>'''

HTML = HTML.replace('__ECHARTS__', echarts_js).replace('__DATA__', DATA_JSON)
open('抖音年轻人情绪_卖点与人心_课堂报告.html','w',encoding='utf-8').write(HTML)
print('written bytes:', len(HTML))
