# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
import os

BASE = '.'
PNG = os.path.join(BASE, 'PPT图表', 'png')
OUT = os.path.join(BASE, '抖音年轻人情绪数据汇报.pptx')

FONT = 'PingFang SC'
DARK   = RGBColor(0x2D, 0x34, 0x36)   # 正文
GRAY   = RGBColor(0x8A, 0x94, 0xA6)   # 注释
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
NAVY   = RGBColor(0x1B, 0x3A, 0x5C)   # 主色
NAVY_D = RGBColor(0x14, 0x2C, 0x47)   # 过渡页底
ACCENT = RGBColor(0xE8, 0x79, 0x2B)   # 强调
ONNAVY = RGBColor(0xB9, 0xCA, 0xDC)
ONNAVY2= RGBColor(0x8F, 0xA9, 0xC4)

SEC = {
 '01': ('情绪全景',     RGBColor(0x1B,0x3A,0x5C)),
 '02': ('因果链条',     RGBColor(0x2E,0x7D,0xA8)),
 '03': ('时间与空间',   RGBColor(0x15,0x9C,0x82)),
 '04': ('供给与互动',   RGBColor(0x7A,0x5C,0xB8)),
 '05': ('结论与待验证', RGBColor(0xE8,0x79,0x2B)),
}

SW, SH = 13.333, 7.5
ML = 0.72
FOOT = '2,256 条视频 · 84,429 条评论 · 采集快照 2026-10-15'

prs = Presentation()
prs.slide_width = Inches(SW)
prs.slide_height = Inches(SH)
BLANK = prs.slide_layouts[6]

def txbox(slide, l, t, w, h):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    return tb, tf

def para(tf, text, size, color, bold=False, first=False, align=PP_ALIGN.LEFT,
         space_before=0, space_after=0, line=None, light=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_before = Pt(space_before)
    p.space_after = Pt(space_after)
    if line is not None:
        p.line_spacing = line
    r = p.add_run(); r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    r._r.get_or_add_rPr().set('lang', 'zh-CN')
    ea = r._r.get_or_add_rPr().find(qn('a:ea'))
    if ea is None:
        ea = r._r.get_or_add_rPr().makeelement(qn('a:ea'), {})
        r._r.get_or_add_rPr().append(ea)
    ea.set('typeface', FONT)
    return p

def rect(slide, l, t, w, h, fill, line=None):
    from pptx.enum.shapes import MSO_SHAPE
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line; sh.line.width = Pt(0.75)
    sh.shadow.inherit = False
    sh.text_frame.text = ''
    return sh

# ---------- 通用元素 ----------
def page_no(slide, n, color=GRAY):
    tb, tf = txbox(slide, SW - 1.5, 6.62, 0.78, 0.3)
    para(tf, str(n), 10, color, align=PP_ALIGN.RIGHT, first=True)

def footer(slide, n):
    tb, tf = txbox(slide, ML, 6.62, 8.5, 0.3)
    para(tf, FOOT, 10, GRAY, first=True)
    page_no(slide, n)

def header(slide, sec, n):
    name, col = SEC[sec]
    tb, tf = txbox(slide, ML, 0.44, 6.0, 0.32)
    p = para(tf, '', 11, col, bold=True, first=True)
    r1 = p.add_run(); r1.text = sec + '  '
    r1.font.name = FONT; r1.font.size = Pt(11); r1.font.bold = True; r1.font.color.rgb = col
    r1._r.get_or_add_rPr().set('lang', 'zh-CN')
    r2 = p.add_run(); r2.text = name
    r2.font.name = FONT; r2.font.size = Pt(11); r2.font.color.rgb = GRAY
    r2._r.get_or_add_rPr().set('lang', 'zh-CN')
    rect(slide, ML, 0.88, 0.52, 0.045, col)

def content_page(sec, n, title, bullets, img=None):
    s = prs.slides.add_slide(BLANK)
    header(s, sec, n)
    tb, tf = txbox(s, ML, 1.10, 11.9, 0.95)
    para(tf, title, 27, DARK, bold=True, first=True, line=1.15)
    if img:
        s.shapes.add_picture(os.path.join(PNG, img + '.png'),
                             Inches(6.30), Inches(2.15), Inches(6.35))
        tw = 5.20
    else:
        tw = 11.9
    tb, tf = txbox(s, ML, 2.28, tw, 3.6)
    first = True
    for b in bullets:
        para(tf, '·  ' + b, 15, DARK, first=first, space_after=9, line=1.35)
        first = False
    footer(s, n)

# ---------- P1 封面 ----------
s = prs.slides.add_slide(BLANK)
rect(s, 0, 0, SW, SH, NAVY)
rect(s, 0, 0, SW, 0.09, ACCENT)
tb, tf = txbox(s, ML + 0.2, 2.30, 11.0, 0.4)
para(tf, 'DOUYIN  YOUTH  EMOTION  REPORT', 12, ONNAVY2, first=True)
tb, tf = txbox(s, ML + 0.2, 2.85, 11.0, 1.5)
para(tf, '抖音「年轻人情绪」数据汇报', 40, WHITE, bold=True, first=True, line=1.15)
tb, tf = txbox(s, ML + 0.2, 4.30, 11.0, 0.9)
para(tf, '从构成、成因、节律到供给侧 —— 一次关于年轻人情绪结构的观测', 18, ONNAVY, first=True, line=1.3)
rect(s, ML + 0.2, 5.05, 0.9, 0.045, ACCENT)
tb, tf = txbox(s, ML + 0.2, 5.35, 11.0, 0.4)
para(tf, FOOT, 12, ONNAVY2, first=True)
tb, tf = txbox(s, ML + 0.2, 6.62, 6.0, 0.3)
para(tf, '共 23 页 · 正文 17 页 · 图表 15 张', 11, ONNAVY2, first=True)

# ---------- P2 目录 ----------
s = prs.slides.add_slide(BLANK)
tb, tf = txbox(s, ML, 0.62, 6.0, 0.6)
para(tf, '目录', 30, DARK, bold=True, first=True)
rect(s, ML, 1.42, 0.9, 0.05, NAVY)
rows = [('01','情绪全景','谁在表达什么 · 主情绪 / 次情绪 / TOP6'),
        ('02','因果链条','从哪来到哪去 · 成因 / 后果 / 解法'),
        ('03','时间与空间','节律与分布 · 日历 / 年度 / 省际'),
        ('04','供给与互动','内容是怎么被做出来的 · 作者 / 时长 / 互动'),
        ('05','结论与待验证','哪些能说死，哪些还不能')]
y = 1.85
for num, name, sub in rows:
    col = SEC[num][1]
    _, tf = txbox(s, ML, y, 1.0, 0.6)
    para(tf, num, 24, col, bold=True, first=True)
    _, tf = txbox(s, ML + 1.15, y + 0.02, 4.0, 0.5)
    para(tf, name, 17, DARK, bold=True, first=True)
    _, tf = txbox(s, ML + 1.15, y + 0.40, 9.0, 0.4)
    para(tf, sub, 12.5, GRAY, first=True)
    rect(s, ML, y + 0.92, 11.9, 0.012, RGBColor(0xE6, 0xE9, 0xEE))
    y += 0.92
footer(s, 2)

# ---------- 过渡页 ----------
TRANS = [
 (6,  '02', '情绪从哪来，又变成了什么',
  '看清了情绪的构成，下一步要问的是它从哪来',
  '前因 8 类 · 后果 4 类 · 解法 7 类',
  '收口数据：内容侧与评论侧的应对结构差 —— 寻求支持 +13.2pp，心态 / 哲学化 −19.5pp'),
 (11, '03', '情绪在什么时刻、什么地方更重',
  '同样的情绪，会不会因为日子和地点不同而变化？',
  '日历节律 · 年度趋势 · 内容生命周期 · 省际分布',
  '收口数据：五种日型净指数极差仅 3.0 个百分点；20 个省份落在 −34.0 至 −40.9 之间'),
 (16, '04', '这些内容是怎么被做出来的',
  '把视角从说话的人，转到做内容的人',
  '作者集中度 · 时长 · 话题标签 · 关键词四象限',
  '收口数据：1,853 位作者中 1,645 位仅有一条视频；≤15 秒内容的平均互动是 >300 秒的 2.1 倍'),
 (21, '05', '哪些能说死，哪些还不能',
  '前面能说清的部分到此为止，剩下的要交待清楚边界',
  '四条观测结论 · 七条待验证问题',
  '口径提示：情绪净指数、供给—讨论倍数、互动结构比率均为本报告构造量'),
]
for n, sec, head, lead, parts, close in TRANS:
    s = prs.slides.add_slide(BLANK)
    rect(s, 0, 0, SW, SH, NAVY_D)
    name, col = SEC[sec]
    _, tf = txbox(s, ML + 0.2, 1.55, 5.0, 1.8)
    para(tf, sec, 96, RGBColor(0x2B,0x50,0x78), bold=True, first=True, line=0.9)
    _, tf = txbox(s, ML + 1.9, 1.85, 9.0, 0.8)
    para(tf, name, 34, WHITE, bold=True, first=True)
    _, tf = txbox(s, ML + 1.9, 2.75, 9.0, 0.6)
    para(tf, head, 17, ONNAVY, first=True)
    tb, tf = txbox(s, ML + 0.2, 4.05, 11.5, 0.6)
    para(tf, lead, 19, WHITE, first=True, line=1.3)
    _, tf = txbox(s, ML + 0.2, 4.85, 11.5, 0.5)
    para(tf, parts, 14, ONNAVY2, first=True)
    rect(s, ML + 0.2, 5.55, 0.9, 0.045, ACCENT)
    _, tf = txbox(s, ML + 0.2, 5.85, 11.5, 0.5)
    para(tf, close, 12.5, ONNAVY2, first=True)
    page_no(s, n, ONNAVY2)

# ---------- 正文页 ----------
content_page('01', 3, '抑郁低落是唯一占比接近两成的单类情绪', [
 '评论侧 15,915 条（18.9%）、视频侧 280 条（12.4%），综合热度 16.30 排名第一',
 '第二名治愈向上评论侧仅 8.4%，差距约 10 个百分点',
 '该类内容总互动 1.17 亿、平均点赞 30.4 万，量级与传播力同时居前',
 '口径：综合热度 = 视频占比×40% + 评论占比×60%（评论侧「未分类」已剔除）',
], 'fig01_情绪综合热度TOP6')

content_page('01', 4, '焦虑最常伴生的是内耗，不是抑郁', [
 '焦虑的次情绪：内耗 20.2%、抑郁低落 16.3%、治愈向上 8.4%',
 '视频侧共现：内耗 × 焦虑 43 条，为负向类中最强的一对',
 '对照：抑郁低落的第一伴生是治愈向上（12.9%），方向相反',
 '口径：次情绪 = 同一条内容上得分第二高且 ≥ 主类 60% 的情绪',
], 'fig02_次情绪构成对比')

content_page('01', 5, '孤独疏离是低供给、高响应的一类', [
 '视频仅 105 条（倒数第三），平均点赞 379,992 为全类第一',
 '平均评论 22,968 同为全类第一，约为学业职场（8,747）的 2.6 倍',
 '对照：学业职场供给 256 条（第 2），平均点赞仅 173,011',
], 'fig03_供给量与传播效率')

content_page('02', 7, '成因排序中，关系类先于经济类', [
 '成因前两位：未来不确定 10.7%（9,024 条）、人际社交 9.6%（8,119 条）',
 '经济压力仅 2.5%（2,145 条），排第 7',
 '高频词：「朋友」3,880 + 「一个人」2,987 = 6,867 条，约为「工资」1,105 的 6 倍',
], 'fig04_成因八类')

content_page('02', 8, '焦虑是唯一把身心成因排进前二的情绪', [
 '焦虑成因：未来不确定 22.8%、身心健康 20.4%、人际社交 11.2%',
 '对照：压力疲惫 36.6% 指向工作职场；婚恋家庭 76.4% 为自身议题',
 '焦虑的表达求助占比 12.5%，为六类最高，主动求解倾向相对明显',
], 'fig05_TOP6成因结构')

content_page('02', 9, '内容侧与评论侧的应对结构方向相反', [
 '心态 / 哲学化：内容侧供给 25.0% vs 评论侧需求 5.5%，差 −19.5pp',
 '寻求支持：评论侧需求 17.7% vs 内容侧供给 4.5%，差 +13.2pp',
 '评论侧支持类代表表达：「抱抱」1,595 条，居解法词首位',
], 'fig06_应对结构差额')

content_page('02', 10, '学业职场人群要路径，不要安慰', [
 '行动自救 15.6%，为六类最高；寻求支持 2.7%，为六类最低',
 '成因集中度最高：学业考试 35.7% + 工作职场 29.1% = 64.8%',
 '对照：抑郁低落寻求支持 6.2% 高于行动自救 5.3%，方向相反',
], 'fig07_行动与陪伴取向')

content_page('03', 12, '情绪总量对日历不敏感', [
 '五种日型净指数落在 −36.5 ~ −39.5，极差 3.0pp；负向占比极差仅 1.7pp',
 '工作日 −37.5、周末 −37.8、法定节假日 −37.5，三者几乎重合',
 '周内极差 1.6pp：周一 −37.0 为七日最高，周二 −38.6 最低',
 '口径：情绪净指数 =（治愈向上 + 自我成长）占比 − 九类负向占比',
], 'fig08_日型与星期')

content_page('03', 13, '假期不改变总量，只改变科目构成', [
 '春节：婚恋家庭 +4.2pp，同期学业职场 −1.6pp，抑郁低落仅 +0.3pp',
 '五一为唯一明显偏离的假期（−29.7）：治愈向上 +4.9、焦虑 −1.7、孤独 −1.5',
 '端午为另一极（−39.8）：焦虑 +4.1、孤独 +1.6、抑郁低落 −3.5',
], 'fig09_假期情绪构成差值')

content_page('03', 14, '损耗峰值在凌晨三点，不在工作时段', [
 '工作日：峰值 05:00（57.7%）、02:00（57.1%）；谷值 14:00（42.3%）',
 '法定节假日：峰值 06:00（62.7%）、04:00（60.8%），上午 08–11 时反为全天最低',
 '深夜带（22–06 时）均值 50.2%，其余时段 44.4%',
], 'fig10_24小时双线')

content_page('03', 15, '省际分布均质，没有情绪洼地', [
 'TOP20 省落在 −34.0（上海）至 −40.9（江苏）之间，极差 6.9pp',
 '江苏 −40.9、浙江 −40.5、广东 −39.6 位于负向一侧，上海 −34.0 位于另一侧',
 '全国基准 −37.7，多数省份围绕基准小幅波动',
], 'fig11_省际净指数')

content_page('04', 17, '供给是极度分散的长尾', [
 '1,853 位作者产出 2,256 条视频，其中 1,645 位（88.8%）在本样本中仅一条',
 '前 10 位作者占总互动 14.9%，前 100 位（占作者数 5.4%）占 49.3%',
 '头部作者中既有高频创作者（19 条），也有单条即进入前二者',
], 'fig12_作者集中度')

content_page('04', 18, '内容越短，传播效率越高', [
 '≤15 秒平均互动 547,755；>300 秒 263,135，相差 2.1 倍',
 '平均点赞同向递减：370,587 → 158,777',
 '各情绪平均时长差异明显：自我成长 213.8 秒最长，孤独疏离 99.7 秒最短',
], 'fig13_时长与传播效率')

content_page('04', 19, '互动结构把情绪分成三种形态', [
 '传播型：婚恋家庭分享率 80.2%（基准 37.7%）、评论率 7.9%，双双最高',
 '工具型：自我成长收藏率 23.7% 最高、分享率 22.9% 偏低',
 '内向型：抑郁低落三项比率均低于或接近基准，分享率 20.5% 为全类最低',
 '口径：三率 = 评论 / 收藏 / 分享 分别除以点赞数',
], 'fig14_互动结构三率')

content_page('04', 20, '供给位次与讨论位次系统性错配', [
 '供给远高于讨论：自我成长位次差 −8、躺平摆烂 −7',
 '讨论远高于供给：经济焦虑位次差 +6（评论热度第 4、内容供给第 11）',
 '抑郁低落为唯一讨论高于供给的主类（12.4% → 18.9%，1.52 倍）',
], 'fig15_供给讨论错配')

# ---------- P22 四条结论（2×2 卡片） ----------
s = prs.slides.add_slide(BLANK)
header(s, '05', 22)
tb, tf = txbox(s, ML, 1.10, 11.9, 0.95)
para(tf, '四条观测结论', 27, DARK, bold=True, first=True, line=1.15)
cards = [
 ('①  结构集中', '抑郁低落是最大单类（18.9%），焦虑与内耗构成最强伴生对（20.2%）', 'P3 / P4'),
 ('②  关系先于经济', '成因排序中关系类（9.6%）先于经济类（2.5%）', 'P7'),
 ('③  日历不敏感', '情绪总量对日历不敏感（日型极差 3.0pp），假日只改变科目构成', 'P12 / P13'),
 ('④  供给分散', '内容供给极度分散（88.8% 作者仅一条），且越短越高效（2.1 倍）', 'P17 / P18'),
]
cw, chh, gx, gy = 5.85, 1.76, 0.28, 0.26
for i, (t, b, pg) in enumerate(cards):
    l = ML + (i % 2) * (cw + gx)
    t0 = 2.30 + (i // 2) * (chh + gy)
    rect(s, l, t0, cw, chh, RGBColor(0xF5, 0xF7, 0xFA))
    rect(s, l, t0, 0.055, chh, ACCENT)
    _, tf = txbox(s, l + 0.34, t0 + 0.26, cw - 0.68, 0.5)
    para(tf, t, 17, NAVY, bold=True, first=True)
    _, tf = txbox(s, l + 0.34, t0 + 0.78, cw - 0.68, 0.62)
    para(tf, b, 13.5, DARK, first=True, line=1.32)
    _, tf = txbox(s, l + 0.34, t0 + 1.40, cw - 0.68, 0.3)
    para(tf, pg, 11, GRAY, first=True)
footer(s, 22)

# ---------- P23 七条待验证 ----------
s = prs.slides.add_slide(BLANK)
header(s, '05', 23)
tb, tf = txbox(s, ML, 1.10, 11.9, 0.95)
para(tf, '七条待验证问题', 27, DARK, bold=True, first=True, line=1.15)
items = [
 ('假期效应的方向由什么决定（五一与端午方向相反）', '需分假期的社会任务结构数据'),
 ('清晨高值区的两种作息机制能否分离', '需个体作息数据'),
 ('「焦虑—内耗」复合结构是否跨年稳定', '需分年复算'),
 ('婚恋家庭类的时段（12 时）与月份（2 月）双重例外是否同源', '需控制话题构成'),
 ('省际差异的可比性', '需控制话题构成'),
 ('互动结构指纹在扩大样本后能否重复', '需扩大样本'),
 ('年度变化与样本构成的关系', '需固定关键词子样本'),
]
y = 2.20
for i, (q, need) in enumerate(items):
    rect(s, ML, y + 0.10, 0.16, 0.16, ACCENT)
    _, tf = txbox(s, ML + 0.42, y, 8.55, 0.42)
    para(tf, q, 14.5, DARK, first=True)
    _, tf = txbox(s, ML + 9.30, y + 0.02, 2.4, 0.42)
    para(tf, need, 12, GRAY, first=True)
    rect(s, ML, y + 0.60, 11.9, 0.012, RGBColor(0xE9, 0xEC, 0xF1))
    y += 0.60
footer(s, 23)

# ---- 重排页序：过渡页归位 ----
sldIdLst = prs.slides._sldIdLst
ids = list(sldIdLst)
assert len(ids) == 23, len(ids)
order = [0, 1] + list(range(6, 9)) + [2] + list(range(9, 13)) + [3] + \
        list(range(13, 17)) + [4] + list(range(17, 21)) + [5, 21, 22]
for el in ids:
    sldIdLst.remove(el)
for i in order:
    sldIdLst.append(ids[i])
prs.save(OUT)
print('saved', OUT, len(ids))
