# -*- coding: utf-8 -*-
"""供需匹配：供给=卖家喊的(SKU份额) / 需求=买家买的(销量份额)，全部真实数据"""
import pandas as pd, numpy as np, json, ast, re
from collections import defaultdict

P = json.load(open('product.json', encoding='utf-8'))
CATS = P['cats']
DICT = P['dictionary']

SRC = ".京东数码产品销售数据.xlsx"
df = pd.read_excel(SRC)
df.columns = [c.replace('（元）','').replace('（件）','').replace('（条）','') for c in df.columns]
df = df[df['销售价格'].notna() & df['卖点'].notna() & df['销量'].notna()].copy()
df['price'] = pd.to_numeric(df['销售价格'], errors='coerce')
df['sales'] = pd.to_numeric(df['销量'], errors='coerce')
df['cmt'] = pd.to_numeric(df['评论数量'], errors='coerce')
df = df[(df['price'] > 100) & (df['price'] <= 100000)]

laptop_kw = ['笔记本','matebook','macbook','thinkpad','拯救者','yoga','灵越','战66','小新','天选','rog',
             '游戏本','轻薄本','thinkbook','成就','magicbook','redmibook','surface','星14','星15','envy',
             'pavilion','xps','latitude','elitebook','chromebook','huawei','honor','realme','book']
phone_kw = ['手机','像素','主摄','蔡司','徕卡','龙晶玻璃','抗摔','卫星消息','天玑','骁龙8','一英寸','影像','拍照',
            'mah','毫安','折叠屏','曲面屏','潜望','长焦','自拍','5g手机']
ACC = ['电池','适配器','充电器','保护套','贴膜','键盘膜','扩展坞','支架','鼠标','背包','内胆','散热器','数据线']
def classify(r):
    t = str(r['商品标题']).lower()
    try: tags=[str(x) for x in ast.literal_eval(str(r['卖点']))]
    except Exception: tags=[]
    c = t + ' ' + ' '.join(tags).lower()
    if any(k in t for k in ACC): return 0
    if '笔记本' in t or 'matebook' in t or 'macbook' in t or 'thinkpad' in t: return 1
    if '手机' in t: return 0
    if '平板' in t or 'ipad' in t: return 0
    return 1 if sum(k in c for k in laptop_kw) >= 1 else 0
df['is_lap'] = df.apply(classify, axis=1)
lap = df[df['is_lap'] == 1].copy()

def map_cat(tag):
    t = str(tag).lower()
    for cat in CATS:
        for kw in DICT[cat]:
            if kw in t: return cat
    return None
def parse_sp(x):
    if not isinstance(x, str): return []
    try:
        v = ast.literal_eval(x)
        if isinstance(v, list): return [str(t).strip() for t in v if str(t).strip()]
    except Exception:
        return [t.strip() for t in re.split(r'[,，]', x.strip('[]').replace("'", "").replace('"', '')) if t.strip()]
    return []
lap['tags'] = lap['卖点'].apply(parse_sp)
lap['cat_set'] = lap['tags'].apply(lambda ts: set(map_cat(t) for t in ts if map_cat(t)))
lap = lap[lap['sales'] > 0].copy()
lap['log_sales'] = np.log1p(lap['sales'])
lap['log_price'] = np.log(lap['price'])
lap['n_cat'] = lap['cat_set'].apply(len)

N_SKU = len(lap); TOT_SALES = lap['sales'].sum()

# ===== 供给份额(SKU 数) vs 需求份额(销量) =====
supply, demand, eff = {}, {}, {}
for c in CATS:
    ns = int(lap['cat_set'].apply(lambda s, c=c: c in s).sum())
    sv = float(lap.loc[lap['cat_set'].apply(lambda s, c=c: c in s), 'sales'].sum())
    supply[c] = round(ns / N_SKU * 100, 2)
    demand[c] = round(sv / TOT_SALES * 100, 2)
    eff[c] = round(demand[c] / supply[c], 2) if supply[c] > 0 else None

gap_rows = []
for c in CATS:
    g = round(demand[c] - supply[c], 2)
    if supply[c] >= 20 and g < 0: zone = 'red'
    elif supply[c] < 8 and g > 0: zone = 'blue'
    elif g > 0: zone = 'lightblue'
    else: zone = 'gray'
    gap_rows.append({'cat': c, 'supply': supply[c], 'demand': demand[c],
                     'gap': g, 'eff': eff[c], 'zone': zone})

# ===== 价格带内：供给/需求/效率 =====
TIERS = [('<4k',0,4000,'学生'),('4-6.5k',4000,6500,'职场新人'),('6.5-9.5k',6500,9500,'创作者'),
         ('9.5-15k',9500,15000,'商务'),('>15k',15000,1e9,'旗舰玩家')]
tier_tab = {}
for tname, lo, hi, pname in TIERS:
    sub = lap[(lap['price'] >= lo) & (lap['price'] < hi)]
    if len(sub) == 0: continue
    ts = sub['sales'].sum(); ns = len(sub)
    rows = []
    for c in CATS:
        m = sub['cat_set'].apply(lambda s, c=c: c in s)
        n_ = int(m.sum()); s_ = float(sub.loc[m, 'sales'].sum())
        sp_ = round(n_ / ns * 100, 1); dm_ = round(s_ / ts * 100, 1)
        rows.append({'cat': c, 'supply': sp_, 'demand': dm_, 'gap': round(dm_ - sp_, 1),
                     'eff': round(dm_ / sp_, 2) if sp_ > 0 else None, 'sku': n_})
    tier_tab[tname] = {'name': pname, 'n': ns, 'sales': int(ts),
                       'avg_price': int(sub['price'].mean()), 'rows': rows}

# ===== 模型 A：控制价格后，卖点对销量的边际效应 =====
def ols(Xs, y):
    X = np.column_stack([np.ones(len(y))] + Xs)
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ b
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    return b, r2

FEATS = ['屏幕/显示','续航/电池','存储/内存','便携/重量','外观/颜值','接口/外设','服务/售后','价格/补贴','品牌/信任']
Xa = [lap['log_price'].values, lap['n_cat'].values.astype(float)]
for c in FEATS:
    Xa.append(lap['cat_set'].apply(lambda s, c=c: int(c in s)).values.astype(float))
ba, r2a = ols(Xa, lap['log_sales'].values)
coefA = [{'name':'价格(对数)','coef':round(float(ba[1]),3)}] + \
        [{'name':'卖点数量','coef':round(float(ba[2]),3)}] + \
        [{'name':c,'coef':round(float(ba[3+i]),3)} for i,c in enumerate(FEATS)]

bb, r2b = ols([np.log1p(lap['cmt'].values)], lap['log_sales'].values)

# ===== 模型 B：匹配分（产品卖点 ⊂ 该价位"有效卖点"集合）=====
# 用价格带内 eff>1 的卖点作为"该价位有效卖点"
def eff_set(tier):
    return {r['cat'] for r in tier_tab[tier]['rows'] if r['eff'] and r['eff'] > 1.0}
def match_score(cat_set, tier):
    s = eff_set(tier)
    if not s: return 0.0
    return round(len(cat_set & s) / len(s) * 100, 1)

lap['tier'] = lap['price'].apply(lambda p: '<4k' if p<4000 else ('4-6.5k' if p<6500 else
                          ('6.5-9.5k' if p<9500 else ('9.5-15k' if p<15000 else '>15k'))))
lap['match'] = lap.apply(lambda r: match_score(r['cat_set'], r['tier']), axis=1)
# 验证：匹配分与销量是否正相关
corr_match = float(np.corrcoef(lap['match'], lap['log_sales'])[0,1])

print('SKU %d | 供给(SKU份额) vs 需求(销量份额)' % N_SKU)
for g in sorted(gap_rows, key=lambda x: -(x['gap'] or 0)):
    print(f"  {g['cat']:12s} 供给{g['supply']:6.2f}% 需求{g['demand']:6.2f}% 缺口{g['gap']:+7.2f} 效率{g['eff']} {g['zone']}")
print('\n模型A R2=%.3f | 模型B(评论) R2=%.3f' % (r2a, r2b))
for c in coefA: print('   %-12s %+.3f' % (c['name'], c['coef']))
print('\n匹配分与 log销量 相关 r=%.3f' % corr_match)

# ===== 畅销机画像 vs 全市场画像 =====
def profile(sub, cats=CATS):
    n = len(sub)
    out = {}
    for c in cats:
        m = sub['cat_set'].apply(lambda s, c=c: c in s)
        out[c] = round(m.mean() * 100, 1)
    return out, n
prof_all, n_all = profile(lap)
prof_top = {}
for tname, lo, hi, pname in TIERS:
    sub = lap[(lap['price'] >= lo) & (lap['price'] < hi)]
    if len(sub) < 10: continue
    q = sub['sales'].quantile(0.8)
    top = sub[sub['sales'] >= q]
    pa, _ = profile(top)
    prof_top[tname] = {'name': pname, 'n': int(len(top)), 'prof': pa}

overall_top, n_top = profile(lap[lap['sales'] >= lap['sales'].quantile(0.8)])
lift = {c: round(overall_top[c] / prof_all[c], 2) if prof_all[c] > 0 else None for c in CATS}

# ===== 预测模型参数：匹配分 → 销量 =====
tier_med = {t: int(lap[lap['tier']==t]['sales'].median()) for t in tier_tab}
Xs = np.log(lap['match'].replace(0, np.nan).fillna(0.1).values.reshape(-1,1))
bm, r2m = ols([Xs[:,0]], lap['log_sales'].values)
elastic = round(float(bm[1]), 3)

print('\n畅销机(各价位 Top20%%)画像 vs 全市场：')
for c in CATS:
    print(f"  {c:12s} 全市场 {prof_all[c]:5.1f}%  畅销机 {overall_top[c]:5.1f}%  lift {lift[c]}")
print('\n匹配分弹性 b=%.3f  R2=%.3f' % (elastic, r2m))
print('各价位中位销量：', tier_med)

OUT = {'supply':supply,'demand':demand,'eff':eff,'gap_rows':gap_rows,
       'tier_tab':tier_tab,'eff_sets':{t:sorted(eff_set(t)) for t in tier_tab},
       'prof_all':prof_all,'prof_top':prof_top,'overall_top':overall_top,'lift':lift,
       'tier_med':tier_med,'elastic':elastic,'r2_match':round(float(r2m),3),
       'modelA':{'r2':round(float(r2a),3),'n':int(N_SKU),'coef':coefA},
       'modelB':{'r2':round(float(r2b),3)},
       'corr_match':round(corr_match,3),
       'meta':{'sku':int(N_SKU),'sales':int(TOT_SALES),
               'median_price':int(lap['price'].median()),
               'price_min':int(lap['price'].min()),'price_max':int(lap['price'].max())}}
json.dump(OUT, open('match.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('\nsaved match.json')
