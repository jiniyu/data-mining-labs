# -*- coding: utf-8 -*-
"""供需趋势 + 需求结构 + 预测模型系数（全部从数据真算）"""
import pandas as pd, numpy as np, json, warnings
warnings.filterwarnings('ignore')

FP = ".抖音年轻人情绪数据.xlsx"
df = pd.read_excel(FP, sheet_name='01_视频明细')
df['dt'] = pd.to_datetime(df['发布时间'], errors='coerce')
df['hour'] = df['dt'].dt.hour
df['q'] = df['dt'].dt.to_period('Q').astype(str)
df['eng'] = df['互动总量'].astype(float)
df['logeng'] = np.log1p(df['eng'])
df = df[df['eng'] > 0].copy()          # 去掉 0 互动（无法计算相对表现）
df['cat'] = df['情绪主类'].replace({'未分类': '其他', '无关内容': '其他'})

def slot(h):
    if pd.isna(h): return None
    if 0 <= h <= 6: return '深夜 0-6'
    if 7 <= h <= 17: return '白天 7-17'
    return '傍晚 18-23'
df['slot'] = df['hour'].apply(slot)
df = df[df['slot'].notna()].copy()

N = len(df)
# ============ 1. 24 小时 供给 vs 需求 ============
tot_e = df['eng'].sum()
hours = []
for h in range(24):
    s = df[df['hour'] == h]
    hours.append({'h': h, 'supply': int(len(s)),
                  'supply_share': round(len(s) / len(df) * 100, 2),
                  'demand_share': round(float(s['eng'].sum() / tot_e * 100), 2),
                  'eng': round(float(s['eng'].mean()), 0)})

# ============ 2. 供需缺口矩阵（时段 × 情绪簇）============
CLS = ['核心情绪', '现实压力', '负面状态', '态度选择', '治愈调节']
df['cl'] = df['所属情绪簇'].where(df['所属情绪簇'].isin(CLS), '混合簇')

def cell_stats(group_col, order):
    """供给份额 = 条数占比；需求份额 = 互动总量占比；缺口 = 需求 - 供给"""
    tot_n, tot_e = len(df), df['eng'].sum()
    rows = []
    for g in order:
        s = df[df[group_col] == g]
        if len(s) == 0: continue
        sn = len(s) / tot_n * 100
        de = s['eng'].sum() / tot_e * 100
        rows.append({'name': g, 'n': int(len(s)), 'supply': round(sn, 2),
                     'demand': round(de, 2), 'gap': round(de - sn, 2),
                     'avg_eng': int(s['eng'].mean())})
    return rows

slot_rows = cell_stats('slot', ['深夜 0-6', '白天 7-17', '傍晚 18-23'])
cluster_rows = cell_stats('cl', CLS + ['混合簇'])

# 热力图：时段 × 聚簇 的平均互动（需求强度）与供给条数
heat_gap, heat_supply, heat_eng = [], [], []
for i, sl in enumerate(['深夜 0-6', '白天 7-17', '傍晚 18-23']):
    for j, cl in enumerate(CLS):
        s = df[(df['slot'] == sl) & (df['cl'] == cl)]
        if len(s) < 3:
            heat_gap.append([i, j, None]); heat_supply.append([i, j, 0]); heat_eng.append([i, j, None]); continue
        sn = len(s) / len(df[df['slot'] == sl]) * 100
        de = s['eng'].sum() / df[df['slot'] == sl]['eng'].sum() * 100
        heat_gap.append([i, j, round(de - sn, 1)])
        heat_supply.append([i, j, int(len(s))])
        heat_eng.append([i, j, int(s['eng'].mean())])

# ============ 3. 互动结构 → 需求类型 ============
df['like_r'] = df['点赞数'] / df['eng']
df['cmt_r'] = df['评论数'] / df['eng']
df['fav_r'] = df['收藏数'] / df['eng']
df['shr_r'] = df['分享数'] / df['eng']

def persona(row):
    m = row['情绪主类']; kw = str(row.get('命中关键词', ''))
    if m in ('孤独疏离', '抑郁低落', '愤怒破防') or any(k in kw for k in ['深夜emo', '孤独', '破防', '社恐']): return '夜行孤岛者'
    if m == '内耗' or '精神内耗' in kw: return '精神内耗者'
    if m in ('婚恋家庭', '经济焦虑'): return '被推着走的人'
    if m in ('学业职场', '压力疲惫'): return '赶路打工人'
    if m == '躺平摆烂': return '佛系发疯人'
    return '向上生长者'
df['persona'] = df.apply(persona, axis=1)

PERSONAS = ['夜行孤岛者', '赶路打工人', '精神内耗者', '向上生长者', '佛系发疯人', '被推着走的人']
persona_rows = []
for p in PERSONAS:
    s = df[df['persona'] == p]
    persona_rows.append({
        'name': p, 'n': int(len(s)),
        'eng': int(s['eng'].mean()),
        'top_cat': str(s['cat'].value_counts().index[0]),
        'neg': round((s['情绪极性'] == '负向').mean() * 100, 1),
        'night': round((s['slot'] == '深夜 0-6').mean() * 100, 1),
        'like': round(s['like_r'].mean() * 100, 1),
        'cmt': round(s['cmt_r'].mean() * 100, 1),
        'fav': round(s['fav_r'].mean() * 100, 1),
        'shr': round(s['shr_r'].mean() * 100, 1),
    })

# 需求类型判定：看四类互动占比相对全站基准的"偏离强度"，而非绝对高低
g_like = df['like_r'].mean() * 100; g_cmt = df['cmt_r'].mean() * 100
g_fav = df['fav_r'].mean() * 100;  g_shr = df['shr_r'].mean() * 100
def need_type(r):
    lf = {'share': r['shr'] / g_shr, 'fav': r['fav'] / g_fav, 'cmt': r['cmt'] / g_cmt}
    k = max(lf, key=lf.get)
    label = {'share': '身份表达型 · 转发替我说', 'fav': '实用工具型 · 先存下会用',
             'cmt': '表达共鸣型 · 有话要说'}[k]
    return label, round(lf[k], 2)
for r in persona_rows:
    r['need'], r['need_lift'] = need_type(r)

# ============ 4. 季度趋势：供给量与结构变化 ============
q = df.groupby('q').agg(n=('eng', 'size'), eng=('eng', 'mean'), neg=('情绪极性', lambda x: (x == '负向').mean() * 100)).reset_index()
q = q[q['n'] >= 20]     # 样本太少的季度不展示，避免噪声
quarters = [{'q': r['q'], 'n': int(r['n']), 'eng': int(r['eng']), 'neg': round(float(r['neg']), 1)} for _, r in q.iterrows()]

# 各簇在季度中的供给份额变化（看供给怎么变）
qt = df.pivot_table(index='q', columns='cl', values='eng', aggfunc='size').fillna(0)
qt = qt.loc[[x['q'] for x in quarters]]
qshare = []
for c in CLS:
    qshare.append({'name': c, 'data': [round(float(qt.loc[qq, c]) / float(qt.loc[qq].sum()) * 100, 1) for qq in qt.index]})

# ============ 5. 预测模型：乘法主效应（可从数据直接导出到前端） ============
# 口径：log(1+互动) 的组均值 → 倍率。基准=全站几何均值，避免基准类混乱
gmean_log = df['logeng'].mean()
gmean = float(np.expm1(gmean_log))
cats = df['cat'].value_counts()
keep_cats = list(cats[cats >= 25].index)
d = df[df['cat'].isin(keep_cats)].copy()

def mult(col, order=None):
    m = d.groupby(col)['logeng'].mean()
    out = {k: round(float(np.exp(v - gmean_log)), 3) for k, v in m.items()}
    return {k: out[k] for k in (order or out.keys()) if k in out}

slot_mult = mult('slot', ['深夜 0-6', '白天 7-17', '傍晚 18-23'])
pol_mult = mult('情绪极性', ['负向', '中性', '正向', '混合'])
cat_mult = mult('cat')

# 模型预测值（log 空间加性 = 倍率相乘），用于评估解释力
pred_log = (gmean_log
            + d['slot'].map(lambda x: np.log(slot_mult.get(x, 1.0)))
            + d['情绪极性'].map(lambda x: np.log(pol_mult.get(x, 1.0)))
            + d['cat'].map(lambda x: np.log(cat_mult.get(x, 1.0))))
y = d['logeng'].values
ss_res = ((y - pred_log.values) ** 2).sum(); ss_tot = ((y - y.mean()) ** 2).sum()
r2 = 1 - ss_res / ss_tot
rmse = float(np.sqrt(ss_res / len(y)))

# 单元层：竞争密度净效应（先剔除时段/情绪的边际影响，避免混淆变量）
cell = df.groupby(['slot', 'cat']).agg(n=('eng', 'size'), ml=('logeng', 'mean'),
                                       med=('eng', 'median')).reset_index()
cell = cell[cell['n'] >= 5].copy()
cell['share'] = cell['n'] / cell['n'].sum() * 100
cell['ml_adj'] = cell['ml'] - cell['slot'].map(d.groupby('slot')['logeng'].mean()) \
                             - cell['cat'].map(d.groupby('cat')['logeng'].mean()) + gmean_log
if len(cell) >= 8:
    b1, b0 = np.polyfit(cell['share'], cell['ml_adj'], 1)
    corr = float(np.corrcoef(cell['share'], cell['ml_adj'])[0, 1])
else:
    b1, b0, corr = 0.0, 0.0, 0.0

# 单元层真实分位（给前端做"预测带"）
cell_band = {}
for _, row in cell.iterrows():
    s = df[(df['slot'] == row['slot']) & (df['cat'] == row['cat'])]['eng']
    cell_band[row['slot'] + '|' + row['cat']] = {
        'p25': int(s.quantile(.25)), 'p75': int(s.quantile(.75)),
        'med': int(s.median()), 'share': round(float(row['share']), 2), 'n': int(row['n'])}

best_cat = max([c for c in cat_mult if c != '其他'], key=lambda k: cat_mult[k])
lift_vs_mean = round(float(np.exp(gmean_log + np.log(cat_mult[best_cat])) / df['eng'].mean()), 2)

# 主类 × 小时 的真实曲线（前端拖动时看"需求曲线 vs 供给曲线"）
cat_hour = {}
for c in keep_cats:
    arr = []
    for h in range(24):
        ss = df[(df['cat'] == c) & (df['hour'] == h)]
        arr.append({'h': h, 'n': int(len(ss)),
                    'geo': int(np.expm1(ss['logeng'].mean())) if len(ss) >= 3 else None})
    cat_hour[c] = arr

# 凌晨 1-2 点窗口：供给稀缺但互动不弱的"效率窗口"
w12 = df[df['hour'].isin([1, 2])]
w12_stat = {'n': int(len(w12)), 'supply_share': round(len(w12) / len(df) * 100, 2),
            'demand_share': round(float(w12['eng'].sum() / tot_e * 100), 2),
            'eng': int(w12['eng'].mean())}

# ============ 6. 按年供给结构（份额，不受互动删失影响）============
df['year'] = df['dt'].dt.year
years = [int(y) for y in sorted(df['year'].dropna().unique()) if (df['year'] == y).sum() >= 60]
yr_tab = df[df['year'].isin(years)].pivot_table(index='year', columns='cl', aggfunc='size', fill_value=0)
yshare = [{'name': c, 'data': [round(float(yr_tab.loc[y, c]) / float(yr_tab.loc[y].sum()) * 100, 1) for y in years]}
          for c in CLS]
yr_n = [{'y': int(y), 'n': int((df['year'] == y).sum())} for y in years]

OUT = {
    'N': N, 'hours': hours, 'slot_rows': slot_rows, 'cluster_rows': cluster_rows,
    'heat_gap': heat_gap, 'heat_supply': heat_supply, 'heat_eng': heat_eng,
    'personas': persona_rows, 'quarters': quarters, 'qshare': qshare,
    'years': years, 'yshare': yshare, 'yr_n': yr_n,
    'model': {'r2': round(float(r2), 3), 'rmse': round(rmse, 3), 'n': int(len(d)),
              'slot': slot_mult, 'pol': pol_mult, 'cat_mult': cat_mult,
              'gmean': int(gmean), 'sample_mean': int(df['eng'].mean()),
              'supply_beta': round(float(b1), 4), 'supply_corr': round(corr, 3),
              'cell_n': int(len(cell)), 'cell_band': cell_band,
              'best_cat': best_cat, 'lift': lift_vs_mean,
              'cats': keep_cats, 'cat_hour': cat_hour, 'w12': w12_stat},
    'global_ratio': {'like': round(g_like, 1), 'cmt': round(g_cmt, 1), 'fav': round(g_fav, 1), 'shr': round(g_shr, 1)},
    'raw': {'mean_eng': int(df['eng'].mean()), 'med_eng': int(df['eng'].median())}
}
json.dump(OUT, open('trend.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('N(有效) =', N, '| 覆盖季度 >=20 条:', len(quarters))
print('\n[供需] 时段：')
for r in slot_rows: print(f"  {r['name']:10s} 供给{r['supply']:5.1f}% 需求{r['demand']:5.1f}% 缺口{r['gap']:+6.1f} 均互动{r['avg_eng']:,}")
print('\n[供需] 情绪簇：')
for r in cluster_rows: print(f"  {r['name']:8s} 供给{r['supply']:5.1f}% 需求{r['demand']:5.1f}% 缺口{r['gap']:+6.1f} 均互动{r['avg_eng']:,}")
print('\n[需求结构]  全站均值 赞%.1f 评%.1f 藏%.1f 享%.1f' % (g_like, g_cmt, g_fav, g_shr))
for r in persona_rows: print(f"  {r['name']:8s} n={r['n']:4d} 赞{r['like']:4.1f} 评{r['cmt']:4.1f} 藏{r['fav']:4.1f} 享{r['shr']:4.1f} -> {r['need']} (x{r['need_lift']})")
print('\n[模型] R2=', round(r2,3), 'RMSE=', round(rmse,3), 'n=', len(d), '几何均值', int(gmean), '算术均值', int(df['eng'].mean()))
print('  时段倍率:', slot_mult)
print('  极性倍率:', pol_mult)
print('  竞争密度净效应 beta=', round(float(b1),4), 'corr=', round(corr,3), '单元数', len(cell))
print('  最优主类', best_cat, 'x', cat_mult[best_cat], '| 相对算术均值 lift', lift_vs_mean)
print('  凌晨1-2点窗口:', w12_stat)
print('\n[年度供给结构]')
for s in yshare: print('  ', s['name'], s['data'])
print('  年度样本:', yr_n)
print('\n[季度]')
for r in quarters: print(f"  {r['q']} n={r['n']:4d} 均互动{r['eng']:>8,} 负向{r['neg']:5.1f}%")
print('\n[供给结构按季度前3/后3]')
for s in qshare: print('  ', s['name'], s['data'][:3], '...', s['data'][-3:])
print('\n[主类倍率]', dict(sorted(cat_mult.items(), key=lambda kv: -kv[1])))
print('\n[小时] 供给/均互动:')
for x in hours: print(f"  {x['h']:2d}点 n={x['supply']:3d} 均互动={x['eng']:>9,.0f}")
print('\n[热力缺口] 行=时段 列=簇')
for i,sl in enumerate(['深夜','白天','傍晚']):
    print(' ', sl, [ (heat_gap[i*5+j][2], heat_supply[i*5+j][2]) for j in range(5)])
print('  簇顺序:', CLS)
