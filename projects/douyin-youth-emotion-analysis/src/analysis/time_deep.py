# -*- coding: utf-8 -*-
"""时间维度细分：工作日 / 周末 / 法定节假日 / 节前后 / 24h×日型 / 情绪节律"""
import pandas as pd, numpy as np
from collections import Counter
pd.set_option('display.width', 250)

c = pd.read_pickle('.')
v = pd.read_pickle('.')
c['dt'] = pd.to_datetime(c['评论时间'], errors='coerce')
c = c[c['dt'].notna()].copy()
c['date'] = c['dt'].dt.date
c['h'] = c['dt'].dt.hour
c['dow'] = c['dt'].dt.dayofweek  # 0=Mon
NEG9 = ['焦虑','内耗','抑郁低落','压力疲惫','孤独疏离','迷茫无意义','愤怒破防','经济焦虑','婚恋家庭']
POS2 = ['治愈向上','自我成长']

# ---- 法定节假日（放假区间）----
HOL = []
def add(a, b, name):
    HOL.append((pd.Timestamp(a).date(), pd.Timestamp(b).date(), name))
add('2024-01-01','2024-01-01','元旦'); add('2024-02-10','2024-02-17','春节'); add('2024-04-04','2024-04-06','清明')
add('2024-05-01','2024-05-05','五一'); add('2024-06-08','2024-06-10','端午'); add('2024-09-15','2024-09-17','中秋')
add('2024-10-01','2024-10-07','国庆')
add('2025-01-01','2025-01-01','元旦'); add('2025-01-28','2025-02-04','春节'); add('2025-04-04','2025-04-06','清明')
add('2025-05-01','2025-05-05','五一'); add('2025-05-31','2025-06-02','端午'); add('2025-10-01','2025-10-08','国庆中秋')
add('2026-01-01','2026-01-03','元旦'); add('2026-02-15','2026-02-23','春节'); add('2026-04-04','2026-04-06','清明')
add('2026-05-01','2026-05-05','五一'); add('2026-06-19','2026-06-21','端午'); add('2026-09-25','2026-09-27','中秋')
add('2026-10-01','2026-10-07','国庆')

hol_dates, hol_name = set(), {}
for a, b, n in HOL:
    for d in pd.date_range(a, b).date:
        hol_dates.add(d); hol_name[d] = n
# 节前7天 / 节后7天
pre, post = set(), set()
for a, b, n in HOL:
    for d in pd.date_range(pd.Timestamp(a).date()-pd.Timedelta(days=7), pd.Timestamp(a).date()-pd.Timedelta(days=1)).date:
        pre.add(d)
    for d in pd.date_range(pd.Timestamp(b).date()+pd.Timedelta(days=1), pd.Timestamp(b).date()+pd.Timedelta(days=7)).date:
        post.add(d)

def daytype(d):
    if d in hol_dates: return '法定节假日'
    if d in pre: return '节前一周'
    if d in post: return '节后一周'
    if pd.Timestamp(d).dayofweek >= 5: return '周末'
    return '工作日'
c['日型'] = c['date'].apply(daytype)
c['节名'] = c['date'].map(lambda d: hol_name.get(d, ''))

def stat(g, name):
    n = len(g)
    if n == 0: return None
    neg = g['情绪主类'].isin(NEG9).mean()*100
    pos = g['情绪主类'].isin(POS2).mean()*100
    return {'分组': name, '评论数': n, '负向%': round(neg,1), '治愈成长%': round(pos,1),
            '净指数': round(pos-neg,1)}

print('='*70); print('一、日型 × 情绪（2024-2026 全样本）')
res = [stat(g, k) for k, g in c.groupby('日型')]
r = pd.DataFrame([x for x in res if x]).sort_values('净指数')
print(r.to_string(index=False))

print('\n二、星期 × 情绪')
WD = {0:'周一',1:'周二',2:'周三',3:'周四',4:'周五',5:'周六',6:'周日'}
res = [stat(g, WD[k]) for k, g in c.groupby('dow')]
print(pd.DataFrame(res).to_string(index=False))

print('\n三、分节日（仅法定节假日内部对比，样本≥300）')
hh = c[c['日型']=='法定节假日']
res = []
for k, g in hh.groupby('节名'):
    if len(g) >= 300: res.append(stat(g, k))
print(pd.DataFrame(res).sort_values('净指数').to_string(index=False))

print('\n四、重点节日 vs 同期工作日 的关键情绪对比')
KEY = ['婚恋家庭','抑郁低落','孤独疏离','焦虑','学业职场','经济焦虑','治愈向上']
base = c[c['日型']=='工作日']
rows = []
for fest in ['春节','国庆','国庆中秋','五一','元旦','中秋','端午','清明']:
    g = hh[hh['节名']==fest]
    if len(g) < 300: continue
    row = {'节日': fest, '样本': len(g)}
    for e in KEY:
        a = (g['情绪主类']==e).mean()*100
        b = (base['情绪主类']==e).mean()*100
        row[e] = '%.1f (%+.1f)' % (a, a-b)
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))
print('\n(括号内为相对工作日的差值, 百分点)')
print('工作日基准占比:', {e: round((base['情绪主类']==e).mean()*100,1) for e in KEY})

print('\n五、24h × 日型（负向占比%）')
piv = c.pivot_table(index='h', columns='日型', values='情绪主类',
                    aggfunc=lambda s: s.isin(NEG9).mean()*100).round(1)
piv['样本_工作日'] = c[c['日型']=='工作日'].groupby('h').size()
piv['样本_周末'] = c[c['日型']=='周末'].groupby('h').size()
print(piv.to_string())

print('\n六、各情绪的时段峰值（该情绪在各小时的占比分布，取最高3小时）')
TOP6 = ['抑郁低落','治愈向上','学业职场','焦虑','压力疲惫','婚恋家庭']
rows = []
for e in TOP6:
    sub = c[c['情绪主类']==e]
    dist = sub.groupby('h').size()/len(sub)*100
    top3 = dist.sort_values(ascending=False).head(3)
    base_dist = c.groupby('h').size()/len(c)*100
    rows.append({'情绪': e, '样本': len(sub),
                 '峰值时段': '/'.join('%dh' % i for i in top3.index),
                 '峰值占比': '/'.join('%.1f%%' % x for x in top3.values),
                 '相对基线': '/'.join('%+.1f' % (dist[i]-base_dist[i]) for i in top3.index)})
print(pd.DataFrame(rows).to_string(index=False))

print('\n七、月度节律（2025-2026，各月负向/治愈成长占比）')
c2 = c[c['dt']>='2025-01-01']
rows = []
for (y,m), g in c2.groupby([c2['dt'].dt.year, c2['dt'].dt.month]):
    rows.append({'年月': '%d-%02d'%(y,m), '样本': len(g),
                 '负向%': round(g['情绪主类'].isin(NEG9).mean()*100,1),
                 '治愈成长%': round(g['情绪主类'].isin(POS2).mean()*100,1)})
mr = pd.DataFrame(rows)
mr['净指数'] = (mr['治愈成长%']-mr['负向%']).round(1)
print(mr.sort_values('净指数').to_string(index=False))

print('\n八、月度 × 关键情绪（2025-2026）')
mm = c2.groupby(c2['dt'].dt.month)
rows = []
for m, g in mm:
    row = {'月份': '%d月'%m, '样本': len(g)}
    for e in ['婚恋家庭','学业职场','孤独疏离','经济焦虑','治愈向上','抑郁低落']:
        row[e] = round((g['情绪主类']==e).mean()*100, 1)
    rows.append(row)
print(pd.DataFrame(rows).to_string(index=False))

print('\n九、季节/学年节点（按自然季度，2025-2026）')
c2q = c2.copy(); c2q['q'] = c2q['dt'].dt.quarter
res = [stat(g, '%d季度'%k) for k, g in c2q.groupby('q')]
print(pd.DataFrame(res).to_string(index=False))

# 保存
c[['dt','date','h','dow','日型','节名','情绪主类','IP属地']].to_pickle('.')
