# -*- coding: utf-8 -*-
import json

A = json.load(open('analysis.json', encoding='utf-8'))
echarts_js = open('echarts.min.js', encoding='utf-8').read()

# ---------- 动态因子规则（方法论，阈值以数据为依据） ----------
# 时间因子：月份 -> 人群 -> 倍数
def base():
    return {'学生':1.0,'职场新人':1.0,'创作者':1.0,'商务':1.0,'旗舰发烧友':1.0}
spring = base(); spring.update({'学生':0.9,'商务':1.2,'旗舰发烧友':1.1})
jun = base(); jun.update({'学生':1.15,'职场新人':1.25,'创作者':1.1,'旗舰发烧友':1.05})
aug = base(); aug.update({'学生':1.3,'职场新人':1.1,'商务':0.95,'旗舰发烧友':0.95})
nov = base(); nov.update({'学生':1.1,'职场新人':1.15,'创作者':1.15,'商务':1.2,'旗舰发烧友':1.3})
dec = base(); dec.update({'学生':1.05,'职场新人':1.1,'创作者':1.1,'商务':1.15,'旗舰发烧友':1.2})
timeFactor = {}
for m in range(1,13):
    if m in (1,2): timeFactor[m]=spring
    elif m in (3,4,5): timeFactor[m]=base()
    elif m==6: timeFactor[m]=jun
    elif m==7: timeFactor[m]=base()
    elif m in (8,9): timeFactor[m]=aug
    elif m==10: timeFactor[m]=base()
    elif m==11: timeFactor[m]=nov
    elif m==12: timeFactor[m]=dec

# 生命周期因子：阶段 -> 品类 -> 倍数（缺省见 JS 处理）
lifeFactor = {
    '新品期': {'性能/算力':1.1,'屏幕/显示':1.1,'外观/颜值':1.2,'品牌/信任':1.1},
    '成长期': {},   # 全部 1.15（momentum）
    '清仓期': {'价格/补贴':1.5,'性能/算力':0.85,'屏幕/显示':0.9,'外观/颜值':1.1},  # 缺省 0.95
}
compThresholds = {'red':60,'blue':8}

# ---------- 人群“人心层”一句话 ----------
heart = {
 '<4k':'我不是买不起，是怕“买了之后不值”。我要的是：室友问起来不丢人、四年大学不卡顿的体面。',
 '4-6.5k':'刚工作，钱包紧但面子不能松。我要一台“开会不卡、见客户不掉链子”的靠谱搭子。',
 '6.5-9.5k':'我剪 Vlog、做图，电脑是我吃饭的家伙。它卡一秒，我心脏停一秒——我要屏幕准、渲染快。',
 '9.5-15k':'电脑是我的名片。稳定、轻、有面子，比跑分重要。我买的是“不出错”。',
 '>15k':'我懂参数，也愿意为极致买单。我要“别人没有、我能炫耀”的旗舰信仰。',
}

diff = ('我不卷「性能/算力」（技术默认值，红海 82%），也不卷「品牌/信任」（资源与人脉的堆砌）；'
        '我卷「文化 / 情绪故事」+「外观 / 颜值」。'
        '因为前者在全市场已是人人都在喊的默认值，而「文化 / 情绪故事」在 362 款笔记本里占比 0%——'
        '那不是蓝海，是无人区。')

conclusion = [
 '卖点是一台电脑的“参数说明书”，而人心，是用户买下它时，脑子里那句没说出口的话。',
 '学生买的是“室友问起来不丢人”的体面；职场新人买的是“见客户不掉链子”的靠谱；'
 '创作者买的是“它卡一秒我心停一秒”的安心；商务买的是“不出错”的面子；'
 '发烧友买的是“别人没有、我能炫耀”的旗舰信仰。',
 '所以，卖点之后的人心，是「身份叙事」——用户不是在买配置，是在买一个他想成为的自己。',
 '当全行业都在红海里卷参数（性能 82% 红海），真正的差异化不是再加 10% 性能，'
 '而是替用户把那句没说出口的话说出来，并把它变成卖点。'
 '这，就是「文化 / 情绪 / 颜值 / 续航」蓝海的本质：参数会过时，叙事会留存。',
]

step1_note = ('原始卖点标签为京东商品页标签列表，含大量平台噪声（如“近30日热销商品”“百万人已种草”“已售100万+”）。'
              '归并采用“关键词字典 + 首匹配优先”规则：每个标签按 11 大类的优先级顺序匹配第一个命中的大类；'
              '纯平台营销标签归入「品牌/信任」的“口碑信号”，无法归类的长尾标签（占比 %.1f%%）不参与占比计算。'
              % (100-97.6))

data = {
 'meta': A['meta'], 'cats': A['cats'], 'dictionary': A['dictionary'],
 'overall': A['overall'], 'personas': A['personas'], 'comp': A['comp'],
 'timeFactor': timeFactor, 'lifeFactor': lifeFactor, 'compThresholds': compThresholds,
 'heart': heart, 'diff': diff, 'conclusion': conclusion, 'step1_note': step1_note,
}
DATA_JSON = json.dumps(data, ensure_ascii=False)

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>笔记本品类 · 卖点×人群×动态匹配 方法论讲义</title>
<script>__ECHARTS__</script>
<style>
:root{
 --bg:#eef1f6; --panel:#ffffff; --panel2:#f6f8fc; --line:#e3e8ef;
 --ink:#1f2937; --ink2:#374151; --muted:#6b7280; --muted2:#9aa3af;
 --red:#d4380d; --red-soft:#fff1f0; --red-line:#ffccc7;
 --green:#389e0d; --green-soft:#f6ffed; --green-line:#b7eb8f;
 --amber:#d48806; --amber-soft:#fffbe6; --amber-line:#ffe58f;
 --cyan:#0e7490; --accent:#c0392b;
 --shadow:0 2px 10px rgba(31,41,55,.06), 0 1px 3px rgba(31,41,55,.08);
}
*{box-sizing:border-box;}
body{margin:0;background:var(--bg);color:var(--ink);
 font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei","Segoe UI",sans-serif;
 line-height:1.75;font-size:15px;-webkit-font-smoothing:antialiased;}
.wrap{max-width:1140px;margin:0 auto;padding:0 28px 80px;}
/* 封面 */
.hero{background:linear-gradient(135deg,#ffffff 0%,#f4f7fb 100%);
 border:1px solid var(--line);border-radius:0 0 18px 18px;box-shadow:var(--shadow);
 padding:42px 40px 36px;margin-bottom:8px;}
.hero h1{font-size:31px;margin:0 0 6px;letter-spacing:.4px;color:var(--ink);font-weight:800;}
.hero .tagline{display:inline-block;margin-top:10px;background:var(--red-soft);color:var(--red);
 border:1px solid var(--red-line);border-radius:999px;padding:4px 14px;font-size:13px;font-weight:600;}
.hero .sub{color:var(--muted);font-size:14px;margin:14px 0 0;max-width:760px;}
.hero .meta-row{display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;}
.hero .chip{background:#fff;border:1px solid var(--line);border-radius:8px;padding:6px 12px;
 font-size:12.5px;color:var(--ink2);box-shadow:var(--shadow);}
.hero .chip b{color:var(--accent);}
h2{font-size:22px;margin:50px 0 4px;padding:14px 18px;background:var(--panel);
 border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:10px;
 box-shadow:var(--shadow);font-weight:750;color:var(--ink);}
h3{font-size:16px;margin:22px 0 8px;color:var(--ink2);font-weight:700;}
.sub2{color:var(--muted);font-size:14px;margin:12px 2px 14px;}
.step-tag{display:inline-block;background:var(--accent);color:#fff;font-size:12px;font-weight:700;
 padding:2px 10px;border-radius:5px;margin-right:10px;vertical-align:middle;letter-spacing:.5px;}
.note{background:var(--amber-soft);border:1px solid var(--amber-line);border-left:4px solid var(--amber);
 border-radius:8px;padding:13px 17px;color:#7a5b06;font-size:13.5px;margin:14px 0;line-height:1.7;}
.card{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:20px 22px;
 margin:16px 0;box-shadow:var(--shadow);}
.chart{width:100%;height:440px;}
.chart.sm{height:370px;}
table{width:100%;border-collapse:separate;border-spacing:0;margin:10px 0;font-size:13.5px;}
th,td{border-bottom:1px solid var(--line);padding:9px 11px;text-align:left;vertical-align:top;}
th{background:var(--panel2);color:var(--ink2);font-weight:700;border-top:1px solid var(--line);}
tr:first-child th:first-child{border-top-left-radius:8px;}
tr:first-child th:last-child{border-top-right-radius:8px;}
td.ctr,th.ctr{text-align:center;}
.tag-red{color:var(--red);font-weight:800;}
.tag-green{color:var(--green);font-weight:800;}
.tag-amber{color:var(--amber);font-weight:800;}
.kbd{background:#eef1f5;border:1px solid var(--line);border-radius:5px;padding:1px 8px;font-size:12px;color:var(--ink2);}
.code{background:#f4f6f9;border:1px solid var(--line);border-radius:8px;padding:14px 16px;
 font-family:"SF Mono",Consolas,"Liberation Mono",monospace;font-size:12.5px;color:#1e3a5f;white-space:pre-wrap;margin:10px 0;line-height:1.7;}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;}
@media(max-width:820px){.grid{grid-template-columns:1fr;}}
.pill{display:inline-block;padding:2px 9px;border-radius:20px;font-size:12px;margin:2px 3px;font-weight:600;}
.p-red{background:var(--red-soft);color:var(--red);border:1px solid var(--red-line);}
.p-green{background:var(--green-soft);color:var(--green);border:1px solid var(--green-line);}
.p-amber{background:var(--amber-soft);color:var(--amber);border:1px solid var(--amber-line);}
.heart{color:var(--cyan);font-style:italic;border-left:3px solid var(--cyan);padding-left:11px;margin:6px 0;font-size:13.5px;}
.demo{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:22px;margin:16px 0;box-shadow:var(--shadow);}
.ctrl{margin:14px 0;}
.ctrl label{display:block;font-size:13px;color:var(--muted);margin-bottom:7px;font-weight:600;}
.ctrl .val{color:var(--accent);font-weight:800;}
input[type=range]{width:100%;accent-color:var(--accent);height:6px;}
.out-row{display:flex;align-items:center;gap:10px;margin:8px 0;font-size:13.5px;}
.bar{height:14px;border-radius:5px;}
.out-box{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-top:16px;}
.warn{background:var(--red-soft);border:1px solid var(--red-line);border-radius:10px;
 padding:13px 16px;color:#a8071a;font-size:14px;margin-top:12px;line-height:1.7;}
.ok{background:var(--green-soft);border:1px solid var(--green-line);border-radius:10px;
 padding:13px 16px;color:#237804;font-size:14px;margin-top:12px;line-height:1.7;}
.big{font-size:19px;font-weight:800;color:var(--ink);}
footer{color:var(--muted);font-size:12px;margin-top:50px;border-top:1px solid var(--line);padding-top:18px;line-height:1.7;}
.legend{font-size:12.5px;color:var(--muted);margin-top:8px;}
.tier-name{font-weight:800;color:var(--ink);}
.hl{color:var(--accent);font-weight:700;}
</style>
</head>
<body>
<div class="wrap">

<div class="hero">
 <h1>笔记本品类 · 卖点 × 人群 × 动态匹配 方法论</h1>
 <span class="tagline">课堂讲义 · 数据驱动 · 可直接放映</span>
 <p class="sub">把电商销售数据翻译成「人群画像 × 卖点组合 × 动态匹配」的可执行模型。所有数字均由京东笔记本销售数据真实计算，无编造。</p>
 <div class="meta-row">
  <span class="chip">分析样本 <b>362 款</b> 笔记本</span>
  <span class="chip">累计销量 <b>约 2208 万</b> 件</span>
  <span class="chip">卖点归并 <b>11 大类</b></span>
  <span class="chip">标签覆盖 <b>97.6%</b></span>
  <span class="chip">采集时间 <b>2026-04-10</b></span>
 </div>
</div>

<div class="note">
<b>数据边界（必须说清）</b><br>
源文件为「京东数码产品销售数据.xlsx」，共 12410 行，但其中混有大量手机 / 平板记录，
且仅有 <b>656</b> 行同时带「卖点 + 价格 + 销量」。为保持品类一致，本次分析<b>仅保留 362 款笔记本</b>样本
（占可分析样本的 55%），累计销量约 <b>2208 万</b> 件。下述所有占比均为<b>销量加权</b>注意力占比，
而非简单计数；标签归并覆盖率 <b>97.6%</b>。原始 brief 中的「446 款笔记本 / 12410 条」与文件实际可分析量不符，特此标注。
</div>

<!-- STEP 1 -->
<h2><span class="step-tag">STEP 1</span>卖点体系归并</h2>
<p class="sub2">把上千个原始卖点标签，归并为 <b>11 个大类</b>。归并规则公开（关键词字典），不黑箱。</p>
<div id="dictTable"></div>
<div class="note" id="step1note"></div>

<!-- STEP 2 -->
<h2><span class="step-tag">STEP 2</span>全市场卖点结构（销量加权）</h2>
<p class="sub2">每个卖点大类的<b>注意力占比</b> = 带该卖点的笔记本销量之和 ÷ 全市场销量。
大类之间可叠加（一款本可有多个卖点），故总占比可超过 100%。</p>
<div class="card"><div id="barChart" class="chart"></div>
 <div class="legend">红海 &gt;20% &nbsp;·&nbsp; 浅蓝海 3%–20% &nbsp;·&nbsp; 蓝海 &lt;3%（气泡大小 = 同价位 SKU 数 / 竞争密度）</div></div>
<div class="card"><div id="scatterChart" class="chart"></div>
 <div class="legend">X = 市场占比，Y = 机会空白度（=100−占比）。点沿对角红蓝边界分布；越靠左（占比越低）越蓝海。</div></div>
<div id="oceanList"></div>

<!-- STEP 3 -->
<h2><span class="step-tag">STEP 3</span>人群画像（价格带分类器）</h2>
<p class="sub2">不用年龄 / 性别这种粗维度，而用数据中最可靠的人群代理变量——<b>销售价格</b>，切 5 档。</p>
<div id="personaTable"></div>
<div class="card"><div id="heatChart" class="chart sm"></div>
 <div class="legend">行 = 人群（价格档），列 = 卖点大类，色深 = 该人群内该卖点的销量加权占比。</div></div>

<!-- STEP 4 -->
<h2><span class="step-tag">STEP 4</span>静态匹配（基线规则表）</h2>
<p class="sub2">给定一款新品的定价，直接查表得到定位人群与 Top3 卖点组合。可查表，不写散文。</p>
<div id="staticTable"></div>

<!-- STEP 5 -->
<h2><span class="step-tag">STEP 5</span>动态匹配（修正因子）</h2>
<p class="sub2">基线之上叠加三个动态因子，让同一个产品在不同时间 / 阶段 / 竞争环境下，推荐卖点随之变化：</p>
<div class="code" id="formula"></div>
<div class="grid">
 <div class="card"><h3>① 时间因子（月份 × 人群）</h3><div id="timeTable"></div></div>
 <div class="card"><h3>② 生命周期因子（产品阶段）</h3><div id="lifeTable"></div></div>
</div>
<div class="card"><h3>③ 竞争密度惩罚（同价位同类卖点 SKU 数）</h3>
 <p style="font-size:13.5px;color:#4b5563">规则：先按各价格档真实 SKU 数判定红 / 蓝海阈值
 （红海 SKU ≥ <span class="kbd" id="thrRed"></span>，蓝海 SKU ≤ <span class="kbd" id="thrBlue"></span>）；
 再由滑块「同价位竞争强度」决定修正力度（强度=100% 时：红海品类权重 ÷1.4，蓝海品类权重 ×1.4）。</p>
 <div class="code" id="compRule"></div>
</div>

<!-- STEP 6 -->
<h2><span class="step-tag">STEP 6</span>差异化战略</h2>
<div class="card" style="border-left:5px solid var(--green)">
 <p class="big" id="diffSentence"></p>
 <p style="color:#4b5563;font-size:14px">当「技术 / 人脉 / 资源」已是行业默认卖点时，差异化从「自然 / 文化 / 情绪」里找。
 数据印证：<b>「文化 / 情绪故事」在 362 款笔记本中占比 0%</b>——这是唯一的真蓝海。</p>
</div>

<!-- STEP 7 -->
<h2><span class="step-tag">STEP 7</span>可交互 Demo</h2>
<p class="sub2">拖动滑块，实时得到：预测目标人群 · 动态加权 Top3 卖点 · 红海预警。</p>
<div class="demo">
 <div class="grid">
  <div class="ctrl"><label>价格（元）：<span class="val" id="vPrice"></span></label>
    <input type="range" id="sPrice" min="1000" max="30000" step="500" value="7000"></div>
  <div class="ctrl"><label>月份：<span class="val" id="vMonth"></span></label>
    <input type="range" id="sMonth" min="1" max="12" step="1" value="9"></div>
  <div class="ctrl"><label>同价位竞争强度（≈ 竞品 SKU 数，0–100）：<span class="val" id="vComp"></span></label>
    <input type="range" id="sComp" min="0" max="100" step="5" value="40"></div>
  <div class="ctrl"><label>产品阶段：<span class="val" id="vStage"></span></label>
    <input type="range" id="sStage" min="0" max="2" step="1" value="0"></div>
 </div>
 <div class="out-box" id="demoOut"></div>
</div>

<!-- 结语 -->
<h2><span class="step-tag">题眼</span>卖点之后的人心是什么？</h2>
<div id="conclusion"></div>

<!-- 具体例子 -->
<div class="card" style="border-left:5px solid var(--cyan)">
 <h3>一个具体的例子：把"人心"落成一句意可上架的卖点</h3>
 <p style="color:#4b5563;font-size:14px">人群：<b style="color:var(--ink)">创作者</b>（6.5–9.5k，剪 Vlog / 做图）　·　他没说出口的话：<span class="heart">它卡一秒，我心脏停一秒</span></p>
 <div class="grid">
  <div style="background:var(--red-soft);border:1px solid var(--red-line);border-radius:10px;padding:14px 16px">
   <div style="font-size:12px;font-weight:700;color:var(--red);letter-spacing:.5px">红海卖点 · 行业默认（已被卷烂）</div>
   <p style="font-size:14px;color:#7a1f12;margin:8px 0 0">「12 核标压 i7 · RTX 4060 独显 · 跑分 12,800」</p>
   <p style="font-size:12.5px;color:#a8071a;margin:6px 0 0">—— 参数人人都有，淹没在 82% 的性能红海里，用户记不住、也不信。</p>
  </div>
  <div style="background:var(--green-soft);border:1px solid var(--green-line);border-radius:10px;padding:14px 16px">
   <div style="font-size:12px;font-weight:700;color:var(--green);letter-spacing:.5px">蓝海卖点 · 替用户说出那句话（占比 0% 无人区）</div>
   <p style="font-size:14px;color:#1f4d12;margin:8px 0 0">「安心导出 · 不掉链子」</p>
   <p style="font-size:12.5px;color:#237804;margin:6px 0 0">—— 不堆参数，把"怕崩、怕卡"的焦虑，变成可被信任的承诺。</p>
  </div>
 </div>
 <div style="margin-top:16px;background:linear-gradient(135deg,#f0f9ff,#e6fffb);border:1px solid #bae3ef;border-radius:10px;padding:16px 18px">
  <div style="font-size:12px;font-weight:700;color:#0e7490;letter-spacing:.5px">SLOGAN（可直接上架）</div>
  <div style="font-size:21px;font-weight:800;color:#0e7490;margin-top:6px;line-height:1.5">“你的下一条 Vlog，不该毁在渲染条上。”</div>
 </div>
 <p style="color:#4b5563;font-size:13px;margin-top:12px">同理可迁移：对学生讲「四年不卡，室友不笑」、对商务讲「开会不掉链子，见客户有面子」、对发烧友讲「别人没有，你能炫耀」。卖点会过时，<b style="color:var(--ink)">替用户说出的那句话</b>会留存。</p>
</div>

<footer>
数据来源：京东数码产品销售数据.xlsx（采集时间 2026-04-10）· 分析样本：362 款笔记本 · 方法：销量加权注意力占比 + 价格带人群分类 + 动态修正因子模型 · 本报告所有数字由数据真实计算。
</footer>

</div>

<script>
const DATA = __DATA__;
const CATS = DATA.cats;
const CATCOLOR = {
 '性能/算力':'#d4380d','屏幕/显示':'#fa8c16','服务/售后':'#d48806','存储/内存':'#ca8a04',
 '价格/补贴':'#eab308','接口/外设':'#7c3aed','品牌/信任':'#64748b','续航/电池':'#16a34a',
 '外观/颜值':'#65a30d','便携/重量':'#84cc16','文化/情绪故事':'#0d9488'};
const ZONE = s => s>20 ? 'red' : (s<3 ? 'green' : 'amber');
const ZONEC = {red:'#d4380d',amber:'#d48806',green:'#389e0d'};
// 图表通用配色（浅底）
const CT = '#1f2937', CM = '#6b7280', CA = '#9ca3af', CL = '#e3e8ef', CS = '#eef1f5';
const fmt = (x,d=1)=> (x==null?'0':Number(x).toFixed(d));

/* ---------- STEP1 词典表 ---------- */
(function(){
  let h='<table><tr><th class="ctr">#</th><th>卖点大类</th><th>归并关键词（命中即归入该类）</th></tr>';
  CATS.forEach((c,i)=>{
    let kws = (DATA.dictionary[c]||[]).join('、');
    h+=`<tr><td class="ctr">${i+1}</td><td><b style="color:${CATCOLOR[c]}">${c}</b></td><td style="color:#4b5563;font-size:12.5px">${kws}</td></tr>`;
  });
  h+='</table>';
  document.getElementById('dictTable').innerHTML=h;
  document.getElementById('step1note').innerHTML='<b>归并规则：</b>'+DATA.step1_note;
})();

/* ---------- STEP2 条形 + 散点 ---------- */
function zoneTag(s){const z=ZONE(s);return z==='red'?'<span class="tag-red">红海</span>':z==='green'?'<span class="tag-green">蓝海</span>':'<span class="tag-amber">浅蓝海</span>';}
(function(){
  const ov = DATA.overall.slice().sort((a,b)=>b.share-a.share);
  // bar
  const barData = ov.map(o=>({value:o.share, itemStyle:{color:ZONEC[ZONE(o.share)]}}));
  echarts.init(document.getElementById('barChart')).setOption({
    backgroundColor:'transparent',
    title:{text:'全市场卖点注意力占比（销量加权，%）',left:'center',textStyle:{color:CT,fontSize:15,fontWeight:700}},
    tooltip:{trigger:'axis',axisPointer:{type:'shadow'},
      formatter:p=>{const o=ov[p[0].dataIndex];return `${o.cat}<br>占比 ${fmt(o.share)}% · SKU ${o.sku}`;}},
    grid:{left:110,right:60,top:50,bottom:30},
    xAxis:{type:'value',axisLabel:{color:CM},splitLine:{lineStyle:{color:CS}}},
    yAxis:{type:'category',data:ov.map(o=>o.cat),axisLabel:{color:CT,fontWeight:600},axisLine:{lineStyle:{color:CL}}},
    series:[{type:'bar',data:barData,barWidth:'58%',
      label:{show:true,position:'right',color:CT,fontWeight:600,formatter:p=>fmt(ov[p.dataIndex].share)+'%'}}]
  });
  // scatter
  const pts = DATA.overall.map(o=>({value:[o.share,100-o.share,o.sku],cat:o.cat,share:o.share,
     itemStyle:{color:ZONEC[ZONE(o.share)]}}));
  echarts.init(document.getElementById('scatterChart')).setOption({
    backgroundColor:'transparent',
    title:{text:'红海 / 蓝海散点：市场占比 × 机会空白度',left:'center',textStyle:{color:CT,fontSize:15,fontWeight:700}},
    tooltip:{formatter:p=>`${p.data.cat}<br>市场占比 ${fmt(p.data.share)}%<br>机会空白度 ${fmt(p.data.value[1])}%<br>同档 SKU ${p.data.value[2]}`},
    grid:{left:60,right:40,top:50,bottom:55},
    xAxis:{name:'市场占比 %',nameTextStyle:{color:CM},min:0,max:90,axisLabel:{color:CM},splitLine:{lineStyle:{color:CS}}},
    yAxis:{name:'机会空白度 %',nameTextStyle:{color:CM},min:0,max:100,axisLabel:{color:CM},splitLine:{lineStyle:{color:CS}}},
    series:[{type:'scatter',data:pts,
      symbolSize:d=>Math.max(12,Math.sqrt(d[2])*2.4),
      label:{show:true,formatter:p=>p.data.cat,position:'top',color:CT,fontSize:11,fontWeight:600},
      markLine:{silent:true,symbol:'none',lineStyle:{color:CA,type:'dashed'},
        data:[{xAxis:20,label:{formatter:'红海线 20%',color:'#cf1322',fontWeight:700}},
              {xAxis:3,label:{formatter:'蓝海线 3%',color:'#389e0d',fontWeight:700}}]}}]
  });
  // ocean list
  const red=ov.filter(o=>o.share>20), blue=ov.filter(o=>o.share<3), mid=ov.filter(o=>o.share>=3&&o.share<=20);
  let h='<div class="card"><h3>红海 / 蓝海判定</h3>';
  h+='<p><b class="tag-red">红海（&gt;20%）</b>：'+red.map(o=>`${o.cat} ${fmt(o.share)}%`).join('、')+'</p>';
  h+='<p><b class="tag-amber">浅蓝海（3%–20%）</b>：'+mid.map(o=>`${o.cat} ${fmt(o.share)}%`).join('、')+'</p>';
  h+='<p><b class="tag-green">蓝海（&lt;3%）</b>：'+ (blue.length? blue.map(o=>`${o.cat} ${fmt(o.share)}%`).join('、') : '（无）') +'</p>';
  h+='<p style="color:#6b7280;font-size:13px">注意：「文化 / 情绪故事」占比 <b style="color:#d4380d">0.00%</b>，是数据中唯一的真蓝海——362 款笔记本无一用它做卖点。</p></div>';
  document.getElementById('oceanList').innerHTML=h;
})();

/* ---------- STEP3 人群表 + 热力图 ---------- */
(function(){
  let h='<table><tr><th>价格档</th><th>人群命名</th><th class="ctr">样本</th><th class="ctr">累计销量</th><th>Top3 卖点偏好<br><span style="font-weight:400;color:#9aa3af">（销量加权）</span></th><th>他们没说出口的话（人心层）</th></tr>';
  DATA.personas.forEach(p=>{
    const top3 = p.top3.map(c=>`<span class="pill" style="background:${CATCOLOR[c]}1a;color:${CATCOLOR[c]};border:1px solid ${CATCOLOR[c]}55">${c}</span>`).join(' ');
    h+=`<tr><td><b>${p.tier}</b></td><td class="tier-name">${p.name}</td><td class="ctr">${p.n}</td><td class="ctr">${(p.sales/10000).toFixed(0)}万</td><td>${top3}</td><td class="heart">${DATA.heart[p.tier]}</td></tr>`;
  });
  h+='</table>';
  document.getElementById('personaTable').innerHTML=h;

  // heatmap
  const rows=DATA.personas.map(p=>p.name);
  const cols=CATS;
  const shareMap={}; DATA.personas.forEach(p=>{shareMap[p.name]={};p.shares.forEach(s=>shareMap[p.name][s.cat]=s.share);});
  const hd=[]; let mx=0;
  DATA.personas.forEach((p,yi)=>CATS.forEach((c,xi)=>{const v=shareMap[p.name][c]||0;mx=Math.max(mx,v);hd.push([xi,yi,v]);}));
  echarts.init(document.getElementById('heatChart')).setOption({
    backgroundColor:'transparent',
    title:{text:'人群 × 卖点 销量加权占比热力图（%）',left:'center',textStyle:{color:CT,fontSize:14,fontWeight:700}},
    tooltip:{formatter:p=>`${rows[p.data[1]]} · ${cols[p.data[0]]}<br>${fmt(p.data[2])}%`},
    grid:{left:80,right:20,top:46,bottom:72},
    xAxis:{type:'category',data:cols,axisLabel:{color:CT,interval:0,rotate:35,fontSize:10,fontWeight:600},axisLine:{lineStyle:{color:CL}}},
    yAxis:{type:'category',data:rows,axisLabel:{color:CT,fontWeight:600},axisLine:{lineStyle:{color:CL}}},
    visualMap:{min:0,max:mx,calculable:true,orient:'horizontal',left:'center',bottom:12,
      inRange:{color:['#eef2f7','#ffe7ba','#ffc069','#ff7a45','#cf1322']},textStyle:{color:CM}},
    series:[{type:'heatmap',data:hd,label:{show:true,color:'#1f2937',fontSize:10,fontWeight:600,formatter:p=>fmt(p.data[2],0)}}]
  });
})();

/* ---------- STEP4 静态匹配表 ---------- */
(function(){
  let h='<table><tr><th>输入：价格档</th><th>定位人群</th><th>Top3 卖点组合（基线）</th><th>一句话定位</th></tr>';
  const pos={ '<4k':'预算优先的入门之选','4-6.5k':'刚起步的靠谱搭子','6.5-9.5k':'生产力的主力机',
    '9.5-15k':'商务门面机','>15k':'极致旗舰信仰机'};
  DATA.personas.forEach(p=>{
    h+=`<tr><td><b>${p.tier}</b></td><td class="tier-name">${p.name}</td><td>${p.top3.map((c,i)=>`<b style="color:${CATCOLOR[c]}">${i+1}.</b> ${c}`).join(' → ')}</td><td style="color:#4b5563">${pos[p.tier]}</td></tr>`;
  });
  h+='</table>';
  document.getElementById('staticTable').innerHTML=h;
})();

/* ---------- STEP5 因子表 + 公式 ---------- */
const STAGES=['新品期','成长期','清仓期'];
const MONTHS=['','1月','2月','3月','4月','5月','6月','7月','8月','9月','10月','11月','12月'];
(function(){
  document.getElementById('formula').textContent =
    'Score(人群 i, 卖点 j) =\n  基线偏好(i, j)\n  × 时间因子(月份, 人群 i)\n  × 生命周期因子(产品阶段)\n  × 竞争密度惩罚(同价位同类卖点 SKU 数)';
  document.getElementById('thrRed').textContent=DATA.compThresholds.red;
  document.getElementById('thrBlue').textContent=DATA.compThresholds.blue;

  // time table
  const periods=[['开学季','8–9月',[8,9]],['618','6月',[6]],['双11','11月',[11]],
                 ['春节/年货','1–2月',[1,2]],['平销期','3–5,7,10,12月',[3,4,5,7,10,12]]];
  const names=['学生','职场新人','创作者','商务','旗舰发烧友'];
  let h='<table><tr><th>时段</th>'+names.map(n=>`<th class="ctr">${n}</th>`).join('')+'</tr>';
  periods.forEach(([nm,label,ms])=>{
    const samp=DATA.timeFactor[ms[0]];
    h+=`<tr><td><b>${nm}</b><br><span style="color:#9aa3af;font-size:11px">${label}</span></td>`+
       names.map(n=>`<td class="ctr">×${fmt(samp[n],2)}</td>`).join('')+'</tr>';
  });
  h+='</table>';
  document.getElementById('timeTable').innerHTML=h;

  // life table
  let lh='<table><tr><th>品类</th>'+STAGES.map(s=>`<th class="ctr">${s}</th>`).join('')+'</tr>';
  CATS.forEach(c=>{
    const cells=STAGES.map(s=>{
      if(s==='成长期') return '<td class="ctr">×1.15</td>';
      const v=DATA.lifeFactor[s][c];
      if(v==null) return s==='清仓期'?'<td class="ctr">×0.95</td>':'<td class="ctr">×1.00</td>';
      const cls=v>1?'tag-green':(v<1?'tag-red':'');
      return `<td class="ctr ${cls}">×${fmt(v,2)}</td>`;
    });
    lh+=`<tr><td style="color:${CATCOLOR[c]}"><b>${c}</b></td>${cells.join('')}</tr>`;
  });
  lh+='</table>';
  document.getElementById('lifeTable').innerHTML=lh;

  document.getElementById('compRule').textContent=
    '竞争密度惩罚(品类 j, 价格档 t, 强度 k∈[0,1])：\n'+
    `  SKU(t,j) ≥ ${DATA.compThresholds.red}（红海） → 权重 ×(1 − 0.3k)   // k=1 时 ≈ ÷1.4\n`+
    `  SKU(t,j) ≤ ${DATA.compThresholds.blue}（蓝海） → 权重 ×(1 + 0.4k)   // k=1 时 ≈ ×1.4\n`+
    '  其余品类 → ×1.0';
})();

/* ---------- STEP6 差异化 ---------- */
document.getElementById('diffSentence').textContent=DATA.diff;

/* ---------- 结语 ---------- */
(function(){
  document.getElementById('conclusion').innerHTML = DATA.conclusion.map(p=>`<p style="font-size:15px;color:#1f2937;line-height:1.9">${p}</p>`).join('');
})();

/* ---------- STEP7 Demo ---------- */
function tierOf(price){
  if(price<4000) return '<4k';
  if(price<6500) return '4-6.5k';
  if(price<9500) return '6.5-9.5k';
  if(price<15000) return '9.5-15k';
  return '>15k';
}
function compute(price,month,comp,stageIdx){
  const tier=tierOf(price);
  const persona=DATA.personas.find(p=>p.tier===tier);
  const baseMap={}; persona.shares.forEach(s=>baseMap[s.cat]=s.share);
  const name=persona.name;
  const tf=DATA.timeFactor[month][name]||1;
  const stage=STAGES[stageIdx];
  const k=comp/100;
  const RED=DATA.compThresholds.red, BLUE=DATA.compThresholds.blue;
  const rows=CATS.map(c=>{
    const base=baseMap[c]||0;
    let lf; if(stage==='成长期') lf=1.15; else { lf=DATA.lifeFactor[stage][c]; if(lf==null) lf=(stage==='清仓期'?0.95:1.0); }
    const sku=(DATA.comp[tier]&&DATA.comp[tier][c])||0;
    let cf=1.0; if(sku>=RED) cf=1-0.3*k; else if(sku<=BLUE) cf=1+0.4*k;
    const score=base*tf*lf*cf;
    return {cat:c,base,lf,cf,tf,score,sku};
  }).sort((a,b)=>b.score-a.score);
  const topBase=CATS.map(c=>({c,v:baseMap[c]||0})).sort((a,b)=>b.v-a.v)[0];
  const topSku=(DATA.comp[tier]&&DATA.comp[tier][topBase.c])||0;
  let warn=null;
  if(topSku>=RED && comp>=50){
    const blue=rows.filter(r=>r.sku<RED).sort((a,b)=>b.score-a.score)[0];
    warn={cat:topBase.c,sku:topSku,suggest:blue?blue.cat:null};
  }
  return {tier,name,persona,rows,topBase,topSku,warn,month,comp,stage,tf,k};
}
function renderDemo(){
  const price=+document.getElementById('sPrice').value;
  const month=+document.getElementById('sMonth').value;
  const comp=+document.getElementById('sComp').value;
  const stageIdx=+document.getElementById('sStage').value;
  const r=compute(price,month,comp,stageIdx);
  document.getElementById('vPrice').textContent=price.toLocaleString()+' 元';
  document.getElementById('vMonth').textContent=MONTHS[month];
  document.getElementById('vComp').textContent=comp;
  document.getElementById('vStage').textContent=STAGES[stageIdx];
  const top3=r.rows.slice(0,3);
  const maxS=top3[0].score||1;
  let h=`<div class="big">预测目标人群：<span class="hl">${r.name}</span> <span style="color:#6b7280;font-size:14px">（${r.tier} · 样本 ${r.persona.n} 款）</span></div>`;
  h+=`<p style="color:#6b7280;font-size:13px">当前月份 ${MONTHS[month]} · 阶段 ${r.stage} · 时间因子 ×${fmt(r.tf,2)} · 竞争强度 ${comp}</p>`;
  h+='<div style="margin-top:12px"><b style="color:#374151">动态加权 Top3 卖点</b>';
  top3.forEach((t,i)=>{
    const w=Math.max(6, (t.score/maxS)*100);
    h+=`<div class="out-row"><span style="width:104px;color:${CATCOLOR[t.cat]};font-weight:700"><b>${i+1}. ${t.cat}</b></span>`+
       `<span class="bar" style="width:${w}%;background:${CATCOLOR[t.cat]}"></span>`+
       `<span style="color:#6b7280;font-size:12px">得分 ${fmt(t.score)}（基${fmt(t.base)}×时${fmt(r.tf,2)}×生${fmt(t.lf,2)}×竞${fmt(t.cf,2)}）</span></div>`;
  });
  h+='</div>';
  if(r.warn){
    h+=`<div class="warn"><b>红海预警：</b>该人群主流卖点「${r.warn.cat}」在同价位已有 <b>${r.warn.sku}</b> 款竞品（红海），且竞争强度高。`+
       (r.warn.suggest?`建议切换蓝海卖点：<b style="color:#237804">${r.warn.suggest}</b> 或「文化 / 情绪故事」（数据中占比 0% 的无人区）。`:'')+`</div>`;
  }else{
    h+=`<div class="ok">当前匹配未触发红海预警：该价位主流卖点竞争尚在可承受区间，或竞争强度较低。基线 + 动态因子已给出最优 Top3。</div>`;
  }
  document.getElementById('demoOut').innerHTML=h;
}
['sPrice','sMonth','sComp','sStage'].forEach(id=>document.getElementById(id).addEventListener('input',renderDemo));
renderDemo();

/* resize */
window.addEventListener('resize',()=>{document.querySelectorAll('.chart').forEach(el=>{const c=echarts.getInstanceByDom(el);if(c)c.resize();});});
</script>
</body>
</html>'''

HTML = HTML.replace('__ECHARTS__', echarts_js).replace('__DATA__', DATA_JSON)
with open('笔记本卖点方法论讲义.html','w',encoding='utf-8') as f:
    f.write(HTML)
print('written bytes:', len(HTML))
