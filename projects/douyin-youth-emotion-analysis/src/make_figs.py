# -*- coding: utf-8 -*-
"""生成 PPT 尺寸（1280×720）图表 SVG，图01–图15"""
import os
W, H = 1280, 720
OUT = '.图表'
os.makedirs(OUT, exist_ok=True)
FONT = "'PingFang SC','Microsoft YaHei','Hiragino Sans GB',sans-serif"

C = {'blue':'#4C6EF5','green':'#12B886','amber':'#F59F00','red':'#FA5252',
     'purple':'#7950F2','pink':'#E64980','gray':'#adb5bd','dark':'#1a1d24',
     'mid':'#5a6170','light':'#f2f3f6','line':'#e6e8ec','warm':'#F76707',
     'teal':'#0F6E56','navy':'#185FA5'}

def head(title, sub=''):
    s = f'<text x="60" y="62" font-family="{FONT}" font-size="27" font-weight="700" fill="{C["dark"]}">{title}</text>'
    if sub:
        s += f'<text x="60" y="92" font-family="{FONT}" font-size="15" fill="{C["mid"]}">{sub}</text>'
    return s

def foot(note='数据来源：抖音「年轻人情绪」采集 2,256 条视频 / 84,429 条评论（快照 2026-10-15）'):
    return (f'<line x1="60" y1="662" x2="1220" y2="662" stroke="{C["line"]}" stroke-width="1"/>'
            f'<text x="60" y="688" font-family="{FONT}" font-size="13" fill="#8b929f">{note}</text>')

def svg(body, name, title, sub=''):
    s = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>'
         + head(title, sub) + body + foot() + '</svg>')
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(s)
    print('ok', name)

def hbar(rows, x0=260, y0=150, bw=760, bh=42, gap=14, fmt='{v}', color=None, note_col=None):
    """rows: [(label, value, [color, note])]"""
    mx = max(r[1] for r in rows)
    s = ''
    for i, r in enumerate(rows):
        lab, val = r[0], r[1]
        col = r[2] if len(r) > 2 and r[2] else (color or C['blue'])
        note = r[3] if len(r) > 3 else ''
        y = y0 + i * (bh + gap)
        w = max(2, val / mx * bw)
        s += (f'<text x="{x0-16}" y="{y+bh/2+5}" text-anchor="end" font-family="{FONT}" font-size="17" fill="{C["dark"]}">{lab}</text>'
              f'<rect x="{x0}" y="{y}" width="{bw}" height="{bh}" rx="4" fill="{C["light"]}"/>'
              f'<rect x="{x0}" y="{y}" width="{w:.1f}" height="{bh}" rx="4" fill="{col}"/>'
              f'<text x="{x0+w+12}" y="{y+bh/2+6}" font-family="{FONT}" font-size="17" font-weight="700" fill="{C["dark"]}">{fmt.format(v=val)}</text>')
        if note:
            s += f'<text x="{x0+bw+150}" y="{y+bh/2+5}" font-family="{FONT}" font-size="14" fill="{C["mid"]}">{note}</text>'
    return s

# ---------- 图01 TOP6 综合热度 ----------
rows = [('抑郁低落',16.30,C['blue'],'15,915 评 / 280 视'),
        ('治愈向上',9.48,C['green'],'7,117 评 / 250 视'),
        ('学业职场',7.94,C['amber'],'4,806 评 / 256 视'),
        ('焦虑',6.34,C['red'],'4,480 评 / 178 视'),
        ('压力疲惫',5.20,C['purple'],'3,049 评 / 172 视'),
        ('婚恋家庭',5.02,C['pink'],'3,492 评 / 145 视')]
b = hbar(rows, fmt='{v}', bh=46, gap=16) + \
    f'<text x="1040" y="150" font-family="{FONT}" font-size="14" fill="{C["mid"]}">评论数 / 视频数</text>'
svg(b, 'fig01_情绪综合热度TOP6.svg', '图01 · 情绪综合热度 TOP6', '综合热度 = 视频占比×40% + 评论占比×60%（评论侧「未分类」已剔除）')

# ---------- 图02 次情绪构成对比 ----------
def group_bars(datasets, y0=160, x0=300, bw=700, rowh=76, n=3):
    s = ''
    colors = [C['red'], C['purple'], C['green']]
    for gi, (gname, items) in enumerate(datasets):
        y = y0 + gi * rowh * (n + 0.55)
        s += f'<text x="{x0-16}" y="{y+22}" text-anchor="end" font-family="{FONT}" font-size="19" font-weight="700" fill="{C["dark"]}">{gname}</text>'
        mx = max(v for _, v in items)
        for i, (lab, val) in enumerate(items):
            yy = y + i * 26
            w = max(2, val / mx * bw)
            s += (f'<text x="{x0-16}" y="{yy+16}" text-anchor="end" font-family="{FONT}" font-size="14.5" fill="{C["mid"]}">{lab}</text>'
                  f'<rect x="{x0}" y="{yy+3}" width="{bw}" height="17" rx="3" fill="{C["light"]}"/>'
                  f'<rect x="{x0}" y="{yy+3}" width="{w:.1f}" height="17" rx="3" fill="{colors[i%3]}"/>'
                  f'<text x="{x0+w+10}" y="{yy+16}" font-family="{FONT}" font-size="15" font-weight="700" fill="{C["dark"]}">{val}%</text>')
    return s
ds = [('焦虑', [('内耗',20.2),('抑郁低落',16.3),('治愈向上',8.4)]),
      ('抑郁低落', [('治愈向上',12.9),('孤独疏离',6.1),('愤怒破防',4.6)])]
svg(group_bars(ds), 'fig02_次情绪构成对比.svg', '图02 · 两类情绪的次情绪构成', '2,256 条视频中 901 条（39.9%）带次情绪')

# ---------- 图03 供给量 × 传播效率散点 ----------
pts = [('孤独疏离',105,379992,22968,C['red']),('治愈向上',250,358659,12424,C['green']),
       ('抑郁低落',280,303641,9307,C['blue']),('内耗',149,273967,8473,C['purple']),
       ('自我成长',206,232920,5959,C['teal']),('迷茫无意义',65,233480,5858,C['gray']),
       ('焦虑',178,192022,6182,C['amber']),('学业职场',256,173011,8747,C['amber']),
       ('婚恋家庭',145,155531,12270,C['pink']),('压力疲惫',172,149780,6629,C['navy']),
       ('躺平摆烂',150,103285,6602,C['gray']),('愤怒破防',64,120514,7132,C['gray']),
       ('经济焦虑',104,92269,5919,C['gray'])]
x0,y0,pw,ph = 130,140,1020,470
xs = [p[1] for p in pts]; ys = [p[2] for p in pts]
xmin,xmax,ymin,ymax = 0,300,0,400000
def px(v): return x0 + (v-xmin)/(xmax-xmin)*pw
def py(v): return y0+ph - (v-ymin)/(ymax-ymin)*ph
s = f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafbfc" stroke="{C["line"]}"/>'
for gy in range(0,400001,100000):
    s += f'<line x1="{x0}" y1="{py(gy)}" x2="{x0+pw}" y2="{py(gy)}" stroke="{C["line"]}"/><text x="{x0-10}" y="{py(gy)+4}" text-anchor="end" font-family="{FONT}" font-size="12.5" fill="{C["mid"]}">{gy//1000}千</text>'
for gx in range(0,301,50):
    s += f'<line x1="{px(gx)}" y1="{y0}" x2="{px(gx)}" y2="{y0+ph}" stroke="{C["line"]}"/>'
for name,xv,yv,rv,col in pts:
    r = 7 + rv/22968*13
    s += (f'<circle cx="{px(xv):.1f}" cy="{py(yv):.1f}" r="{r:.1f}" fill="{col}" opacity="0.75"/>'
          f'<text x="{px(xv):.1f}" y="{py(yv)-r-6:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{col}">{name}</text>')
s += (f'<text x="{x0+pw/2}" y="{y0+ph+34}" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{C["mid"]}">内容供给量（视频条数）</text>'
      f'<text x="52" y="{y0+ph/2}" transform="rotate(-90 52 {y0+ph/2})" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{C["mid"]}">平均点赞</text>'
      f'<text x="{x0+16}" y="{y0+26}" font-family="{FONT}" font-size="13" fill="{C["mid"]}">气泡大小 = 平均评论数</text>')
svg(s, 'fig03_供给量与传播效率.svg', '图03 · 供给量 × 传播效率', '左上象限：内容少但单位传播力高')

# ---------- 图04 成因八类 ----------
rows = [('未来不确定',10.7,C['warm'],'不知道 3,072 / 怎么办 1,510'),
        ('人际社交',9.6,C['warm'],'朋友 3,880 / 一个人 2,987'),
        ('婚恋家庭',7.4,C['warm'],'结婚 1,612 / 父母 1,397'),
        ('工作职场',6.8,C['warm'],'上班 2,142 / 工资 1,105'),
        ('身心健康',4.2,C['warm'],'身体 836 / 睡不着 599'),
        ('学业考试',3.2,C['amber'],'毕业 1,323 / 实习 479'),
        ('经济压力',2.5,C['gray'],'没钱 570'),
        ('比较与自我要求',2.2,C['gray'],'比较 588 / 期待 452')]
svg(hbar(rows, x0=230, bh=44, gap=13, fmt='{v}%'), 'fig04_成因八类.svg', '图04 · 成因分布（评论侧命中占比）', 'n = 84,429 条评论；右侧为代表词')

# ---------- 图05 TOP6 成因结构 ----------
data = [('抑郁低落',[('未来不确定',13.1),('人际社交',12.1),('婚恋家庭',6.1)]),
        ('治愈向上',[('未来不确定',9.9),('人际社交',9.6),('婚恋家庭',8.5)]),
        ('学业职场',[('学业考试',35.7),('工作职场',29.1),('未来不确定',15.2)]),
        ('焦虑',[('未来不确定',22.8),('身心健康',20.4),('人际社交',11.2)]),
        ('压力疲惫',[('工作职场',36.6),('身心健康',21.6),('人际社交',9.0)]),
        ('婚恋家庭',[('婚恋家庭',76.4),('人际社交',19.2),('未来不确定',12.1)])]
s = ''
y = 155
for gname, items in data:
    s += f'<text x="250" y="{y+20}" text-anchor="end" font-family="{FONT}" font-size="18" font-weight="700" fill="{C["dark"]}">{gname}</text>'
    mx = 40
    for i,(lab,val) in enumerate(items):
        yy = y + i*24
        w = val/mx*700
        col = [C['navy'],C['warm'],C['gray']][i]
        s += (f'<text x="250" y="{yy+15}" text-anchor="end" font-family="{FONT}" font-size="13.5" fill="{C["mid"]}" transform="translate(-140,0)">{lab}</text>'
              f'<rect x="266" y="{yy+3}" width="700" height="16" rx="3" fill="{C["light"]}"/>'
              f'<rect x="266" y="{yy+3}" width="{w:.1f}" height="16" rx="3" fill="{col}"/>'
              f'<text x="{266+w+10}" y="{yy+15}" font-family="{FONT}" font-size="14" font-weight="700" fill="{C["dark"]}">{val}%</text>')
    y += 88
svg(s, 'fig05_TOP6成因结构.svg', '图05 · TOP6 情绪的前三成因', '每行为一类情绪，条形长度 = 该类评论中命中该成因的比例')

# ---------- 图06 应对结构差额 ----------
rows = [('寻求支持',13.2,C['warm']),('行动自救',5.1,C['warm']),('关系与情绪价值',4.7,C['warm']),
        ('认知重构/和解',4.2,C['warm']),('情绪宣泄/表达',1.0,C['amber']),
        ('内容消费疗愈',-8.6,C['gray']),('心态/哲学化',-19.5,C['gray'])]
mx = 20
s = f'<line x1="700" y1="140" x2="700" y2="620" stroke="#c4c8d0" stroke-dasharray="4 4"/>'
s += f'<text x="700" y="132" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{C["mid"]}">0</text>'
s += f'<text x="430" y="132" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{C["mid"]}">← 评论侧需求更高</text>'
s += f'<text x="980" y="132" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{C["mid"]}">内容侧供给更高 →</text>'
y = 158
for lab,val,col in rows:
    w = abs(val)/mx*330
    if val >= 0:
        x = 700; xp = 700+w+12; anc = 'start'
    else:
        x = 700-w; xp = 700-w-12; anc = 'end'
    s += (f'<text x="680" y="{y+22}" text-anchor="end" font-family="{FONT}" font-size="16" fill="{C["dark"]}">{lab}</text>'
          f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="30" rx="4" fill="{col}"/>'
          f'<text x="{xp:.1f}" y="{y+21}" text-anchor="{anc}" font-family="{FONT}" font-size="16" font-weight="700" fill="{C["dark"]}">{val:+.1f}pp</text>')
    y += 62
svg(s, 'fig06_应对结构差额.svg', '图06 · 内容侧供给与评论侧需求的结构差', '两侧各自归一化后相减；差值 = 评论侧占比 − 内容侧占比')

# ---------- 图07 行动 vs 陪伴 ----------
d = [('学业职场',15.6,2.7),('压力疲惫',13.4,3.9),('焦虑',9.0,4.8),
     ('治愈向上',7.1,5.4),('婚恋家庭',5.4,4.0),('抑郁低落',5.3,6.2)]
s = (f'<rect x="700" y="150" width="6" height="480" fill="#c4c8d0"/>'
     f'<text x="640" y="140" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="700" fill="{C["warm"]}">← 行动自救</text>'
     f'<text x="770" y="140" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="700" fill="{C["teal"]}">寻求支持 →</text>')
y = 168
mx = 16
for name,a,b_ in d:
    wa, wb = a/mx*330, b_/mx*330
    s += (f'<text x="700" y="{y+4}" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="700" fill="{C["dark"]}">{name}</text>'
          f'<rect x="{700-wa:.1f}" y="{y+12}" width="{wa:.1f}" height="26" rx="4" fill="{C["warm"]}"/>'
          f'<text x="{700-wa-12:.1f}" y="{y+30}" text-anchor="end" font-family="{FONT}" font-size="15" font-weight="700" fill="{C["dark"]}">{a}%</text>'
          f'<rect x="706" y="{y+12}" width="{wb:.1f}" height="26" rx="4" fill="{C["teal"]}"/>'
          f'<text x="{706+wb+12:.1f}" y="{y+30}" font-family="{FONT}" font-size="15" font-weight="700" fill="{C["dark"]}">{b_}%</text>')
    y += 78
svg(s, 'fig07_行动与陪伴取向.svg', '图07 · 六类情绪的行动取向 vs 陪伴取向', '学业职场行动取向最高（15.6%）而陪伴取向最低（2.7%）；抑郁低落相反')

# ---------- 图08 日型与星期 ----------
def vbar(rows, x0, y0, pw, ph, col, title):
    mx = max(v for _,v in rows); mn = min(v for _,v in rows)
    top, bot = 0, -42
    s = f'<text x="{x0+pw/2}" y="{y0-14}" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="700" fill="{C["dark"]}">{title}</text>'
    n = len(rows); gw = pw/n
    for i,(lab,v) in enumerate(rows):
        hh = (v-bot)/(top-bot)*ph
        x = x0 + i*gw + gw*0.16
        w = gw*0.68
        y = y0+ph-hh
        s += (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{hh:.1f}" rx="3" fill="{col}"/>'
              f'<text x="{x+w/2:.1f}" y="{y-8:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{C["dark"]}">{v}</text>'
              f'<text x="{x+w/2:.1f}" y="{y0+ph+20:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{C["mid"]}">{lab}</text>')
    s += f'<line x1="{x0}" y1="{y0+ph}" x2="{x0+pw}" y2="{y0+ph}" stroke="#c4c8d0"/>'
    return s
a = [('节后一周',-39.5),('周末',-37.8),('工作日',-37.5),('节假日',-37.5),('节前一周',-36.5)]
b2 = [('周一',-37.0),('周六',-37.2),('周四',-37.4),('周五',-37.7),('周日',-38.0),('周三',-38.3),('周二',-38.6)]
s = vbar(a, 90, 200, 520, 400, C['navy'], '日型') + vbar(b2, 690, 200, 500, 400, C['teal'], '星期')
s += (f'<line x1="90" y1="{200+400-( -37.7-(-42))/42*400:.1f}" x2="610" y2="{200+400-(-37.7-(-42))/42*400:.1f}" stroke="{C["red"]}" stroke-dasharray="5 4"/>'
      f'<text x="614" y="{200+400-(-37.7-(-42))/42*400+4:.1f}" font-family="{FONT}" font-size="12.5" fill="{C["red"]}">全国 −37.7</text>')
svg(s, 'fig08_日型与星期.svg', '图08 · 情绪净指数：日型与星期', '日型极差 3.0 个百分点，星期极差 1.6 个百分点')

# ---------- 图09 假期构成差值热图 ----------
fest = ['春节','国庆','国庆中秋','五一','中秋','端午','清明']
cats = ['婚恋家庭','抑郁低落','孤独疏离','焦虑','学业职场','经济焦虑','治愈向上']
vals = {'春节':[4.2,0.3,-0.9,0.1,-1.6,-0.5,0.7],'国庆':[-0.2,0.6,-0.9,0.3,-1.1,-0.4,-0.7],
        '国庆中秋':[-1.2,2.2,0.1,1.2,-1.3,-2.0,1.0],'五一':[2.6,-0.9,-1.5,-1.7,-2.5,1.2,4.9],
        '中秋':[2.0,-0.3,-0.5,0.9,-0.1,-1.1,-0.2],'端午':[0.1,-3.5,1.6,4.1,-2.2,-2.0,1.4],
        '清明':[3.5,-2.5,-0.3,0.1,-0.4,1.9,1.6]}
def hcol(v):
    if v >= 3: return '#c92a2a'
    if v >= 1: return '#e8590c'
    if v > 0: return '#f0a07a'
    if v == 0: return '#f2f3f6'
    if v > -2: return '#a8c8e8'
    if v > -3: return '#378ADD'
    return '#185FA5'
x0, y0, cw, ch = 300, 160, 124, 62
s = ''
for j,c in enumerate(cats):
    s += f'<text x="{x0+j*cw+cw/2}" y="{y0-12}" text-anchor="middle" font-family="{FONT}" font-size="13.5" fill="{C["mid"]}">{c}</text>'
for i,f in enumerate(fest):
    y = y0 + i*ch
    s += f'<text x="{x0-14}" y="{y+ch/2+5}" text-anchor="end" font-family="{FONT}" font-size="15" font-weight="700" fill="{C["dark"]}">{f}</text>'
    for j,c in enumerate(cats):
        v = vals[f][j]
        s += (f'<rect x="{x0+j*cw}" y="{y}" width="{cw-4}" height="{ch-6}" rx="4" fill="{hcol(v)}"/>'
              f'<text x="{x0+j*cw+(cw-4)/2}" y="{y+ch/2+2}" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{"#fff" if abs(v)>=1 else C["dark"]}">{v:+.1f}</text>')
s += (f'<text x="{x0}" y="{y0+7*ch+34}" font-family="{FONT}" font-size="13" fill="{C["mid"]}">■ 暖色 = 高于工作日基准　■ 冷色 = 低于工作日基准（单位：百分点）</text>'
      f'<text x="{x0+300}" y="{y0+7*ch+34}" font-family="{FONT}" font-size="13" fill="{C["mid"]}">仅列样本 ≥300 的假期</text>')
svg(s, 'fig09_假期情绪构成差值.svg', '图09 · 七类假期的情绪构成差值', '相对工作日基准的百分点差')

# ---------- 图10 24h 双线 ----------
wd = [51.8,52.6,57.1,55.8,55.5,57.7,52.5,49.9,48.0,49.4,46.3,43.8,44.8,44.2,42.3,46.7,44.8,43.9,44.1,44.9,48.2,48.1,48.4,51.6]
hd = [55.1,54.9,57.1,56.1,60.8,50.0,62.7,48.4,43.8,44.0,42.2,43.1,47.1,40.1,45.5,43.1,46.2,47.0,44.8,46.9,45.8,52.6,48.7,50.8]
x0,y0,pw,ph = 110,150,1060,440
lo,hi = 40,64
def py2(v): return y0+ph-(v-lo)/(hi-lo)*ph
def px2(i): return x0+i*(pw/23)
s = f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafbfc" stroke="{C["line"]}"/>'
for g in range(lo,hi+1,4):
    s += f'<line x1="{x0}" y1="{py2(g)}" x2="{x0+pw}" y2="{py2(g)}" stroke="{C["line"]}"/><text x="{x0-10}" y="{py2(g)+4}" text-anchor="end" font-family="{FONT}" font-size="12.5" fill="{C["mid"]}">{g}%</text>'
for i in range(0,24,2):
    s += f'<text x="{px2(i):.1f}" y="{y0+ph+22}" text-anchor="middle" font-family="{FONT}" font-size="12.5" fill="{C["mid"]}">{i}</text>'
for arr,col,nm in [(wd,C['navy'],'工作日'),(hd,C['warm'],'法定节假日')]:
    pts = ' '.join(f'{px2(i):.1f},{py2(v):.1f}' for i,v in enumerate(arr))
    s += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3"/>'
    for i,v in enumerate(arr):
        s += f'<circle cx="{px2(i):.1f}" cy="{py2(v):.1f}" r="3.4" fill="{col}"/>'
s += (f'<rect x="820" y="{y0+8}" width="16" height="4" fill="{C["navy"]}"/><text x="844" y="{y0+16}" font-family="{FONT}" font-size="14" fill="{C["dark"]}">工作日 (n=38,700)</text>'
      f'<rect x="820" y="{y0+34}" width="16" height="4" fill="{C["warm"]}"/><text x="844" y="{y0+42}" font-family="{FONT}" font-size="14" fill="{C["dark"]}">法定节假日 (n=9,056)</text>')
mx_i = wd.index(max(wd)); mh_i = hd.index(max(hd))
s += (f'<text x="{px2(mx_i):.1f}" y="{py2(wd[mx_i])-14:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{C["navy"]}">05 时 {wd[mx_i]}</text>'
      f'<text x="{px2(mh_i):.1f}" y="{py2(hd[mh_i])-14:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{C["warm"]}">06 时 {hd[mh_i]}</text>')
svg(s, 'fig10_24小时双线.svg', '图10 · 24 小时负向占比：工作日 vs 法定节假日', '两线白天几乎重合，差异集中在清晨')

# ---------- 图11 省际净指数 ----------
prov = [('江苏',-40.9),('浙江',-40.5),('广西',-40.1),('广东',-39.6),('湖北',-39.2),('重庆',-38.8),
        ('河北',-38.8),('安徽',-38.6),('贵州',-38.5),('河南',-38.3),('山东',-37.4),('北京',-37.0),
        ('四川',-37.0),('湖南',-37.0),('云南',-36.5),('福建',-36.0),('陕西',-35.6),('辽宁',-35.4),
        ('江西',-35.0),('上海',-34.0)]
rows = [(p,v,C['red'] if v<-38 else (C['gray'] if v>-36 else '#85B7EB')) for p,v in prov]
s = hbar(rows, x0=150, y0=140, bw=560, bh=25, gap=5, fmt='{v}')
s += f'<line x1="{150+560/ (40.9/40.9) }" y1="0" x2="0" y2="0" stroke="none"/>'
bx = 150 + (37.7/40.9)*560
s += (f'<line x1="{bx:.1f}" y1="132" x2="{bx:.1f}" y2="640" stroke="{C["red"]}" stroke-dasharray="5 4"/>'
      f'<text x="{bx+8:.1f}" y="150" font-family="{FONT}" font-size="13" font-weight="700" fill="{C["red"]}">全国 −37.7</text>'
      f'<text x="760" y="170" font-family="{FONT}" font-size="14" fill="{C["mid"]}">极差 6.9 个百分点</text>'
      f'<text x="760" y="196" font-family="{FONT}" font-size="14" fill="{C["mid"]}">（−40.9 江苏 ~ −34.0 上海）</text>'
      f'<text x="760" y="236" font-family="{FONT}" font-size="13" fill="{C["mid"]}">IP 属地反映评论者所在地，</text>'
      f'<text x="760" y="256" font-family="{FONT}" font-size="13" fill="{C["mid"]}">非人口结构，仅作分布参考</text>')
svg(s, 'fig11_省际净指数.svg', '图11 · 省际情绪净指数（TOP20 省）', '各省样本 1,788–11,430 条')

# ---------- 图12 作者集中度 ----------
steps = [('前 10 位',14.9),('前 20 位',23.6),('前 50 位',36.3),('前 100 位',49.3)]
s = ''
x0,y0,bw = 200,180,760
for i,(lab,v) in enumerate(steps):
    y = y0+i*76
    s += (f'<text x="{x0-16}" y="{y+30}" text-anchor="end" font-family="{FONT}" font-size="18" fill="{C["dark"]}">{lab}</text>'
          f'<rect x="{x0}" y="{y}" width="{bw}" height="40" rx="4" fill="{C["light"]}"/>'
          f'<rect x="{x0}" y="{y}" width="{v/100*bw:.1f}" height="40" rx="4" fill="{C["navy"]}"/>'
          f'<text x="{x0+v/100*bw+14:.1f}" y="{y+27}" font-family="{FONT}" font-size="19" font-weight="700" fill="{C["dark"]}">{v}%</text>')
s += (f'<text x="200" y="520" font-family="{FONT}" font-size="20" font-weight="700" fill="{C["dark"]}">1,853 位作者</text>'
      f'<text x="380" y="520" font-family="{FONT}" font-size="16" fill="{C["mid"]}">产出 2,256 条视频</text>'
      f'<text x="200" y="558" font-family="{FONT}" font-size="20" font-weight="700" fill="{C["warm"]}">1,645 位（88.8%）</text>'
      f'<text x="410" y="558" font-family="{FONT}" font-size="16" fill="{C["mid"]}">在本样本中仅有一条视频</text>'
      f'<text x="200" y="596" font-family="{FONT}" font-size="20" font-weight="700" fill="{C["dark"]}">5.4% 的作者</text>'
      f'<text x="360" y="596" font-family="{FONT}" font-size="16" fill="{C["mid"]}">贡献了近一半的总互动</text>')
svg(s, 'fig12_作者集中度.svg', '图12 · 作者集中度', '前 N 位作者占总互动的比例')

# ---------- 图13 时长分组 ----------
dur = [('≤15s',547755,370587),('16–30s',510793,326200),('31–60s',511552,317815),
       ('61–120s',350303,225331),('121–300s',288243,184002),('>300s',263135,158777)]
x0,y0,pw,ph,n = 150,170,1000,400,6
mx = 600000
gw = pw/n
s = f'<line x1="{x0}" y1="{y0+ph}" x2="{x0+pw}" y2="{y0+ph}" stroke="#c4c8d0"/>'
for i,(lab,a,b_) in enumerate(dur):
    ha, hb = a/mx*ph, b_/mx*ph
    xa = x0+i*gw+gw*0.10; wa = gw*0.38
    xb = x0+i*gw+gw*0.52
    s += (f'<rect x="{xa:.1f}" y="{y0+ph-ha:.1f}" width="{wa:.1f}" height="{ha:.1f}" rx="3" fill="{C["navy"]}"/>'
          f'<text x="{xa+wa/2:.1f}" y="{y0+ph-ha-8:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{C["navy"]}">{a/10000:.1f}万</text>'
          f'<rect x="{xb:.1f}" y="{y0+ph-hb:.1f}" width="{wa:.1f}" height="{hb:.1f}" rx="3" fill="#85B7EB"/>'
          f'<text x="{xb+wa/2:.1f}" y="{y0+ph-hb-8:.1f}" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{C["mid"]}">{b_/10000:.1f}万</text>'
          f'<text x="{x0+i*gw+gw/2:.1f}" y="{y0+ph+24:.1f}" text-anchor="middle" font-family="{FONT}" font-size="15" fill="{C["dark"]}">{lab}</text>')
s += (f'<rect x="900" y="{y0}" width="16" height="14" fill="{C["navy"]}"/><text x="924" y="{y0+12}" font-family="{FONT}" font-size="14" fill="{C["dark"]}">平均互动</text>'
      f'<rect x="900" y="{y0+26}" width="16" height="14" fill="#85B7EB"/><text x="924" y="{y0+38}" font-family="{FONT}" font-size="14" fill="{C["dark"]}">平均点赞</text>'
      f'<text x="150" y="{y0-14}" font-family="{FONT}" font-size="15" fill="{C["mid"]}">≤15 秒组平均互动为 &gt;300 秒组的 2.1 倍</text>')
svg(s, 'fig13_时长与传播效率.svg', '图13 · 视频时长 × 传播效率', '平均互动 = 点赞 + 评论 + 收藏 + 分享')

# ---------- 图14 三率对比 ----------
rate = [('婚恋家庭',7.89,11.04,80.24),('压力疲惫',4.43,9.58,79.18),('焦虑',3.22,17.89,29.50),
        ('内耗',3.09,19.91,26.41),('自我成长',2.56,23.67,22.89),('抑郁低落',3.07,13.58,20.49)]
s = ''
y0 = 160
grp = [('评论率',3.98,0),('收藏率',14.29,1),('分享率',37.73,2)]
for name,c,f,sh in rate:
    y = y0 + rate.index((name,c,f,sh))*86
    s += f'<text x="250" y="{y+40}" text-anchor="end" font-family="{FONT}" font-size="17" font-weight="700" fill="{C["dark"]}">{name}</text>'
    for gname,base,idx in grp:
        v = [c,f,sh][idx]
        col = [C['warm'],C['teal'],C['navy']][idx]
        yy = y + idx*26
        mx = {'评论率':8,'收藏率':25,'分享率':85}[gname]
        w = v/mx*380
        bx = 250 + (base/mx*380)
        s += (f'<text x="250" y="{yy+15}" text-anchor="end" font-family="{FONT}" font-size="12.5" fill="{C["mid"]}" transform="translate(-95,0)">{gname}</text>'
              f'<rect x="250" y="{yy+3}" width="380" height="17" rx="3" fill="{C["light"]}"/>'
              f'<rect x="250" y="{yy+3}" width="{w:.1f}" height="17" rx="3" fill="{col}"/>'
              f'<line x1="{bx:.1f}" y1="{yy}" x2="{bx:.1f}" y2="{yy+23}" stroke="{C["red"]}" stroke-width="1.5"/>'
              f'<text x="{250+w+10:.1f}" y="{yy+16}" font-family="{FONT}" font-size="14" font-weight="700" fill="{C["dark"]}">{v}%</text>')
s += (f'<text x="700" y="180" font-family="{FONT}" font-size="16" font-weight="700" fill="{C["dark"]}">三种形态</text>'
      f'<text x="700" y="212" font-family="{FONT}" font-size="15" fill="{C["navy"]}">■ 传播型：婚恋家庭 分享率 80.2%</text>'
      f'<text x="700" y="242" font-family="{FONT}" font-size="15" fill="{C["teal"]}">■ 工具型：自我成长 收藏率 23.7%</text>'
      f'<text x="700" y="272" font-family="{FONT}" font-size="15" fill="{C["warm"]}">■ 内向型：抑郁低落 三项均低</text>'
      f'<text x="700" y="312" font-family="{FONT}" font-size="13.5" fill="{C["mid"]}">红线为全站基准（3.98 / 14.29 / 37.73）</text>')
svg(s, 'fig14_互动结构三率.svg', '图14 · 互动结构：评论率 / 收藏率 / 分享率', '均以点赞数为分母；分母口径与全站一致')

# ---------- 图15 供给—讨论错配 ----------
pt = [('未分类',5.6,29.3),('抑郁低落',12.4,18.9),('学业职场',11.3,5.7),('治愈向上',11.1,8.4),
      ('自我成长',9.1,2.3),('焦虑',7.9,5.3),('压力疲惫',7.6,3.6),('婚恋家庭',6.4,4.1),
      ('内耗',6.6,2.9),('躺平摆烂',6.6,1.5),('经济焦虑',4.6,4.7),('孤独疏离',4.7,3.8),
      ('迷茫无意义',2.9,3.3),('愤怒破防',2.8,1.9)]
x0,y0,pw,ph = 130,150,1000,450
mx = 20
def px3(v): return x0 + v/mx*pw
def py3(v): return y0+ph - v/mx*ph
s = f'<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="#fafbfc" stroke="{C["line"]}"/>'
s += f'<line x1="{x0}" y1="{y0+ph}" x2="{x0+pw}" y2="{y0}" stroke="#adb5bd" stroke-dasharray="6 5" stroke-width="2"/>'
s += f'<text x="{x0+pw-90}" y="{y0+90}" text-anchor="middle" font-family="{FONT}" font-size="13" fill="{C["mid"]}">对角线 = 两者一致</text>'
for name,xv,yv in pt:
    hi = name in ('自我成长','躺平摆烂','经济焦虑','抑郁低落')
    col = C['red'] if hi else C['navy']
    s += (f'<circle cx="{px3(xv):.1f}" cy="{py3(yv):.1f}" r="{9 if hi else 7}" fill="{col}" opacity="0.8"/>'
          f'<text x="{px3(xv):.1f}" y="{py3(yv)-14:.1f}" text-anchor="middle" font-family="{FONT}" font-size="{13.5 if hi else 12.5}" font-weight="{700 if hi else 400}" fill="{col}">{name}</text>')
s += (f'<text x="{x0+pw/2}" y="{y0+ph+34}" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{C["mid"]}">内容供给占比 %</text>'
      f'<text x="56" y="{y0+ph/2}" transform="rotate(-90 56 {y0+ph/2})" text-anchor="middle" font-family="{FONT}" font-size="14" fill="{C["mid"]}">评论讨论占比 %</text>'
      f'<text x="{x0+20}" y="{y0+ph-16}" font-family="{FONT}" font-size="14" fill="{C["red"]}">对角线上方 = 讨论高于供给</text>'
      f'<text x="{x0+20}" y="{y0+ph-38}" font-family="{FONT}" font-size="13" fill="{C["mid"]}">自我成长 −8 位 · 躺平摆烂 −7 位 · 经济焦虑 +6 位</text>')
svg(s, 'fig15_供给讨论错配.svg', '图15 · 供给位次与讨论位次的错配', '红点为位次差最大的四类（括号内为位次差）')

print('\n全部完成 ->', OUT)
