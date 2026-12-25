import pandas as pd, numpy as np, ast
from collections import Counter

SRC = ".京东数码产品销售数据.xlsx"
df = pd.read_excel(SRC)
df.columns = [c.replace('（元）','').replace('（件）','').replace('（条）','') for c in df.columns]
us = df[df['销售价格'].notna() & df['卖点'].notna() & df['销量'].notna()].copy()
print("usable rows:", len(us))

def parse_sp(x):
    if not isinstance(x, str): return []
    try:
        v = ast.literal_eval(x)
        if isinstance(v, list): return [str(t).strip() for t in v]
    except Exception:
        return [t.strip() for t in x.strip('[]').replace("'","").replace('"','').split(',')]
    return []
us['tags'] = us['卖点'].apply(parse_sp)
us['title_l'] = us['商品标题'].str.lower()

# device classification by title + tags
laptop_kw = ['笔记本','matebook','macbook','thinkpad','拯救者','yoga','灵越','战66','小新',
             '天选','rog','游戏本','轻薄本','thinkbook','成就','燃7000','magicbook','redmibook',
             'surface','book','星14','星15','envy','pavilion','xps','latitude','elitebook',
             'chromebook','笔记本电','huawei','honor','magic','realme','红米笔记本']
phone_kw = ['手机','像素','主摄','蔡司','徕卡','龙晶玻璃','抗摔','卫星消息','天玑','骁龙8','一英寸',
            '影像','拍照','mAh','毫安','折叠屏','曲面屏','三段式','潜望','长焦','自拍','5g手机']
tablet_kw = ['平板','ipad','pad ','matepad','小米平板','华为平板']

def classify(row):
    t = row['title_l']
    tagstr = ' '.join(row['tags']).lower()
    combined = t + ' ' + tagstr
    pl = sum(k in combined for k in phone_kw)
    tb = sum(k in combined for k in tablet_kw)
    lp = sum(k in combined for k in laptop_kw)
    # title explicit device
    if '笔记本' in t or 'matebook' in t or 'macbook' in t or 'thinkpad' in t:
        return 'laptop'
    if '手机' in t or '平板' in t or 'ipad' in t:
        return 'phone' if '手机' in t or ('手机' in tagstr) else ('tablet' if '平板' in t or 'ipad' in t else 'other')
    # rely on keyword counts
    if pl >= 2 and pl > lp: return 'phone'
    if tb >= 1 and tb > lp: return 'tablet'
    if lp >= 1: return 'laptop'
    if pl >= 1: return 'phone'
    return 'other'

us['dtype'] = us.apply(classify, axis=1)
print("\n=== device type counts (usable) ===")
print(us['dtype'].value_counts())
print("\n=== laptop subset size:", (us['dtype']=='laptop').sum())
print("=== phone subset size:", (us['dtype']=='phone').sum())

# tag frequency within laptop subset
lap = us[us['dtype']=='laptop']
alltags_lap = []
for ts in lap['tags']: alltags_lap.extend(ts)
print("\nlaptop distinct tags:", len(set(alltags_lap)), "occurrences:", len(alltags_lap))
print("\n=== Top 60 laptop tags ===")
for tag,cnt in Counter(alltags_lap).most_common(60):
    print(f"{cnt:4d}  {tag}")

# price distribution per device type
print("\n=== price median per device type ===")
print(us.groupby('dtype')['销售价格'].median())
print("\n=== sales sum per device type ===")
print(us.groupby('dtype')['销量'].sum())
