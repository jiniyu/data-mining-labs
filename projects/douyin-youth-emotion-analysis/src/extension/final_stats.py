# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, json, re
from collections import Counter

FP = ".抖音年轻人情绪数据.xlsx"
df = pd.read_excel(FP, sheet_name='01_视频明细')
df['dt'] = pd.to_datetime(df['发布时间'], errors='coerce')
df['hour'] = df['dt'].dt.hour
df['dow'] = df['dt'].dt.dayofweek
N=len(df)

def kw_set(row):
    s=set()
    for c in ['命中关键词','话题标签','命中情绪词','情绪标签']:
        v=row[c]
        if pd.isna(v): continue
        for k in re.split(r'[/#\s]+', str(v)):
            k=k.strip()
            if k: s.add(k)
    return s

df['kws']=df.apply(kw_set,axis=1)

# 全局
neg_pct = (df['情绪极性']=='负向').mean()*100
pos_pct = (df['情绪极性']=='正向').mean()*100
night = df[df['hour'].between(0,6)]
night_neg = (night['情绪极性']=='负向').mean()*100
evening = df[df['hour'].between(18,23)]
evening_neg = (evening['情绪极性']=='负向').mean()*100
day = df[df['hour'].between(7,17)]
day_neg = (day['情绪极性']=='负向').mean()*100

# 各情绪簇互动
cl_eng = df.groupby('所属情绪簇')['互动总量'].agg(['size','mean']).round(0)
neg_heal = df[df['所属情绪簇']=='核心情绪/负面状态/治愈调节']['互动总量'].mean()

main_eng = df.groupby('情绪主类').agg(n=('视频ID','size'),eng=('互动总量','mean')).round(0).sort_values('n',ascending=False)

# 红海 vs 蓝海 关键词饱和度（按命中关键词出现次数）
kwcount=Counter()
for s in df['kws']:
    for k in s: kwcount[k]+=1

# 六大人群定义（筛选）
def P(mask, name):
    sub=df[mask]
    return {
      'name':name,'n':int(len(sub)),
      'eng':float(round(sub['互动总量'].mean(),0)) if len(sub) else 0,
      'neg':float(round((sub['情绪极性']=='负向').mean()*100,1)) if len(sub) else 0,
      'night_share':float(round(sub['hour'].between(0,6).mean()*100,1)) if len(sub) else 0,
      'peak_hour':int(sub['hour'].mode().iloc[0]) if len(sub['hour'].dropna()) else None,
      'top_kw':[k for k,_ in Counter([k for s in sub['kws'] for k in s]).most_common(10)],
      'top_topic':[t for t,_ in Counter([t for v in sub['话题标签'].dropna() for t in re.findall(r'#\S+',str(v))]).most_common(8)],
    }

P1 = P(df['情绪主类'].isin(['孤独疏离','抑郁低落','愤怒破防']) |
       df['kws'].apply(lambda s: bool(s & {'深夜emo','孤独感','破防','社恐','年轻人抑郁','情绪崩溃'})),
       '夜行孤岛者（深夜 emo / 孤独）')
P2 = P(df['所属情绪簇'].isin(['现实压力','核心情绪/现实压力','态度选择/现实压力']) |
       df['情绪主类'].isin(['学业职场','压力疲惫','经济焦虑']) |
       df['kws'].apply(lambda s: bool(s & {'考研焦虑','找工作','消费降级','买房','催婚','年轻人就业'})),
       '赶路打工人（学业职场高压）')
P3 = P(df['情绪主类'].eq('内耗') |
       df['kws'].apply(lambda s: bool(s & {'精神内耗','内耗自救','情绪管理','自我和解'})) |
       df['所属情绪簇'].eq('核心情绪/负面状态/治愈调节'),
       '精神内耗者（内耗自救）')
P4 = P(df['所属情绪簇'].eq('治愈调节') |
       df['情绪主类'].isin(['治愈向上','自我成长']) |
       df['kws'].apply(lambda s: bool(s & {'情绪价值','年轻人治愈系','情绪稳定','治愈情绪'})),
       '向上生长者（治愈向往）')
P5 = P(df['所属情绪簇'].eq('态度选择') |
       df['情绪主类'].eq('躺平摆烂') |
       df['kws'].apply(lambda s: bool(s & {'反内卷','佛系','发疯','辞职','躺平','gapyear','年轻人佛系'})),
       '佛系发疯人（摆烂反卷）')
P6 = P(df['情绪主类'].isin(['婚恋家庭','经济焦虑']) |
       df['kws'].apply(lambda s: bool(s & {'催婚','买房','消费降级','年轻人婚恋'})),
       '被推着走的人（婚恋经济）')

out={
 'N':N,
 'neg_pct':round(neg_pct,1),'pos_pct':round(pos_pct,1),
 'night_neg':round(night_neg,1),'night_n':int(len(night)),
 'evening_neg':round(evening_neg,1),'evening_n':int(len(evening)),
 'day_neg':round(day_neg,1),'day_n':int(len(day)),
 'cl_eng':{k:{'n':int(v['size']),'eng':int(v['mean'])} for k,v in cl_eng.iterrows()},
 'neg_heal_eng':int(round(neg_heal,0)),
 'main_eng':{k:{'n':int(v['n']),'eng':int(v['eng'])} for k,v in main_eng.iterrows()},
 'kwcount':dict(kwcount.most_common(40)),
 'personas':[P1,P2,P3,P4,P5,P6],
}
json.dump(out, open('stats.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
