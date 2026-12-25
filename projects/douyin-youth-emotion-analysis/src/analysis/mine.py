# -*- coding: utf-8 -*-
"""抖音年轻人情绪数据 —— 成因 / 解法 / 后果 / 次情绪 挖掘"""
import pandas as pd, re, json, itertools
from collections import Counter, defaultdict

BASE = '.'
v = pd.read_pickle(BASE + 'v.pkl')
c = pd.read_pickle(BASE + 'c.pkl')

# ---------- 1. 主情绪 / 次情绪 ----------
def split_tag(x):
    if pd.isna(x):
        return [], None, None
    parts = [p.strip() for p in str(x).split('/') if p.strip()]
    return parts, (parts[0] if parts else None), (parts[1] if len(parts) > 1 else None)

v[['tag_all', 'main_e', 'sub_e']] = v['情绪标签'].apply(lambda x: pd.Series(split_tag(x)))
v['has_sub'] = v['sub_e'].notna()

MAIN6 = v['情绪主类'].value_counts().head(6).index.tolist()
print('=== 视频主情绪 TOP6 ===')
print(v['情绪主类'].value_counts().head(6).to_string())

# 次情绪总分布（视频侧）
sub_dist = v[v['has_sub']]['sub_e'].value_counts()
print('\n=== 视频 次情绪分布（有次情绪的样本 %d 条, 占 %.1f%%）===' % (v['has_sub'].sum(), v['has_sub'].mean() * 100))
print(sub_dist.to_string())

# Top6 主情绪 各自的次情绪搭配
pair_rows = []
for m in MAIN6:
    sub = v[(v['情绪主类'] == m) & v['has_sub']]['sub_e'].value_counts()
    tot = (v['情绪主类'] == m).sum()
    for s, n in sub.head(4).items():
        pair_rows.append({'主情绪': m, '次情绪': s, '条数': int(n),
                          '占该主情绪%': round(n / tot * 100, 1),
                          '该主情绪总数': int(tot)})
pair_df = pd.DataFrame(pair_rows)
print('\n=== TOP6 主情绪 × 次情绪搭配 ===')
print(pair_df.to_string())

# ---------- 2. 成因 / 解法 / 后果 词典 ----------
CAUSE = {
    '工作职场': ['上班', '加班', '996', '领导', '老板', '同事', '内卷', '绩效', 'KPI', '考核', '裁员', '失业',
                 '找工作', '面试', '工资', '实习', '转正', '职场', '打工', '通勤', '周报', '汇报', '甲方', '客户', '裸辞'],
    '学业考试': ['考研', '高考', '期末', '论文', '毕业', '上岸', '考公', '考编', '考学', '绩点', '保研',
                 '导师', '开题', '答辩', '复读', '分数线', '备考', '自习', '挂科', '作业', '开学'],
    '经济压力': ['房价', '买房', '房贷', '房租', '贷款', '负债', '欠款', '消费降级', '收入', '存款', '花呗',
                 '信用卡', '降薪', '没钱', '缺钱', '省钱', '涨价', '物价', '生活费', '月光', '支付宝'],
    '婚恋家庭': ['催婚', '相亲', '分手', '失恋', '离婚', '彩礼', '父母', '催生', '家庭', '婆媳', '对象',
                 '恋人', '男朋友', '女朋友', '结婚', '生孩', '家里人', '亲戚', '原生家庭'],
    '人际社交': ['朋友', '社恐', '社交', '没人懂', '被误解', '孤立', '排挤', '讨好', '人际关系', '独来独往',
                 '不合群', '宿舍', '室友', '同学', '闺蜜', '被说', '评价'],
    '比较与自我要求': ['比较', '别人都', '同龄人', '落后', '不够好', '完美主义', '自我否定', '期待', '要求高',
                      '比不上', '差距', '不如别人', '羡慕', '嫉妒', '内卷'],
    '健康与作息': ['熬夜', '失眠', '睡不着', '生病', '身体', '疲惫', '好累', '秃', '体检', '胃', '头疼',
                   '焦虑症', '抑郁药', '医院', '精神科', '心理医生'],
    '未来不确定': ['未来', '迷茫', '不知道', '方向', '选择', '意义', '前途', '以后', '人生规划', '目标', '出路'],
}
SOLVE = {
    '认知重构/自我和解': ['和解', '接纳', '放下', '不比较', '允许', '接受', '看开', '想通', '释怀', '疗愈',
                          '转念', '接受自己', '不完美', '没关系', '慢慢来', '顺其自然', '别急', '放过自己', '自我接纳'],
    '情绪宣泄/表达': ['哭出来', '大哭', '发泄', '倾诉', '说出来', '写下来', '发疯', '吐槽', '喊', '骂出来', '释放'],
    '行动自救': ['运动', '跑步', '健身', '旅行', '旅游', '出去走走', '走走', 'gap', '辞职', '躺平', '摆烂',
                 '断舍离', '早睡', '作息', '读书', '看书', '学习', '存钱', '副业', '转行', '散步', '爬山',
                 '瑜伽', '冥想', '做饭', '画画', '写日记'],
    '寻求支持': ['找朋友', '陪', '心理咨询', '看医生', '吃药', '求助', '抱抱', '有人懂', '聊聊', '倾诉',
                 '找人', '倾诉', '依靠', '支持'],
    '内容消费疗愈': ['治愈', '听歌', '音乐', '动漫', '猫', '狗', '宠物', '美食', '风景', '日落', '大海',
                     'vlog', '语录', '鸡汤', '电影', '综艺', '追剧', '奶茶', '甜品'],
    '关系与情绪价值': ['被爱', '喜欢你', '爱你', '陪伴', '家人', '在乎', '懂你', '温暖', '抱着', '恋爱', '感情'],
    '精神/哲学': ['哲学', '正念', '禅', '修行', '向内求', '信仰', '佛', '道', '心学', '打坐', '心理学', '认知'],
}
EFFECT = {
    '生理反应': ['哭', '流泪', '泪', '失眠', '睡不着', '吃不下', '心慌', '手抖', '胸闷', '头疼', '掉头发',
                 '掉发', '熬夜', '做噩梦', '惊醒', '恶心', '喘不上气'],
    '行为退缩': ['不出门', '躺平', '摆烂', '辞职', '休学', '断联', '删好友', '逃避', '拖延', '摆烂', '不想动',
                 '请假', '旷课', '躺尸', '摆', '放弃'],
    '表达求助': ['怎么办', '救救', '求助', '有没有人', '谁能', '帮帮我', '崩溃', '撑不住', '受不了', '活不下'],
    '消费行为': ['买东西', '报复性消费', '消费降级', '剁手', '下单', '退单', '攒钱'],
    '社交传播': ['转发', '分享', '收藏', '同款', '是我', '破防', '泪目', '太真实', '说出了', '世另我'],
}

def hit(text, dic):
    """返回 {大类: [命中的词]}"""
    if not isinstance(text, str) or not text:
        return {}
    res = {}
    for cat, words in dic.items():
        ws = [w for w in words if w in text]
        if ws:
            res[cat] = ws
    return res

v['_txt'] = v['视频文案'].fillna('') + ' ' + v['话题标签'].fillna('')
c['_txt'] = c['评论内容'].fillna('')

for name, dic, df in [('cause', CAUSE, None), ('solve', SOLVE, None), ('effect', EFFECT, None)]:
    pass

v['cause'] = v['_txt'].apply(lambda t: hit(t, CAUSE))
v['solve'] = v['_txt'].apply(lambda t: hit(t, SOLVE))
c['cause'] = c['_txt'].apply(lambda t: hit(t, CAUSE))
c['solve'] = c['_txt'].apply(lambda t: hit(t, SOLVE))
c['effect'] = c['_txt'].apply(lambda t: hit(t, EFFECT))

def cat_counter(series):
    cnt = Counter()
    for d in series:
        for k in d.keys():
            cnt[k] += 1
    return cnt

word_counter_c = lambda series: Counter(w for d in series for ws in d.values() for w in ws)

def report(title, cnt, total):
    print('\n=== %s (基准 n=%d) ===' % (title, total))
    for k, n in cnt.most_common():
        print('  %-14s %6d  %.1f%%' % (k, n, n / total * 100))
    return pd.DataFrame([{'类别': k, '条数': n, '占比%': round(n / total * 100, 1)} for k, n in cnt.most_common()])

vc = report('视频侧 · 成因（前因）', cat_counter(v['cause']), len(v))
vs = report('视频侧 · 解法（应对）', cat_counter(v['solve']), len(v))
cc = report('评论侧 · 成因（前因）', cat_counter(c['cause']), len(c))
cs = report('评论侧 · 解法（应对）', cat_counter(c['solve']), len(c))
ce = report('评论侧 · 后果（情绪外化）', cat_counter(c['effect']), len(c))

# 词级 Top
print('\n=== 评论侧 成因词 TOP30 ===')
wc = word_counter_c(c['cause'])
for w, n in wc.most_common(30):
    print('  %-12s %6d  %.1f%%' % (w, n, n / len(c) * 100))

print('\n=== 评论侧 解法词 TOP30 ===')
ws_ = word_counter_c(c['solve'])
for w, n in ws_.most_common(30):
    print('  %-12s %6d  %.1f%%' % (w, n, n / len(c) * 100))

print('\n=== 评论侧 后果词 TOP25 ===')
we = word_counter_c(c['effect'])
for w, n in we.most_common(25):
    print('  %-12s %6d  %.1f%%' % (w, n, n / len(c) * 100))

# ---------- 3. 交叉：成因 × 主情绪 / 情绪 × 解法 ----------
NEG = ['抑郁低落', '焦虑', '内耗', '压力疲惫', '孤独疏离', '迷茫无意义', '愤怒破防', '经济焦虑', '婚恋家庭', '学业职场', '躺平摆烂']
POS = ['治愈向上', '自我成长']

# 成因 -> 主情绪 (评论侧)
cc2 = c[c['cause'].map(len) > 0].copy()
cc2['c0'] = cc2['cause'].apply(lambda d: list(d.keys())[0])
cross_cause_emo = pd.crosstab(cc2['c0'], cc2['情绪主类'])
print('\n=== 成因 × 主情绪（评论条数）===')
print(cross_cause_emo.to_string())

# 主情绪 -> 解法 (评论侧)
cs2 = c[c['solve'].map(len) > 0].copy()
cs2['s0'] = cs2['solve'].apply(lambda d: list(d.keys())[0])
cross_emo_solve = pd.crosstab(cs2['情绪主类'], cs2['s0'])
print('\n=== 主情绪 × 解法（评论条数）===')
print(cross_emo_solve.to_string())

# ---------- 4. 主情绪 TOP6 综合排序 ----------
vv = v['情绪主类'].value_counts()
cv = c['情绪主类'].value_counts()
cv = cv.drop('未分类', errors='ignore')
rank = pd.DataFrame({
    '视频条数': vv, '视频占比%': (vv / len(v) * 100).round(1),
    '评论条数': cv, '评论占比%': (cv / len(c) * 100).round(1),
}).fillna(0)
rank['综合热度分'] = (rank['视频占比%'] * 0.4 + rank['评论占比%'] * 0.6).round(2)
rank = rank.sort_values('综合热度分', ascending=False)
print('\n=== 情绪综合排序（全量 14 类）===')
print(rank.to_string())

# 视频互动量维度
inter = v.groupby('情绪主类')['互动总量'].sum().sort_values(ascending=False)
avg_like = v.groupby('情绪主类')['点赞数'].mean().round(0).sort_values(ascending=False)
print('\n=== 各情绪 视频总互动量 ==='); print(inter.to_string())
print('\n=== 各情绪 平均点赞 ==='); print(avg_like.to_string())

# ---------- 保存 ----------
out = BASE + 'out.xlsx'
with pd.ExcelWriter(out, engine='openpyxl') as w:
    vc.to_excel(w, '成因-视频', index=False)
    vs.to_excel(w, '解法-视频', index=False)
    cc.to_excel(w, '成因-评论', index=False)
    cs.to_excel(w, '解法-评论', index=False)
    ce.to_excel(w, '后果-评论', index=False)
    rank.reset_index().rename(columns={'index': '情绪'}).to_excel(w, '情绪综合排序', index=False)
    pair_df.to_excel(w, '主情绪×次情绪', index=False)
    sub_dist.reset_index().rename(columns={'index': '次情绪', 'sub_e': '条数'}).to_excel(w, '次情绪分布', index=False)
    cross_cause_emo.to_excel(w, '成因×主情绪')
    cross_emo_solve.to_excel(w, '主情绪×解法')
    pd.DataFrame(wc.most_common(40), columns=['成因词', '评论条数']).to_excel(w, '成因词TOP', index=False)
    pd.DataFrame(ws_.most_common(40), columns=['解法词', '评论条数']).to_excel(w, '解法词TOP', index=False)
    pd.DataFrame(we.most_common(40), columns=['后果词', '评论条数']).to_excel(w, '后果词TOP', index=False)
print('\nsaved ->', out)
