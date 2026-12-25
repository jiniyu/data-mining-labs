# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, json, re
from collections import Counter

FP = ".抖音年轻人情绪数据.xlsx"
df = pd.read_excel(FP, sheet_name='01_视频明细')
N = len(df)
print("N =", N)

# 基本列
for c in ['情绪主类','情绪极性','所属情绪簇','发布年月']:
    print("\n==",c,"==")
    print(df[c].value_counts(dropna=False).head(20).to_string())

# 播放数是否可用
print("\n播放数 non-zero:", (df['播放数']>0).sum(), "of", N)
print("互动总量 describe:\n", df['互动总量'].describe().to_string())

# 解析小时 / 星期
df['dt'] = pd.to_datetime(df['发布时间'], errors='coerce')
df['hour'] = df['dt'].dt.hour
df['dow'] = df['dt'].dt.dayofweek  # 0=Mon
df['is_weekend'] = df['dow'].isin([5,6])
print("\n解析到时间的条数:", df['dt'].notna().sum())

# 小时分布
print("\n== 各小时 视频数 / 平均互动 / 负向占比 ==")
g = df.groupby('hour').agg(n=('视频ID','size'), eng=('互动总量','mean'),
    neg=('情绪极性', lambda s:(s=='负向').mean()*100)).round(1)
print(g.to_string())

# 星期分布
print("\n== 星期(0=一..6=日) 视频数 / 平均互动 / 负向占比 ==")
gd = df.groupby('dow').agg(n=('视频ID','size'), eng=('互动总量','mean'),
    neg=('情绪极性', lambda s:(s=='负向').mean()*100)).round(1)
print(gd.to_string())

# 情绪主类 x 互动 / 极性
print("\n== 情绪主类 互动与极性 ==")
gm = df.groupby('情绪主类').agg(n=('视频ID','size'), eng=('互动总量','mean'),
    score=('情绪得分','mean'),
    neg=('情绪极性', lambda s:(s=='负向').mean()*100),
    pos=('情绪极性', lambda s:(s=='正向').mean()*100)).round(1).sort_values('n',ascending=False)
print(gm.to_string())

# 情绪簇 画像
print("\n== 所属情绪簇 画像 ==")
gc = df.groupby('所属情绪簇').agg(n=('视频ID','size'), eng=('互动总量','mean'),
    score=('情绪得分','mean'),
    peak_hour=('hour', lambda s: s.mode().iloc[0] if len(s.dropna()) else np.nan),
    neg=('情绪极性', lambda s:(s=='负向').mean()*100)).round(1).sort_values('n',ascending=False)
print(gc.to_string())

# 各情绪簇 主导情绪主类 + Top关键词/话题
print("\n== 每个情绪簇：主导情绪主类 / Top话题标签 / Top命中关键词 ==")
for cl, sub in df.groupby('所属情绪簇'):
    top_main = sub['情绪主类'].value_counts().head(3)
    tags = Counter()
    for t in sub['话题标签'].dropna():
        for tk in re.findall(r'#\S+', str(t)):
            tags[tk]+=1
    kws = Counter()
    for k in sub['命中关键词'].dropna():
        for kk in str(k).split('/'):
            kk=kk.strip()
            if kk: kws[kk]+=1
    print(f"\n--- {cl} (n={len(sub)}) ---")
    print("  主导情绪主类:", dict(top_main))
    print("  Top话题:", tags.most_common(8))
    print("  Top关键词:", kws.most_common(8))
