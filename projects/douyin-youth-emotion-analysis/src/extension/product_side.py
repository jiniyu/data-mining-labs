# -*- coding: utf-8 -*-
"""产品侧：京东笔记本 卖点结构（大类 + 二级细分），供旭日图与匹配模型使用"""
import pandas as pd, numpy as np, ast, json, re
from collections import Counter, defaultdict

SRC = ".京东数码产品销售数据.xlsx"
df = pd.read_excel(SRC)
df.columns = [c.replace('（元）','').replace('（件）','').replace('（条）','') for c in df.columns]
df = df[df['销售价格'].notna() & df['卖点'].notna() & df['销量'].notna()].copy()
df['price'] = pd.to_numeric(df['销售价格'], errors='coerce')
df['sales'] = pd.to_numeric(df['销量'], errors='coerce')
df['cmt'] = pd.to_numeric(df['评论数量'], errors='coerce')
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

laptop_kw = ['笔记本','matebook','macbook','thinkpad','拯救者','yoga','灵越','战66','小新','天选','rog',
             '游戏本','轻薄本','thinkbook','成就','magicbook','redmibook','surface','星14','星15','envy',
             'pavilion','xps','latitude','elitebook','chromebook','huawei','honor','realme','book']
phone_kw = ['手机','像素','主摄','蔡司','徕卡','龙晶玻璃','抗摔','卫星消息','天玑','骁龙8','一英寸','影像','拍照',
            'mah','毫安','折叠屏','曲面屏','潜望','长焦','自拍','5g手机']
ACC = ['电池','适配器','充电器','保护套','贴膜','键盘膜','扩展坞','支架','鼠标','背包','内胆','散热器','数据线']
def classify(r):
    t = r['title_l']; tagstr=' '.join(r['tags']).lower(); c=t+' '+tagstr
    if any(k in t for k in ACC): return 'acc'       # 配件优先排除（"笔记本电池"会被误判成笔记本）
    if '笔记本' in t or 'matebook' in t or 'macbook' in t or 'thinkpad' in t: return 'laptop'
    if '手机' in t: return 'phone'
    if '平板' in t or 'ipad' in t: return 'tablet'
    pl=sum(k in c for k in phone_kw); lp=sum(k in c for k in laptop_kw)
    if lp>=1: return 'laptop'
    if pl>=2: return 'phone'
    return 'other'
df['dtype']=df.apply(classify,axis=1)
lap = df[df['dtype']=='laptop'].copy().reset_index(drop=True)

CATS = ['性能/算力','屏幕/显示','续航/电池','存储/内存','便携/重量','外观/颜值',
        '接口/外设','服务/售后','品牌/信任','价格/补贴','文化/情绪故事']
DICT = {
 '性能/算力': ['性能','算力','芯片','处理器','cpu','gpu','酷睿','锐龙','rtx','独显','显卡','标压','高频','多核',
            '核显','游戏','ai','ultra','强劲','高效','极速','加速','运算','线程','主频','睿频','图形','渲染',
            '创作','散热','冷静','冰封','风冷','vc','均热','温控','运行','飞快','hx','ti','满功耗','功耗','释放',
            'i5','i7','i9','r9','u7','290','高能','核数','满血','m芯','双烤','工作站','风扇'],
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
 '服务/售后': ['质保','保修','上门','售后','军标','认证','换新','贴心','免费','服务','保障','无忧','指纹',
            '人脸','识别','解锁','隐私','安全','正版','联保','耐用','能效','节能','环保','意外保','碎屏'],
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

# ---- 二级细分（外环）----
SUB = {
 '性能/算力': {'处理器':['cpu','酷睿','锐龙','i5','i7','i9','r7','r9','u7','ultra','m芯','标压','hx','核数','主频','睿频','线程'],
            '显卡':['rtx','独显','显卡','核显','满血','ti'],
            '散热':['散热','风冷','冰封','vc','均热','温控','冷静','风扇','双烤','功耗','释放'],
            'AI与创作':['ai','创作','渲染','工作站','图形','运算','加速']},
 '屏幕/显示': {'高刷':['高刷','hz','电竞屏'],
            '高色域':['色域','广色域','srgb','dci'],
            'OLED/高端屏':['oled','miniled','qhd'],
            '分辨率':['2.5k','2k','3k','4k','分辨','阳光屏','高亮','亮度','nits'],
            '护眼':['护眼','防蓝光','dc调光','类纸'],
            '尺寸与形态':['英寸','大屏','巨幕','触控','触屏','窄边','微边','全面屏','曲面屏','视野']},
 '续航/电池': {'长续航':['续航','长续航','大电池','待机','省电'], '快充':['快充','闪充','充电','pd','type-c充电'], '大容量':['毫安','mah','电量','青海湖']},
 '存储/内存': {'大内存':['32g','16g','运存','内存','大内存'], '大存储':['1t','512g','硬盘','ssd','存储','高速存储'], '可扩展':['扩容','双硬盘','扩展']},
 '便携/重量': {'轻薄机身':['轻薄','超轻','轻至','薄至','纤薄'], '具体重量':['重量','克','kg'], '随身场景':['便携','通勤','出行','旅行','随身','移动','小巧','紧凑']},
 '外观/颜值': {'材质工艺':['金属','碳纤维','工艺','一体化','龙鳞'], '配色':['配色','色卡','银色','深空','天蓝','撞色','色彩','黑色','双面'],
            '设计感':['设计','外观','造型','颜值','质感','简约','精致','高级感','时尚','美观']},
 '接口/外设': {'接口扩展':['接口','雷电','hdmi','sd卡','读卡器','网口','拓展','扩展'], '键盘':['键盘','小键盘','数字键盘','背光'],
            '影音':['扬声器','音效','音响','摄像头','麦克风'], '连接':['wifi','蓝牙','全时互联','连网','网络']},
 '服务/售后': {'质保年限':['质保','保修','联保'], '服务保障':['售后','上门','换新','服务','保障','无忧','现货','免费','贴心','仓'],
            '安全解锁':['指纹','人脸','解锁','隐私','安全','正版'], '耐用认证':['军标','认证','耐用','能效','节能','环保','控制中心']},
 '品牌/信任': {'品牌背书':['华为','联想','戴尔','惠普','小米','荣耀','苹果','thinkpad','品牌','大牌','信仰'],
            '官方正品':['国行','正品','官方','自营','授权','旗舰店'],
            '口碑热度':['口碑','热销','已售','收藏','浏览','种草','达人','推荐','买手','力推','关注店铺','已买','热度'],
            '系统生态':['生态','鸿蒙','系统','win11']},
 '价格/补贴': {'补贴优惠':['补贴','国补','优惠','降价','直降','券','百亿','秒杀','保价'], '以旧换新':['以旧换新','换新'],
            '分期免息':['分期','免息'], '性价比':['性价比','划算','低价','特价','省']},
 '文化/情绪故事': {'身份表达':['身份','面子','社交货币','圈层','表达','自我','悦己','成功','高端商务'],
             '情绪叙事':['情绪','治愈','陪伴','故事','情怀','信仰'],
             '设计文化':['国潮','联名','轻奢','匠心','传承','生活方式','主义','潮流','年轻'],
             '礼赠场景':['礼赠','送礼','纪念']},
}

def map_cat(tag):
    t = tag.lower()
    for cat in CATS:
        for kw in DICT[cat]:
            if kw in t: return cat
    return None
def map_sub(cat, tag):
    if cat is None: return None
    t = tag.lower()
    for s, kws in SUB.get(cat, {}).items():
        for kw in kws:
            if kw in t: return s
    return '其他'

lap['tags_cat'] = lap['tags'].apply(lambda ts: [(t, map_cat(t)) for t in ts])
lap['tags_cat'] = lap['tags_cat'].apply(lambda ps: [(t,c,map_sub(c,t)) for t,c in ps if c])
lap['cat_set'] = lap['tags_cat'].apply(lambda ps: set(c for _,c,_ in ps))

total_sales = lap['sales'].sum()
print('laptop SKU:', len(lap), 'total sales:', int(total_sales), 'median price:', int(lap['price'].median()))

# 大类份额（销量加权）
cs = defaultdict(float); ck = Counter()
for _, r in lap.iterrows():
    for c in r['cat_set']:
        cs[c] += r['sales']; ck[c] += 1
overall = [{'cat':c, 'share':round(100*cs[c]/total_sales,2), 'sku':ck[c]} for c in CATS]

# 二级细分（销量加权，用于旭日图外环）
sub_sales = defaultdict(lambda: defaultdict(float))
sub_sku = defaultdict(lambda: defaultdict(int))
for _, r in lap.iterrows():
    seen=set()
    for _, cat, sub in r['tags_cat']:
        if (cat,sub) in seen: continue
        seen.add((cat,sub))
        sub_sales[cat][sub] += r['sales']; sub_sku[cat][sub] += 1
sun_data=[]
for c in CATS:
    if c not in sub_sales: 
        sun_data.append({'name':c,'value':0,'children':[]}); continue
    ch=[{'name':s.replace('机身','').replace('具体',''),'value':int(v),'sku':int(sub_sku[c][s])}
        for s,v in sorted(sub_sales[c].items(), key=lambda kv:-kv[1]) if s!='其他']
    rem = cs[c] - sum(x['value'] for x in ch)
    if rem > 0: ch.append({'name':'其他','value':int(rem),'sku':0})
    sun_data.append({'name':c,'value':int(cs[c]),'children':ch})

# 价格带
tiers = [('<4k',0,4000,'学生'),('4-6.5k',4000,6500,'职场新人'),('6.5-9.5k',6500,9500,'创作者'),
         ('9.5-15k',9500,15000,'商务'),('>15k',15000,1e9,'旗舰玩家')]
personas=[]; tier_cat={}
for tname,lo,hi,pname in tiers:
    sub=lap[(lap['price']>=lo)&(lap['price']<hi)]
    ts=sub['sales'].sum()
    cc=defaultdict(float); kk=Counter()
    for _,r in sub.iterrows():
        for c in r['cat_set']:
            cc[c]+=r['sales']; kk[c]+=1
    shares=[{'cat':c,'share':round(100*cc[c]/ts,2) if ts else 0,'sku':kk[c]} for c in CATS]
    personas.append({'tier':tname,'name':pname,'n':int(len(sub)),'sales':int(ts),
                     'avg_price':int(sub['price'].mean()) if len(sub) else 0,
                     'shares':shares,'top3':[s['cat'] for s in sorted(shares,key=lambda x:-x['share'])[:3] if s['share']>0]})
    tier_cat[tname]={s['cat']:s['sku'] for s in shares}

# 标题里的硬配置趋势（内存/存储/屏幕尺寸）
def grab(pat):
    m=re.findall(pat, ' '.join(lap['title_l'].tolist()))
    return m
mem = Counter(re.findall(r'\b(8g|16g|32g|64g)\b', ' '.join(lap['title_l'])))
sto = Counter(re.findall(r'\b(512g|1t|2t|256g)\b', ' '.join(lap['title_l'])))
inch = Counter(re.findall(r'(1[3-7](?:\.\d)?)\s*英寸', ' '.join(lap['title_l'])))

print('\n大类份额：')
for o in sorted(overall,key=lambda x:-x['share']): print(f"  {o['share']:6.2f}%  sku={o['sku']:3d}  {o['cat']}")
print('\n二级细分（前3类）：')
for s in sun_data[:3]: print(' ', s['name'], [(c['name'], c['value']) for c in s['children']][:6])
print('\n价格带：')
for p in personas: print(f"  {p['tier']:8s} {p['name']:5s} n={p['n']:3d} sales={p['sales']:>9d} top3={p['top3']}")
print('\n标题配置：内存', dict(mem), '\n存储', dict(sto), '\n尺寸', dict(inch))

# 标签归并覆盖率 + 平均卖点数 + 配置机型数
_tot = sum(len(ts) for ts in lap['tags'])
_hit = sum(1 for ts in lap['tags'] for t in ts if map_cat(t))
cov = round(100 * _hit / _tot, 1) if _tot else 0
avg_cats = round(float(lap['cat_set'].apply(len).mean()), 2)
_titles = lap['商品标题'].astype(str).str.lower()
def cnt(pat):
    return int(_titles.str.contains(pat, regex=True, na=False).sum())
cfg = {'g16': cnt(r'16g'), 'g32': cnt(r'32g'), 's1t': cnt(r'1t'), 's512': cnt(r'512g'),
       'i16': cnt(r'1[56](\.\d)?\s*英寸|1[56]英寸')}

out = {'meta':{'source':'京东数码产品销售数据.xlsx','collected':'2026-04-10',
        'file_rows':int(len(df)),'laptop_sku':int(len(lap)),'laptop_sales':int(total_sales),
        'median_price':int(lap['price'].median()),
        'price_min':int(lap['price'].min()),'price_max':int(lap['price'].max()),
        'p05':int(lap['price'].quantile(.05)),'p95':int(lap['price'].quantile(.95)),
        'coverage':cov,'avg_cats':avg_cats,'cfg':cfg,
        'note':'原文件为京东数码混合抓取(12410行)，含手机/平板/配件；仅保留同时具备价格+卖点+销量的笔记本样本。'},
 'cats':CATS,'dictionary':DICT,'subdict':SUB,
 'overall':overall,'sun_data':sun_data,'personas':personas,'comp':tier_cat,
 'config':{'mem':dict(mem),'sto':dict(sto),'inch':dict(inch)}}
json.dump(out, open('product.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)
print('\nsaved product.json')
