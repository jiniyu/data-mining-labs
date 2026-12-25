import pandas as pd, numpy as np, ast, json, re
from collections import Counter, defaultdict

SRC = ".京东数码产品销售数据.xlsx"
df = pd.read_excel(SRC)
df.columns = [c.replace('（元）','').replace('（件）','').replace('（条）','') for c in df.columns]
df = df[df['销售价格'].notna() & df['卖点'].notna() & df['销量'].notna()].copy()
df['price'] = pd.to_numeric(df['销售价格'], errors='coerce')
df['sales'] = pd.to_numeric(df['销量'], errors='coerce')
df['cmt'] = pd.to_numeric(df['评论数量'], errors='coerce')
# drop absurd prices
df = df[(df['price'] > 100) & (df['price'] <= 100000)].copy()

def parse_sp(x):
    if not isinstance(x, str): return []
    try:
        v = ast.literal_eval(x)
        if isinstance(v, list): return [str(t).strip() for t in v if str(t).strip()]
    except Exception:
        return [t.strip() for t in re.split(r'[,，]', x.strip('[]').replace("'","").replace('"','')) if t.strip()]
    return []
df['tags'] = df['卖点'].apply(parse_sp)
df['title_l'] = df['商品标题'].str.lower()

# ---- device classification ----
laptop_kw = ['笔记本','matebook','macbook','thinkpad','拯救者','yoga','灵越','战66','小新','天选','rog',
             '游戏本','轻薄本','thinkbook','成就','magicbook','redmibook','surface','星14','星15','envy',
             'pavilion','xps','latitude','elitebook','chromebook','huawei','honor','realme','红米笔记本','book']
phone_kw = ['手机','像素','主摄','蔡司','徕卡','龙晶玻璃','抗摔','卫星消息','天玑','骁龙8','一英寸','影像','拍照',
            'mAh','毫安','折叠屏','曲面屏','潜望','长焦','自拍','5g手机']
def classify(r):
    t = r['title_l']; tagstr=' '.join(r['tags']).lower(); c=t+' '+tagstr
    if '笔记本' in t or 'matebook' in t or 'macbook' in t or 'thinkpad' in t: return 'laptop'
    if '手机' in t: return 'phone'
    if '平板' in t or 'ipad' in t: return 'tablet'
    pl=sum(k in c for k in phone_kw); lp=sum(k in c for k in laptop_kw)
    if lp>=1: return 'laptop'
    if pl>=2: return 'phone'
    return 'other'
df['dtype']=df.apply(classify,axis=1)
lap = df[df['dtype']=='laptop'].copy().reset_index(drop=True)
print("LAPTOP subset rows:", len(lap), " total sales:", int(lap['sales'].sum()))

# ---- selling-point dictionary (keyword -> category) ----
# priority order matters: first match wins
CATS = ['性能/算力','屏幕/显示','续航/电池','存储/内存','便携/重量','外观/颜值',
        '接口/外设','服务/售后','品牌/信任','价格/补贴','文化/情绪故事']
DICT = {
 '性能/算力': ['性能','算力','芯片','处理器','cpu','gpu','酷睿','锐龙','rtx','独显','显卡','标压','高频','多核',
            '核显','游戏','ai','ultra','强劲','高效','极速','加速','运算','线程','主频','睿频','图形','渲染',
            '创作','散热','冷静','冰封','风冷','vc','均热','温控','运行','飞快','hx','ti','满功耗','功耗','释放',
            'i5','i7','i9','r9','u7','290','高能','核数','满血','独显','m芯','双烤','工作站','风扇'],
 '屏幕/显示': ['屏','显示','分辨','2.5k','2k','3k','4k','oled','qhd','色域','高刷','hz','阳光屏','护眼','触控',
            '触屏','亮度','nits','窄边','全面屏','电竞屏','曲面屏','广色域','类纸','防蓝光','dc调光','高亮',
            '微边','大屏','英寸','巨幕','视野','纳米','玻璃','miniled'],
 '续航/电池': ['电池','续航','毫安','mah','快充','充电','长续航','大电池','青海湖','电量','省电','闪充','pd','type-c充电','待机'],
 '存储/内存': ['存储','内存','1t','512g','32g','16g','大内存','大容量','硬盘','ssd','扩容','双硬盘','高速存储','运存'],
 '便携/重量': ['轻薄','便携','重量','克','超轻','出行','旅行','小巧','紧凑','薄至','轻至','移动','随身','通勤','kg'],
 '外观/颜值': ['时尚','银色','金属','质感','颜值','配色','色卡','轻奢','撞色','设计','美观','外观','造型','工艺',
            '一体化','简约','纤薄','精致','高级感','潮流','碳纤维','双面','深空','天蓝','色彩','黑色','龙鳞'],
 '接口/外设': ['接口','小键盘','数字键盘','扬声器','音效','音响','摄像头','麦克风','拓展','扩展','连网','网络',
            'wifi','蓝牙','网口','雷电','hdmi','sd卡','读卡器','全时互联','背光键盘','磁吸'],
 '服务/售后': ['质保','保修','上门','售后','军标','认证','年','换新','贴心','免费','服务','保障','无忧','指纹',
            '人脸','识别','解锁','隐私','安全','正版','联保','现货','仓','耐用','控制中心','回顾','能效','节能','环保'],
 '品牌/信任': ['国行','正品','大牌','官方','自营','授权','品牌','信赖','口碑','生态','鸿蒙','系统','win11','苹果',
            '华为','联想','戴尔','惠普','小米','荣耀','信仰','旗舰店','种草','加购','达人','粉丝','热销','已售',
            '收藏','浏览','万人','百万','保障店','thinkpad','huiwei','买手','热度','力推','已买','推荐','销售',
            '关注店铺','破晓','小蓝本'],
 '价格/补贴': ['补贴','国补','降价','优惠','以旧换新','划算','性价比','低价','特价','直降','省','保价','券','分期',
            '免息','百亿','秒杀'],
 '文化/情绪故事': ['国潮','情怀','信仰','联名','轻奢','高端商务','成功','身份','礼赠','送礼','纪念','故事','年轻',
              '潮流','情绪','治愈','陪伴','态度','悦己','自我','表达','圈层','共鸣','社交货币','面子','匠心','传承',
              '生活方式','主义'],
}
def map_tag(tag):
    t = tag.lower()
    for cat in CATS:
        for kw in DICT[cat]:
            if kw in t:
                return cat
    return None

# assign categories to each tag (multimap per product allowed)
lap['cat_tags'] = lap['tags'].apply(lambda ts: [map_tag(t) for t in ts if map_tag(t)])
all_occ = []
for ts in lap['cat_tags']: all_occ.extend(ts)
unmapped_occ = []
for ts in lap['tags']:
    for t in ts:
        if map_tag(t) is None: unmapped_occ.append(t)
print("mapped tag occurrences:", len(all_occ), "unmapped:", len(unmapped_occ),
      "coverage %.1f%%"%(100*len(all_occ)/(len(all_occ)+len(unmapped_occ))))
print("unmapped top:", Counter(unmapped_occ).most_common(25))

# ---- Step2 overall shares (sales-weighted) ----
total_sales = lap['sales'].sum()
cat_sales = defaultdict(float); cat_sku = Counter()
for _,r in lap.iterrows():
    cs=set(r['cat_tags'])
    for c in cs:
        cat_sales[c]+=r['sales']; cat_sku[c]+=1
overall = []
for c in CATS:
    sh = 100*cat_sales[c]/total_sales if total_sales else 0
    overall.append({'cat':c,'share':round(sh,2),'sku':cat_sku[c]})
print("\n=== OVERALL (sales-weighted share, % ) ===")
for o in sorted(overall,key=lambda x:-x['share']):
    print(f"{o['share']:6.2f}  sku={o['sku']:3d}  {o['cat']}")

# ---- Step3 price tiers ----
tiers = [('<4k',0,4000),('4-6.5k',4000,6500),('6.5-9.5k',6500,9500),
         ('9.5-15k',9500,15000),('>15k',15000,1e9)]
names = {'<4k':'学生','4-6.5k':'职场新人','6.5-9.5k':'创作者','9.5-15k':'商务','>15k':'旗舰发烧友'}
personas=[]
for tname,lo,hi in tiers:
    sub=lap[(lap['price']>=lo)&(lap['price']<hi)]
    tsales=sub['sales'].sum()
    cs=defaultdict(float); ck=Counter()
    for _,r in sub.iterrows():
        for c in set(r['cat_tags']):
            cs[c]+=r['sales']; ck[c]+=1
    shares=[{'cat':c,'share':round(100*cs[c]/tsales,2) if tsales else 0,'sku':ck[c]} for c in CATS]
    shares_sorted=sorted(shares,key=lambda x:-x['share'])
    personas.append({'tier':tname,'name':names[tname],'n':len(sub),'sales':int(tsales),
                     'shares':shares,'top3':[s['cat'] for s in shares_sorted[:3] if s['share']>0]})
print("\n=== PERSONAS ===")
for p in personas:
    print(f"{p['tier']:9s} {p['name']:6s} n={p['n']:3d} sales={p['sales']:>9d} top3={p['top3']}")

# ---- competition density per tier per category ----
comp={}
for p in personas:
    tname=p['tier']
    comp[tname]={s['cat']:s['sku'] for s in p['shares']}
print("\n=== competition (SKU per category per tier) ===")
for p in personas:
    print(p['tier'], {k:v for k,v in comp[p['tier']].items() if v>0})

# ---- save JSON ----
out={
 'meta':{'source':'京东数码产品销售数据.xlsx','collected':'2026-04-10',
         'total_rows_file':12410,'usable_rows':int((df['dtype']!='other').sum()),
         'laptop_rows':int(len(lap)),'laptop_total_sales':int(lap['sales'].sum()),
         'note':'原始文件为京东数码混合抓取，含大量手机/平板；仅保留带价格+卖点+销量的笔记本样本(360)做品类分析。'},
 'cats':CATS,'dictionary':DICT,
 'overall':overall,'personas':personas,'comp':comp,
 'price_min':float(lap['price'].min()),'price_max':float(lap['price'].max()),
 'price_median':float(lap['price'].median()),
}
with open('analysis.json','w',encoding='utf-8') as f:
    json.dump(out,f,ensure_ascii=False,indent=2)
print("\nSaved analysis.json")
