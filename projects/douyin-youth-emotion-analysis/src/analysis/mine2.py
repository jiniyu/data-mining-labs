# -*- coding: utf-8 -*-
"""抖音年轻人情绪数据 —— 成因 / 解法 / 后果 / 次情绪 挖掘 (v2, 词典修正)"""
import pandas as pd, json
from collections import Counter

BASE = '.'
v = pd.read_pickle(BASE + 'v.pkl')
c = pd.read_pickle(BASE + 'c.pkl')

CAUSE = {
    '工作职场': ['上班', '加班', '996', '领导', '老板', '同事', '内卷', '绩效', 'KPI', '考核', '裁员', '失业',
                 '找工作', '面试', '工资', '实习', '转正', '职场', '打工', '通勤', '周报', '甲方', '客户', '裸辞', '加班狗'],
    '学业考试': ['考研', '高考', '期末', '论文', '毕业', '上岸', '考公', '考编', '绩点', '保研',
                 '导师', '开题', '答辩', '复读', '分数线', '备考', '自习', '挂科', '开学', '录取'],
    '经济压力': ['房价', '买房', '房贷', '房租', '贷款', '负债', '欠款', '消费降级', '存款', '花呗',
                 '信用卡', '降薪', '没钱', '缺钱', '省钱', '涨价', '物价', '生活费', '月光'],
    '婚恋家庭': ['催婚', '相亲', '分手', '失恋', '离婚', '彩礼', '父母', '催生', '家庭', '婆媳',
                 '男朋友', '女朋友', '结婚', '生孩', '家里人', '亲戚', '原生家庭', '恋爱'],
    '人际社交': ['朋友', '社恐', '社交', '没人懂', '被误解', '孤立', '排挤', '讨好', '人际关系',
                 '不合群', '宿舍', '室友', '同学', '闺蜜', '被说', '评价', '一个人'],
    '比较与自我要求': ['比较', '别人都', '同龄人', '落后', '不够好', '完美主义', '自我否定', '期待',
                      '比不上', '差距', '不如别人', '羡慕', '嫉妒', '要求高', '别人家'],
    '身心健康': ['熬夜', '失眠', '睡不着', '生病', '身体', '疲惫', '好累', '体检', '头疼',
                 '焦虑症', '抑郁药', '医院', '精神科', '心理医生', '熬夜'],
    '未来不确定': ['未来', '迷茫', '不知道', '方向', '选择', '意义', '前途', '以后', '人生规划', '目标', '出路', '怎么办'],
}
SOLVE = {
    '认知重构/自我和解': ['和解', '接纳', '放下', '不比较', '允许', '接受', '看开', '想通', '释怀', '疗愈',
                          '转念', '接受自己', '不完美', '没关系', '慢慢来', '顺其自然', '放过自己', '想明白', '通透'],
    '情绪宣泄/表达': ['哭出来', '大哭', '发泄', '倾诉', '说出来', '写下来', '发疯', '吐槽', '喊出来', '大喊', '释放', '哭一场'],
    '行动自救': ['运动', '跑步', '健身', '旅行', '旅游', '出去走走', 'gap', '辞职', '躺平', '摆烂',
                 '断舍离', '早睡', '作息', '读书', '看书', '存钱', '副业', '转行', '散步', '爬山',
                 '瑜伽', '冥想', '做饭', '画画', '写日记', '休息', '放松', '远离', '拒绝', '自救', '改变'],
    '寻求支持': ['找朋友', '陪伴', '陪着', '有人陪', '陪你', '心理咨询', '看医生', '吃药', '求助',
                 '抱抱', '有人懂', '聊聊', '依靠', '支持', '安慰'],
    '内容消费疗愈': ['治愈', '听歌', '音乐', '动漫', '小猫', '猫咪', '小狗', '宠物', '美食', '风景',
                     '日落', '大海', 'vlog', '语录', '电影', '综艺', '追剧', '奶茶', '甜品', '看书', '鸡汤'],
    '关系与情绪价值': ['被爱', '喜欢你', '爱你', '在乎', '懂你', '温暖', '抱着', '感情', '家人', '情绪价值'],
    '心态/哲学化': ['哲学', '正念', '修行', '向内求', '心态', '境界', '认知', '心理学', '打坐', '看淡', '随缘'],
}
EFFECT = {
    '生理反应': ['哭', '流泪', '泪奔', '泣不成声', '失眠', '睡不着', '吃不下', '心慌', '手抖', '胸闷',
                 '头疼', '掉头发', '做噩梦', '喘不上气', '恶心', '好累', '撑不住'],
    '行为退缩': ['不出门', '躺平', '摆烂', '辞职', '休学', '断联', '删好友', '逃避', '拖延',
                 '不想动', '请假', '旷课', '放弃', '躺'],
    '表达求助': ['怎么办', '救救', '求助', '有没有人', '谁能', '帮帮我', '崩溃', '受不了', '撑不下去'],
    '共鸣传播': ['转发', '同款', '是我', '破防', '泪目', '太真实', '说出了', '世另我', '一模一样', '狠狠共情'],
}

def hit(text, dic):
    if not isinstance(text, str) or not text:
        return {}
    return {cat: ws for cat, words in dic.items() if (ws := [w for w in words if w in text])}

v['_txt'] = v['视频文案'].fillna('') + ' ' + v['话题标签'].fillna('')
c['_txt'] = c['评论内容'].fillna('')
for k, dic in [('cause', CAUSE), ('solve', SOLVE), ('effect', EFFECT)]:
    v[k] = v['_txt'].apply(lambda t: hit(t, dic))
    c[k] = c['_txt'].apply(lambda t: hit(t, dic))

def catcnt(series):
    r = Counter()
    for d in series:
        r.update(d.keys())
    return r

def wordcnt(series):
    r = Counter()
    for d in series:
        for ws in d.values():
            r.update(ws)
    return r

def as_df(cnt, total, name):
    df = pd.DataFrame([{'类别': k, '条数': n, '占比%': round(n / total * 100, 1)} for k, n in cnt.most_common()])
    print('\n=== %s (n=%d) ===' % (name, total))
    print(df.to_string(index=False))
    return df

vc = as_df(catcnt(v['cause']), len(v), '视频侧·成因')
vs = as_df(catcnt(v['solve']), len(v), '视频侧·解法')
cc = as_df(catcnt(c['cause']), len(c), '评论侧·成因')
cs = as_df(catcnt(c['solve']), len(c), '评论侧·解法')
ce = as_df(catcnt(c['effect']), len(c), '评论侧·后果')

wc, wsx, we = wordcnt(c['cause']), wordcnt(c['solve']), wordcnt(c['effect'])
print('\n--- 评论 成因词 TOP25 ---')
for w, n in wc.most_common(25): print('  %-10s %6d %.1f%%' % (w, n, n / len(c) * 100))
print('\n--- 评论 解法词 TOP25 ---')
for w, n in wsx.most_common(25): print('  %-10s %6d %.1f%%' % (w, n, n / len(c) * 100))
print('\n--- 评论 后果词 TOP20 ---')
for w, n in we.most_common(20): print('  %-10s %6d %.1f%%' % (w, n, n / len(c) * 100))

# ---------- Top6 情绪的前因后果链路 ----------
vv = v['情绪主类'].value_counts()
cv = c['情绪主类'].value_counts().drop('未分类', errors='ignore')
rank = pd.DataFrame({'视频条数': vv, '视频占比%': (vv / len(v) * 100).round(1),
                     '评论条数': cv, '评论占比%': (cv / len(c) * 100).round(1)}).fillna(0)
rank['综合热度'] = (rank['视频占比%'] * 0.4 + rank['评论占比%'] * 0.6).round(2)
rank = rank.sort_values('综合热度', ascending=False)
print('\n=== 情绪综合排序 ===');  print(rank.to_string())

TOP6 = rank.head(6).index.tolist()
print('\nTOP6 =', TOP6)

chain_rows = []
for e in TOP6:
    sub = c[c['情绪主类'] == e]
    n = len(sub)
    cs_, ss_, es_ = catcnt(sub['cause']), catcnt(sub['solve']), catcnt(sub['effect'])
    cw, sw, ew = wordcnt(sub['cause']), wordcnt(sub['solve']), wordcnt(sub['effect'])
    print('\n### %s  (评论 n=%d)' % (e, n))
    print('  成因:', ', '.join('%s %d(%.1f%%)' % (k, x, x / n * 100) for k, x in cs_.most_common(4)))
    print('  解法:', ', '.join('%s %d(%.1f%%)' % (k, x, x / n * 100) for k, x in ss_.most_common(4)))
    print('  后果:', ', '.join('%s %d(%.1f%%)' % (k, x, x / n * 100) for k, x in es_.most_common(4)))
    for i in range(3):
        chain_rows.append({'情绪': e, '环节': '成因', '排名': i + 1,
                           '类别': cs_.most_common(3)[i][0] if len(cs_) > i else '',
                           '条数': cs_.most_common(3)[i][1] if len(cs_) > i else 0,
                           '占比%': round(cs_.most_common(3)[i][1] / n * 100, 1) if len(cs_) > i else 0,
                           '代表词': '/'.join([w for w, _ in cw.most_common(8)][:5])})
    for i in range(3):
        chain_rows.append({'情绪': e, '环节': '解法', '排名': i + 1,
                           '类别': ss_.most_common(3)[i][0] if len(ss_) > i else '',
                           '条数': ss_.most_common(3)[i][1] if len(ss_) > i else 0,
                           '占比%': round(ss_.most_common(3)[i][1] / n * 100, 1) if len(ss_) > i else 0,
                           '代表词': '/'.join([w for w, _ in sw.most_common(8)][:5])})
    for i in range(3):
        chain_rows.append({'情绪': e, '环节': '后果', '排名': i + 1,
                           '类别': es_.most_common(3)[i][0] if len(es_) > i else '',
                           '条数': es_.most_common(3)[i][1] if len(es_) > i else 0,
                           '占比%': round(es_.most_common(3)[i][1] / n * 100, 1) if len(es_) > i else 0,
                           '代表词': '/'.join([w for w, _ in ew.most_common(8)][:5])})
chain = pd.DataFrame(chain_rows)

# ---------- 次情绪 ----------
def split_tag(x):
    if pd.isna(x): return [], None, None
    p = [t.strip() for t in str(x).split('/') if t.strip()]
    return p, (p[0] if p else None), (p[1] if len(p) > 1 else None)
v[['tag_all', 'main_e', 'sub_e']] = v['情绪标签'].apply(lambda x: pd.Series(split_tag(x)))
v['has_sub'] = v['sub_e'].notna()
sub_dist = v.loc[v['has_sub'], 'sub_e'].value_counts()
pair = []
for m in TOP6:
    s = v.loc[(v['情绪主类'] == m) & v['has_sub'], 'sub_e'].value_counts()
    tot = (v['情绪主类'] == m).sum()
    for name, n in s.head(3).items():
        pair.append({'主情绪': m, '次情绪': name, '条数': int(n),
                     '占该主情绪%': round(n / tot * 100, 1), '主情绪总数': int(tot)})
pair = pd.DataFrame(pair)
print('\n=== TOP6 主情绪 × 次情绪 ==='); print(pair.to_string(index=False))
print('\n=== 次情绪总分布 (有次情绪 %d 条 = %.1f%%) ===' % (v['has_sub'].sum(), v['has_sub'].mean() * 100))
print(sub_dist.to_string())

# ---------- 成因×情绪 / 情绪×解法 全局交叉 ----------
cc2 = c[c['cause'].map(len) > 0].copy(); cc2['k'] = cc2['cause'].apply(lambda d: list(d)[0])
cross_ce = pd.crosstab(cc2['k'], cc2['情绪主类'])
cs2 = c[c['solve'].map(len) > 0].copy(); cs2['k'] = cs2['solve'].apply(lambda d: list(d)[0])
cross_es = pd.crosstab(cs2['情绪主类'], cs2['k'])
print('\n=== 成因×主情绪 ==='); print(cross_ce.to_string())
print('\n=== 主情绪×解法 ==='); print(cross_es.to_string())

# ---------- 导出 ----------
out = BASE + '情绪前因后果分析.xlsx'
with pd.ExcelWriter(out, engine='openpyxl') as w:
    rank.reset_index().rename(columns={'index': '情绪'}).to_excel(w, sheet_name='情绪综合排序', index=False)
    chain.to_excel(w, sheet_name='TOP6前因后果链路', index=False)
    pair.to_excel(w, sheet_name='主情绪×次情绪', index=False)
    sub_dist.reset_index().rename(columns={'index': '次情绪', 'sub_e': '条数'}).to_excel(w, sheet_name='次情绪分布', index=False)
    vc.to_excel(w, sheet_name='成因-视频', index=False)
    cc.to_excel(w, sheet_name='成因-评论', index=False)
    vs.to_excel(w, sheet_name='解法-视频', index=False)
    cs.to_excel(w, sheet_name='解法-评论', index=False)
    ce.to_excel(w, sheet_name='后果-评论', index=False)
    cross_ce.to_excel(w, sheet_name='成因×主情绪')
    cross_es.to_excel(w, sheet_name='主情绪×解法')
    pd.DataFrame(wc.most_common(40), columns=['成因词', '条数']).to_excel(w, sheet_name='成因词TOP', index=False)
    pd.DataFrame(wsx.most_common(40), columns=['解法词', '条数']).to_excel(w, sheet_name='解法词TOP', index=False)
    pd.DataFrame(we.most_common(40), columns=['后果词', '条数']).to_excel(w, sheet_name='后果词TOP', index=False)
print('\nsaved', out)

json.dump({'TOP6': TOP6}, open(BASE + 'top6.json', 'w'), ensure_ascii=False)
rank.reset_index().rename(columns={'index': '情绪'}).to_csv(BASE + 'rank.csv', index=False)
chain.to_csv(BASE + 'chain.csv', index=False)
pair.to_csv(BASE + 'pair.csv', index=False)
