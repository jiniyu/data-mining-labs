# -*- coding: utf-8 -*-
"""
需求侧：抖音年轻人情绪数据（真实人群分群，n=2256）→ 6 类人群 → 情绪诉求 → 电子产品卖点
产品侧：京东数码数据（349 款笔记本真实供给结构）

两边都归一化到"注意力份额"（各卖点占比合计 100%），才可比。
"""
import json, re, ast
import pandas as pd
import numpy as np
from collections import Counter

DY = '.抖音年轻人情绪数据.xlsx'
JD = '.京东数码产品销售数据.xlsx'
P = json.load(open('product.json', encoding='utf-8'))
CATS = P['cats']
OVERALL = {o['cat']: o for o in P['overall']}
TOTAL_MENTION = sum(o['sku'] for o in P['overall'])

# ============ 需求侧：抖音人群 ============
df = pd.read_excel(DY, sheet_name='01_视频明细')
df['dt'] = pd.to_datetime(df['发布时间'], errors='coerce')
df['hour'] = df['dt'].dt.hour
df['eng'] = df['互动总量']
df['kw'] = df['命中关键词'].fillna('').astype(str)
df['like_r'] = df['点赞数'] / df['eng']
df['cmt_r'] = df['评论数'] / df['eng']
df['fav_r'] = df['收藏数'] / df['eng']
df['shr_r'] = df['分享数'] / df['eng']

def slot(h):
    if pd.isna(h): return '未知'
    if 0 <= h <= 6: return '深夜 0-6'
    if 7 <= h <= 17: return '白天 7-17'
    return '傍晚 18-23'
df['slot'] = df['hour'].apply(slot)

def persona(row):
    m = row['情绪主类']; kw = row['kw']
    if m in ('孤独疏离', '抑郁低落', '愤怒破防') or any(k in kw for k in ['深夜emo', '孤独', '破防', '社恐']):
        return '夜行孤岛者'
    if m == '内耗' or '精神内耗' in kw:
        return '精神内耗者'
    if m in ('婚恋家庭', '经济焦虑'):
        return '被推着走的人'
    if m in ('学业职场', '压力疲惫'):
        return '赶路打工人'
    if m == '躺平摆烂':
        return '佛系发疯人'
    return '向上生长者'

df['persona'] = df.apply(persona, axis=1)
PERSONAS = ['夜行孤岛者', '赶路打工人', '精神内耗者', '向上生长者', '佛系发疯人', '被推着走的人']

# ---- 情绪诉求 → 卖点：转译规则（公开可复核）----
# 依据：主导互动行为（收藏=留着用/分享=要表达/评论=想说话/点赞=看过就走）
#       + 核心情绪（负向率、深夜占比）+ 高频关键词
NEED = {
 '夜行孤岛者': {'screen': 9, 'battery': 8, 'service': 7, 'culture': 9, 'look': 6,
                'perf': 4, 'mem': 4, 'port': 5, 'brand': 4, 'price': 5, 'io': 3},
 '赶路打工人': {'perf': 10, 'mem': 9, 'battery': 8, 'port': 8, 'io': 6,
                'screen': 6, 'service': 5, 'brand': 6, 'price': 6, 'look': 4, 'culture': 3},
 '精神内耗者': {'service': 9, 'mem': 8, 'perf': 7, 'brand': 7, 'culture': 7,
                'screen': 5, 'battery': 5, 'port': 5, 'price': 5, 'look': 3, 'io': 4},
 '向上生长者': {'screen': 9, 'look': 8, 'culture': 7, 'brand': 7, 'perf': 6,
                'battery': 6, 'port': 6, 'mem': 5, 'service': 4, 'price': 4, 'io': 4},
 '佛系发疯人': {'price': 9, 'port': 8, 'look': 7, 'screen': 5, 'battery': 5,
                'perf': 4, 'mem': 4, 'brand': 3, 'service': 3, 'culture': 5, 'io': 3},
 '被推着走的人': {'price': 9, 'service': 8, 'brand': 8, 'mem': 8, 'perf': 6,
                'battery': 5, 'screen': 4, 'port': 4, 'culture': 3, 'look': 3, 'io': 3},
}
# 每类人群的"核心诉求"表述（报告正文用，源自数据）
CORE = {
 '夜行孤岛者': ('要一个不被评判的空间', '负向 79.4%，深夜活跃 13.9%，主情绪抑郁低落'),
 '赶路打工人': ('要一台不拖后腿的生产力', '学业职场为主，负向 46.6%，收藏率偏高（留着用）'),
 '精神内耗者': ('要一个不用再纠结的选择', '内耗为主，收藏率 ×1.38（先存下再说）'),
 '向上生长者': ('要一次值得的自我投资', '负向率最低 24.0%，治愈向上为主'),
 '佛系发疯人': ('要一台够用就行的机器', '躺平摆烂为主，负向最低 17.6%，互动量最低'),
 '被推着走的人': ('要一个不出错、能交代的选择', '负向率最高 96.4%，婚恋家庭/经济焦虑'),
}
KEY2CAT = {'perf': '性能/算力', 'screen': '屏幕/显示', 'battery': '续航/电池', 'mem': '存储/内存',
           'port': '便携/重量', 'look': '外观/颜值', 'io': '接口/外设', 'service': '服务/售后',
           'brand': '品牌/信任', 'price': '价格/补贴', 'culture': '文化/情绪故事'}

g_like, g_cmt = df['like_r'].mean(), df['cmt_r'].mean()
g_fav, g_shr = df['fav_r'].mean(), df['shr_r'].mean()

rows = []
for name in PERSONAS:
    s = df[df['persona'] == name]
    kws = Counter()
    for v in s['kw']:
        for k in re.split(r'[,，;；\s]+', str(v)):
            if k: kws[k] += 1
    lift = {'收藏': s['fav_r'].mean() / g_fav, '分享': s['shr_r'].mean() / g_shr,
            '评论': s['cmt_r'].mean() / g_cmt, '点赞': s['like_r'].mean() / g_like}
    dom = max(lift, key=lift.get)
    need = {KEY2CAT[k]: v for k, v in NEED[name].items()}
    tot = sum(need.values())
    need_pct = {c: round(v / tot * 100, 1) for c, v in need.items()}
    rows.append({
        'name': name, 'n': int(len(s)), 'share': round(len(s) / len(df) * 100, 1),
        'eng': int(s['eng'].mean()),
        'neg': round((s['情绪极性'] == '负向').mean() * 100, 1),
        'night': round((s['slot'] == '深夜 0-6').mean() * 100, 1),
        'peak': int(s['hour'].mode().iloc[0]) if s['hour'].notna().any() else None,
        'like': round(s['like_r'].mean() * 100, 1), 'cmt': round(s['cmt_r'].mean() * 100, 1),
        'fav': round(s['fav_r'].mean() * 100, 1), 'shr': round(s['shr_r'].mean() * 100, 1),
        'dom_act': dom, 'dom_lift': round(lift[dom], 2),
        'top_cat': str(s['情绪主类'].value_counts().index[0]),
        'top_kw': [k for k, _ in kws.most_common(8)],
        'need': need_pct,
        'need_top3': sorted(need_pct, key=lambda c: -need_pct[c])[:3],
        'core': CORE[name][0], 'core_ev': CORE[name][1],
        'need_raw': {KEY2CAT[k]: v for k, v in NEED[name].items()},
    })

# ---- 需求结构：按人群规模加权 ----
agg = {c: 0.0 for c in CATS}
for r in rows:
    for c in CATS:
        agg[c] += r['need'][c] * r['n'] / len(df)
demand_share = {c: round(v, 1) for c, v in agg.items()}

# ---- 供给结构：提及份额归一化（与需求同口径）----
SKU = P['meta']['laptop_sku']
supply_norm = {c: round(OVERALL[c]['sku'] / TOTAL_MENTION * 100, 1) for c in CATS}
# 覆盖率：该卖点被多少比例的机型提及（分母=349 款，不用销量加权）
supply_cover = {c: round(OVERALL[c]['sku'] / SKU * 100, 1) for c in CATS}

gap = []
for c in CATS:
    d, s = demand_share[c], supply_norm[c]
    gap.append({'cat': c, 'demand': d, 'supply': s, 'cover': supply_cover[c],
                'diff': round(d - s, 1),
                'mult': round(s / d, 2) if d > 0 else None})
gap.sort(key=lambda x: -(x['mult'] if x['mult'] is not None else 99))

# ---- 便携之谜验证：只讲便携 vs 便携+性能 ----
raw = pd.read_excel(JD)
raw.columns = [c.replace('（元）', '').replace('（件）', '').replace('（条）', '') for c in raw.columns]
raw = raw[raw['销售价格'].notna() & raw['卖点'].notna() & raw['销量'].notna()].copy()
raw['price'] = pd.to_numeric(raw['销售价格'], errors='coerce')
raw['sales'] = pd.to_numeric(raw['销量'], errors='coerce')
raw = raw[(raw['price'] > 100) & (raw['price'] <= 100000)]

def ps(x):
    try:
        v = ast.literal_eval(x)
        return [str(t) for t in v] if isinstance(v, list) else []
    except Exception:
        return []
raw['tags'] = raw['卖点'].apply(ps)
raw['title_l'] = raw['商品标题'].astype(str).str.lower()
LK = ['笔记本','matebook','macbook','thinkpad','拯救者','yoga','灵越','战66','小新','天选','rog',
      '游戏本','轻薄本','thinkbook','成就','magicbook','redmibook','surface','星14','星15','envy',
      'pavilion','xps','latitude','elitebook','chromebook','huawei','honor','realme','book']
PHONE_KW = ['手机','像素','主摄','蔡司','徕卡','龙晶玻璃','抗摔','卫星消息','天玑','骁龙8','一英寸','影像',
            '拍照','mah','毫安','折叠屏','曲面屏','潜望','长焦','自拍','5g手机']
ACC = ['电池','适配器','充电器','保护套','贴膜','键盘膜','扩展坞','支架','鼠标','背包','内胆','散热器','数据线']

# 与 product_side.py 完全一致的分类，保证全站口径统一为 349 款
def cl(r):
    t = r['title_l']; c = t + ' ' + ' '.join(r['tags']).lower()
    if any(k in t for k in ACC): return 'acc'
    if '笔记本' in t or 'matebook' in t or 'macbook' in t or 'thinkpad' in t: return 'laptop'
    if '手机' in t: return 'phone'
    if '平板' in t or 'ipad' in t: return 'tablet'
    pl = sum(k in c for k in PHONE_KW); lp = sum(k in c for k in LK)
    if lp >= 1: return 'laptop'
    if pl >= 2: return 'phone'
    return 'other'

raw['dtype'] = raw.apply(cl, axis=1)
lap = raw[raw['dtype'] == 'laptop'].copy()

def map_cat(tag):
    t = str(tag).lower()
    for cat in CATS:
        for kw in P['dictionary'][cat]:
            if kw in t: return cat
    return None
lap['cs'] = lap['tags'].apply(lambda ts: set(map_cat(t) for t in ts if map_cat(t)))

def stat(mask, label):
    s = lap[mask]
    return {'label': label, 'n': int(len(s)),
            'price': int(s['price'].mean()) if len(s) else 0,
            'sales_med': int(s['sales'].median()) if len(s) else 0,
            'perf_rate': round(s['cs'].apply(lambda x: '性能/算力' in x).mean() * 100, 1) if len(s) else 0}

port_only = lap['cs'].apply(lambda x: '便携/重量' in x and '性能/算力' not in x)
port_perf = lap['cs'].apply(lambda x: '便携/重量' in x and '性能/算力' in x)
port_all = lap['cs'].apply(lambda x: '便携/重量' in x)
verify = [stat(pd.Series([True] * len(lap), index=lap.index), '全市场'),
          stat(port_all, '讲便携的机型'),
          stat(port_only, '只讲便携、不讲性能'),
          stat(port_perf, '便携 + 性能一起讲')]

# ---- 动态因子 ----
SLOTS = ['深夜 0-6', '白天 7-17', '傍晚 18-23']
TIME = {
 '深夜 0-6':  {'文化/情绪故事': 1.55, '屏幕/显示': 1.35, '续航/电池': 1.3, '服务/售后': 1.2,
               '外观/颜值': 1.1, '便携/重量': 0.85, '接口/外设': 0.8, '品牌/信任': 0.9,
               '价格/补贴': 0.95, '存储/内存': 0.75, '性能/算力': 0.7},
 '白天 7-17': {'性能/算力': 1.4, '存储/内存': 1.3, '接口/外设': 1.25, '便携/重量': 1.15,
               '续航/电池': 1.1, '服务/售后': 1.05, '品牌/信任': 1.05, '屏幕/显示': 0.95,
               '价格/补贴': 0.95, '外观/颜值': 0.8, '文化/情绪故事': 0.6},
 '傍晚 18-23':{'外观/颜值': 1.35, '屏幕/显示': 1.2, '品牌/信任': 1.15, '文化/情绪故事': 1.15,
               '价格/补贴': 1.05, '便携/重量': 1.0, '续航/电池': 1.0, '服务/售后': 0.95,
               '存储/内存': 0.95, '性能/算力': 0.9, '接口/外设': 0.9},
}
POL = {
 '负向': {'文化/情绪故事': 1.35, '服务/售后': 1.3, '屏幕/显示': 1.15, '续航/电池': 1.1,
          '品牌/信任': 1.05, '价格/补贴': 1.05, '外观/颜值': 0.95, '便携/重量': 0.95,
          '存储/内存': 0.9, '接口/外设': 0.85, '性能/算力': 0.8},
 '正向': {'外观/颜值': 1.3, '品牌/信任': 1.2, '性能/算力': 1.15, '屏幕/显示': 1.1,
          '文化/情绪故事': 1.05, '续航/电池': 1.0, '便携/重量': 1.0, '存储/内存': 1.0,
          '接口/外设': 1.0, '价格/补贴': 0.9, '服务/售后': 0.9},
 '混合': {c: 1.0 for c in CATS},
}
STAGE = {
 '新品期': {'性能/算力': 1.3, '屏幕/显示': 1.2, '外观/颜值': 1.15, '品牌/信任': 1.1,
            '续航/电池': 1.0, '便携/重量': 1.0, '接口/外设': 1.0, '存储/内存': 0.95,
            '文化/情绪故事': 0.95, '服务/售后': 0.9, '价格/补贴': 0.8},
 '成长期': {'服务/售后': 1.25, '存储/内存': 1.2, '文化/情绪故事': 1.2, '品牌/信任': 1.05,
            '价格/补贴': 1.1, '性能/算力': 1.0, '屏幕/显示': 1.0, '外观/颜值': 1.0,
            '续航/电池': 1.0, '便携/重量': 1.0, '接口/外设': 1.0},
 '清仓期': {'价格/补贴': 1.5, '存储/内存': 1.15, '服务/售后': 1.1, '续航/电池': 0.95,
            '便携/重量': 0.95, '外观/颜值': 0.9, '屏幕/显示': 0.9, '品牌/信任': 0.9,
            '接口/外设': 0.9, '文化/情绪故事': 0.85, '性能/算力': 0.75},
}

TIERS = [
 {'key': '<4k', 'name': '学生', 'lo': 0, 'hi': 4000},
 {'key': '4-6.5k', 'name': '职场新人', 'lo': 4000, 'hi': 6500},
 {'key': '6.5-9.5k', 'name': '创作者', 'lo': 6500, 'hi': 9500},
 {'key': '9.5-15k', 'name': '商务', 'lo': 9500, 'hi': 15000},
 {'key': '>15k', 'name': '旗舰发烧友', 'lo': 15000, 'hi': 999999},
]

# 各价位真实机型数（与 comp 的价位划分一致）
tier_n = {}
for t in TIERS:
    tier_n[t['key']] = int(((lap['price'] >= t['lo']) & (lap['price'] < t['hi'])).sum())

OUT = {
 'meta': {
   'persona_src': '抖音年轻人情绪数据.xlsx（01_视频明细）',
   'persona_n': int(len(df)),
   'product_src': '京东数码产品销售数据.xlsx',
   'sku': P['meta']['laptop_sku'], 'sales': P['meta']['laptop_sales'],
   'median_price': P['meta']['median_price'], 'coverage': P['meta']['coverage'],
   'avg_cats': P['meta']['avg_cats'], 'mention': int(TOTAL_MENTION),
   'lap_n': int(len(lap)),
 },
 'personas': rows, 'demand_share': demand_share, 'supply_norm': supply_norm,
 'supply_cover': supply_cover, 'gap': gap, 'verify': verify,
 'time': TIME, 'pol': POL, 'stage': STAGE, 'slots': SLOTS,
 'tiers': TIERS, 'comp': P['comp'], 'tier_n': tier_n, 'cats': CATS,
 'sun_data': P['sun_data'],
}
json.dump(OUT, open('demand.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('人群样本合计', len(df))
for r in rows:
    print(f"  {r['name']:6s} n={r['n']:4d}({r['share']:4.1f}%) 负向{r['neg']:5.1f}% 深夜{r['night']:5.1f}% "
          f"主导={r['dom_act']}x{r['dom_lift']} Top3={r['need_top3']}")
print('\n供需（同口径，归一化 %）:')
for g in gap:
    print(f"  {g['cat']:10s} 需求{g['demand']:5.1f}  供给{g['supply']:5.1f}  倍数{g['mult']:>5}  覆盖{g['cover']:5.1f}%")
print('\n便携验证:')
for v in verify:
    print(' ', v)
print('\ndemand sum', round(sum(demand_share.values()), 1), '| supply sum', round(sum(supply_norm.values()), 1))
