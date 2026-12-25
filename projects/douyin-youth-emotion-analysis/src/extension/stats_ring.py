# -*- coding: utf-8 -*-
import pandas as pd, numpy as np, json, re

FP = ".抖音年轻人情绪数据.xlsx"
df = pd.read_excel(FP, sheet_name='01_视频明细')
df['dt'] = pd.to_datetime(df['发布时间'], errors='coerce')
df['hour'] = df['dt'].dt.hour
N=len(df)

# 1) 旭日图层次：5单簇(+混合) -> 主类
single = ['核心情绪','现实压力','负面状态','态度选择','治愈调节']
sub = df.copy()
sub['grp'] = sub['所属情绪簇'].apply(lambda x: x if x in single else '混合簇')
sun=[]
for g in single+['混合簇']:
    s=sub[sub['grp']==g]
    cats=s['情绪主类'].value_counts()
    children=[{'name':k,'value':int(v)} for k,v in cats.items() if k not in ('未分类','无关内容')]
    sun.append({'name':g,'value':int(len(s)),'children':children})
# 混合簇里剔除未分类后数值会偏小，补一个"其他"保证外层和=内层
for node in sun:
    ssum=sum(c['value'] for c in node['children'])
    if ssum<node['value']:
        node['children'].append({'name':'其他','value':node['value']-ssum})
sun_total=sum(n['value'] for n in sun)

# 2) 时间双层环：3时段 -> 主类
def slot(h):
    if 0<=h<=6: return '深夜 0–6'
    if 7<=h<=17: return '白天 7–17'
    if 18<=h<=23: return '傍晚 18–23'
    return None
df['slot']=df['hour'].apply(lambda h: slot(h) if pd.notna(h) else None)
slots=['深夜 0–6','白天 7–17','傍晚 18–23']
slot_data=[]
for sl in slots:
    s=df[df['slot']==sl]
    neg=round((s['情绪极性']=='负向').mean()*100,1)
    cats=s['情绪主类'].value_counts().head(4)
    slot_data.append({'name':sl,'value':int(len(s)),'neg':neg,
        'children':[{'name':k,'value':int(v)} for k,v in cats.items() if k not in ('未分类','无关内容')]})

# 3) 人：非重叠优先归一分群
def persona(row):
    m=row['情绪主类']; kw=str(row.get('命中关键词',''))
    if m in ('孤独疏离','抑郁低落','愤怒破防') or any(k in kw for k in ['深夜emo','孤独','破防','社恐']):
        return '夜行孤岛者'
    if m=='内耗' or '精神内耗' in kw:
        return '精神内耗者'
    if m in ('婚恋家庭','经济焦虑'):
        return '被推着走的人'
    if m in ('学业职场','压力疲惫'):
        return '赶路打工人'
    if m=='躺平摆烂':
        return '佛系发疯人'
    return '向上生长者'
df['persona']=df.apply(persona,axis=1)
persona_cnt=df['persona'].value_counts()

# 4) 货：6种内容卖点原型（优先归一）
def goods(row):
    m=row['情绪主类']
    if m in ('孤独疏离','抑郁低落','愤怒破防'): return '深夜陪伴型'
    if m in ('学业职场','压力疲惫','经济焦虑'): return '务实解压型'
    if m=='躺平摆烂': return '情绪宣泄型'
    if m=='婚恋家庭': return '婚恋经济话术型'
    if m in ('内耗','自我成长'): return '自我成长型'
    return '治愈陪伴型'
df['goods']=df.apply(goods,axis=1)
goods_cnt=df['goods'].value_counts()

# 5) 场：3时段
field_cnt=df['slot'].value_counts()

out={'sun':sun,'sun_total':sun_total,'slot':slot_data,
     'persona':{k:int(v) for k,v in persona_cnt.items()},
     'goods':{k:int(v) for k,v in goods_cnt.items()},
     'field':{k:int(v) for k,v in field_cnt.items()}}
json.dump(out, open('ring.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
