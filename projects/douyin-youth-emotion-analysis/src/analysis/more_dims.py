# -*- coding: utf-8 -*-
"""补充维度：年度趋势 / 互动结构 / 供给-讨论错配 / 关键词效率 / 作者集中度 /
   时长 / 话题标签 / 内容生命周期 / 情绪共现 / 评论形态"""
import pandas as pd, numpy as np, re
from collections import Counter
from itertools import combinations
pd.set_option('display.width', 260)

BASE = '.'
v = pd.read_pickle(BASE + 'v.pkl')
c = pd.read_pickle(BASE + 'c.pkl')
NEG9 = ['焦虑','内耗','抑郁低落','压力疲惫','孤独疏离','迷茫无意义','愤怒破防','经济焦虑','婚恋家庭']
POS2 = ['治愈向上','自我成长']

v['dt'] = pd.to_datetime(v['发布时间'], errors='coerce')
c['dt'] = pd.to_datetime(c['评论时间'], errors='coerce')
v['y'] = v['dt'].dt.year
c['y'] = c['dt'].dt.year
v['互动总量'] = v['点赞数'].fillna(0)+v['评论数'].fillna(0)+v['收藏数'].fillna(0)+v['分享数'].fillna(0)

OUT = {}

# ---------- 1. 年度趋势 ----------
print('='*72); print('【1】年度趋势：情绪结构是否随时间变化')
cl = c[c['y'] >= 2023]
rows = []
for y, g in cl.groupby('y'):
    rows.append({'年份': int(y), '评论数': len(g),
                 '负向%': round(g['情绪主类'].isin(NEG9).mean()*100,1),
                 '治愈成长%': round(g['情绪主类'].isin(POS2).mean()*100,1),
                 '未分类%': round((g['情绪主类']=='未分类').mean()*100,1)})
cy = pd.DataFrame(rows); cy['净指数'] = (cy['治愈成长%']-cy['负向%']).round(1)
print(cy.to_string(index=False))
print('\n— 分情绪年度占比变化（评论侧, %）—')
piv = cl.pivot_table(index='情绪主类', columns='y', values='评论时间', aggfunc='count')
piv = (piv / piv.sum() * 100).round(1)
piv = piv.loc[piv.mean(axis=1).sort_values(ascending=False).index]
print(piv.to_string())
OUT['年度趋势'] = cy
OUT['情绪年度占比'] = piv.reset_index()

# ---------- 2. 互动结构指纹 ----------
print('\n' + '='*72); print('【2】互动结构指纹：各情绪的点赞/评论/收藏/分享构成')
g = v.groupby('情绪主类').agg(
    视频数=('点赞数','size'), 总点赞=('点赞数','sum'), 总评论=('评论数','sum'),
    总收藏=('收藏数','sum'), 总分享=('分享数','sum')).fillna(0)
g = g[g['视频数'] >= 50]
g['评论率%'] = (g['总评论']/g['总点赞']*100).round(2)
g['收藏率%'] = (g['总收藏']/g['总点赞']*100).round(2)
g['分享率%'] = (g['总分享']/g['总点赞']*100).round(2)
g['互动结构'] = g.apply(lambda r: '评论%.1f:收藏%.1f:分享%.1f' % (r['评论率%'],r['收藏率%'],r['分享率%']), axis=1)
print(g[['视频数','评论率%','收藏率%','分享率%']].sort_values('评论率%', ascending=False).to_string())
print('\n全站基准: 评论率%.2f%% 收藏率%.2f%% 分享率%.2f%%' % (
    v['评论数'].sum()/v['点赞数'].sum()*100, v['收藏数'].sum()/v['点赞数'].sum()*100, v['分享数'].sum()/v['点赞数'].sum()*100))
OUT['互动结构'] = g.reset_index()

# ---------- 3. 供给-讨论错配全景 ----------
print('\n' + '='*72); print('【3】供给—讨论错配：视频占比 vs 评论占比')
vv = v['情绪主类'].value_counts(); vv = vv/vv.sum()*100
cv = c['情绪主类'].value_counts(); cv = cv/cv.sum()*100
m = pd.DataFrame({'视频供给%': vv.round(1), '评论讨论%': cv.round(1)}).fillna(0)
m['倍数'] = (m['评论讨论%']/m['视频供给%']).round(2)
m = m[(m['视频供给%'] > 0.5)]
m['位次差'] = m['视频供给%'].rank(ascending=False).astype(int) - m['评论讨论%'].rank(ascending=False).astype(int)
print(m.sort_values('倍数', ascending=False).to_string())
OUT['错配'] = m.reset_index().rename(columns={'index':'情绪'})

# ---------- 4. 关键词效率 ----------
print('\n' + '='*72); print('【4】采集关键词：供给量 × 传播效率')
kw = v.groupby('命中关键词').agg(
    视频数=('点赞数','size'), 平均点赞=('点赞数','mean'),
    平均评论=('评论数','mean'), 平均互动=('互动总量','mean')).round(0)
kw = kw[kw['视频数'] >= 25].sort_values('平均互动', ascending=False)
print(kw.to_string())
print('\n— 四象限（以视频数中位数与平均互动中位数分界）—')
a, b = kw['视频数'].median(), kw['平均互动'].median()
def quad(r):
    return '高热低供给' if r['平均互动']>=b and r['视频数']<a else ('高供给高热' if r['平均互动']>=b else ('高供给低热' if r['视频数']>=a else '低供给低热'))
kw['象限'] = kw.apply(quad, axis=1)
for q in ['高热低供给','高供给高热','高供给低热','低供给低热']:
    print('\n[%s]' % q, ' '.join(kw[kw['象限']==q].index.tolist()))
OUT['关键词效率'] = kw.reset_index()

# ---------- 5. 作者集中度 ----------
print('\n' + '='*72); print('【5】供给侧集中度')
au = v['作者昵称'].dropna()
print('视频总数 %d，涉及作者 %d 位' % (len(v), au.nunique()))
top = v.groupby('作者昵称').agg(作品数=('点赞数','size'), 总互动=('互动总量','sum')).sort_values('总互动', ascending=False)
print('Top10 作者:'); print(top.head(10).to_string())
tot = top['总互动'].sum()
for n in [10, 20, 50, 100]:
    print('  前 %3d 位作者占总互动 %.1f%%' % (n, top.head(n)['总互动'].sum()/tot*100))
print('  作者作品数分布: 1条 %d 位 / 2-3条 %d 位 / 4条以上 %d 位' % (
    (top['作品数']==1).sum(), top['作品数'].between(2,3).sum(), (top['作品数']>=4).sum()))
OUT['作者'] = top.head(20).reset_index()

# ---------- 6. 时长 × 情绪 ----------
print('\n' + '='*72); print('【6】视频时长 × 传播效率')
v['时长段'] = pd.cut(v['时长秒'], [0,15,30,60,120,300,9999],
                     labels=['≤15s','16-30s','31-60s','61-120s','121-300s','>300s'])
du = v.groupby('时长段', observed=True).agg(
    视频数=('点赞数','size'), 平均点赞=('点赞数','mean'), 平均评论=('评论数','mean'),
    平均互动=('互动总量','mean')).round(0)
print(du.to_string())
print('\n— 各类情绪的平均时长(s) —')
print(v.groupby('情绪主类')['时长秒'].mean().round(1).sort_values(ascending=False).to_string())
OUT['时长'] = du.reset_index()

# ---------- 7. 话题标签 ----------
print('\n' + '='*72); print('【7】话题标签')
tags = Counter()
for s in v['话题标签'].dropna():
    for t in re.findall(r'#([^\s#]+)', str(s)):
        tags[t.strip()] += 1
print('标签总出现 %d 次，去重 %d 个' % (sum(tags.values()), len(tags)))
print('TOP30 标签:')
for t, n in tags.most_common(30): print('   #%-18s %4d' % (t, n))
v['标签数'] = v['话题标签'].dropna().apply(lambda s: len(re.findall(r'#([^\s#]+)', str(s))))
print('\n单条视频标签数: 均值 %.1f 中位 %.0f' % (v['标签数'].mean(), v['标签数'].median()))
print('标签数与平均互动:')
print(v.groupby(pd.cut(v['标签数'],[-1,0,2,5,10,100]), observed=True)['互动总量'].mean().round(0).to_string())
OUT['标签'] = pd.DataFrame(tags.most_common(40), columns=['标签','出现次数'])

# ---------- 8. 内容生命周期 ----------
print('\n' + '='*72); print('【8】内容生命周期：发布 → 被评论的时滞')
cc = c.merge(v[['视频ID','发布时间']].rename(columns={'发布时间':'视频发布时间'}),
             left_on='所属视频ID', right_on='视频ID', how='inner')
cc['视频发布时间'] = pd.to_datetime(cc['视频发布时间'], errors='coerce')
cc['lag'] = (cc['dt'] - cc['视频发布时间']).dt.total_seconds()/86400
cc = cc[(cc['lag'] >= 0) & (cc['lag'] <= 1500)]
print('可匹配样本 %d 条' % len(cc))
bins = [0,1,3,7,30,90,365,1500]
lab = ['当天','1-3天','4-7天','8-30天','31-90天','91-365天','1年以上']
cc['lag段'] = pd.cut(cc['lag'], bins, labels=lab)
lc = cc.groupby('lag段', observed=True).agg(评论数=('lag','size'), 平均点赞=('点赞数','mean')).round(0)
lc['占比%'] = (lc['评论数']/lc['评论数'].sum()*100).round(1)
print(lc.to_string())
print('\n中位数时滞: %.1f 天' % cc['lag'].median())
OUT['生命周期'] = lc.reset_index()

# ---------- 9. 情绪共现 ----------
print('\n' + '='*72); print('【9】情绪共现（视频侧多标签）')
co = Counter()
for s in v['情绪标签'].dropna():
    ps = [p.strip() for p in str(s).split('/') if p.strip() and p.strip() != '未分类']
    for a, b in combinations(sorted(set(ps)), 2):
        co[(a, b)] += 1
print('有次情绪的视频 %d 条；共现对 TOP20:' % v[v['情绪标签'].notna() & v['情绪标签'].astype(str).str.contains('/')].shape[0])
for (a, b), n in co.most_common(20): print('   %-8s × %-8s %4d' % (a, b, n))
OUT['共现'] = pd.DataFrame([{'情绪A':a,'情绪B':b,'共现条数':n} for (a,b),n in co.most_common(25)])

# ---------- 10. 评论形态 ----------
print('\n' + '='*72); print('【10】评论形态：长度 / 回复 / 点赞')
c['len'] = c['评论内容'].fillna('').astype(str).str.len()
cl2 = c[c['情绪主类'] != '未分类']
cf = cl2.groupby('情绪主类').agg(
    评论数=('len','size'), 平均字数=('len','mean'),
    平均点赞=('点赞数','mean'), 平均回复=('回复数','mean')).round(1)
cf = cf[cf['评论数'] >= 500].sort_values('平均字数', ascending=False)
print(cf.to_string())
print('\n全站: 平均字数 %.1f 平均点赞 %.0f 平均回复 %.1f' % (c['len'].mean(), c['点赞数'].mean(), c['回复数'].mean()))
print('\n— 高赞评论（TOP10）的情绪与内容 —')
ht = c.nlargest(10, '点赞数')[['点赞数','情绪主类','评论内容','IP属地']]
for _, r in ht.iterrows():
    print('   %9d [%s] %s' % (r['点赞数'], r['情绪主类'], str(r['评论内容'])[:40]))
OUT['评论形态'] = cf.reset_index()

with pd.ExcelWriter(BASE + '补充维度分析.xlsx', engine='openpyxl') as w:
    for k, df in OUT.items():
        df.to_excel(w, sheet_name=k[:30], index=False)
print('\nsaved ->', BASE + '补充维度分析.xlsx')
