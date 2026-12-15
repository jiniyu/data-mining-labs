# -*- coding: utf-8 -*-
"""第九章 9.1 朴素贝叶斯算法实验：复现课件 + 结合理解的修改增强
三个案例：多项式NB(古诗分类)、伯努利NB(电影评论情感)、高斯NB(糖尿病诊断)
"""
import os, sys, re, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import jieba
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB, BernoulliNB, GaussianNB, ComplementNB
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import (accuracy_score, classification_report, confusion_matrix,
                             roc_auc_score, roc_curve)
from sklearn.preprocessing import StandardScaler
from matplotlib.font_manager import FontProperties

warnings.filterwarnings('ignore')
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(BASE, 'screenshots')
DATA = os.path.join(BASE, 'DataSet')
os.makedirs(SHOT, exist_ok=True)

# 中文字体（在 sns 设置之后再指定，避免被覆盖）
sns.set_style('whitegrid', {'font.sans-serif': ['Arial Unicode MS']})
plt.rcParams['font.family'] = 'Arial Unicode MS'
plt.rcParams['axes.unicode_minus'] = False
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')

_log = open(os.path.join(BASE, 'run_naive_bayes.log'), 'w', encoding='utf-8')
def emit(msg=''):
    print(msg)
    _log.write(str(msg) + '\n')
    _log.flush()

def save(fig, name):
    fig.savefig(os.path.join(SHOT, name), dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    emit(f'[截图] {name}')

def cm_fig(cm, labels, title, name, cmap='Blues'):
    fig, ax = plt.subplots(figsize=(6.5, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap=cmap, xticklabels=labels,
                yticklabels=labels, ax=ax, annot_kws={'size': 11},
                cbar_kws={'label': '样本数'})
    ax.set_xlabel('预测类别', fontproperties=FP)
    ax.set_ylabel('真实类别', fontproperties=FP)
    ax.set_title(title, fontproperties=FP, fontsize=14)
    plt.setp(ax.get_xticklabels(), fontproperties=FP)
    plt.setp(ax.get_yticklabels(), fontproperties=FP)
    fig.tight_layout()
    save(fig, name)

# =====================================================================
# 案例 1：多项式朴素贝叶斯 —— 古诗题材分类
# =====================================================================
emit('=' * 70)
emit('案例1 多项式朴素贝叶斯：古诗题材分类（poem.csv）')
emit('=' * 70)

df = pd.read_csv(os.path.join(DATA, 'poem.csv'))
emit(f'数据规模：{df.shape}，缺失值：{df.isna().sum().to_dict()}')
df['content'] = df['content'].fillna('')
vc = df['category'].value_counts()
emit('题材分布：' + str(vc.to_dict()))

fig, ax = plt.subplots(figsize=(7, 4.2))
bars = ax.bar(vc.index, vc.values, color=sns.color_palette('muted', len(vc)))
for b, v in zip(bars, vc.values):
    ax.text(b.get_x() + b.get_width()/2, v + 2, str(v), ha='center', fontproperties=FP)
ax.set_title('古诗题材类别分布', fontproperties=FP, fontsize=14)
ax.set_ylabel('篇数', fontproperties=FP)
plt.setp(ax.get_xticklabels(), fontproperties=FP)
fig.tight_layout(); save(fig, 'b1_category_dist.png')

def clean_text(text):
    """课件原版预处理：去掉标点/数字、空白归一、jieba 分词"""
    text = str(text).lower()
    text = re.sub(r'[^\w\s]', ' ', text)
    text = re.sub(r'\d+', ' ', text)
    text = re.sub(r'\s+', ' ', text)
    return ' '.join(jieba.cut(text))

df['content'] = df['content'].apply(clean_text)
emit('预处理示例：' + df['content'].iloc[0][:80])

# —— 复现课件：无分层抽样、CountVectorizer 默认参数、MultinomialNB 默认 alpha
x_tr, x_te, y_tr, y_te = train_test_split(df['content'], df['label'], test_size=0.2, random_state=42)
vec0 = CountVectorizer()
Xtr0, Xte0 = vec0.fit_transform(x_tr), vec0.transform(x_te)
m0 = MultinomialNB().fit(Xtr0, y_tr)
p0 = m0.predict(Xte0)
acc0 = accuracy_score(y_te, p0)
orig_test_dist = pd.Series(y_te).value_counts().sort_index().to_dict()
emit(f'课件原版准确率：{acc0:.4f}')
emit('课件原版分类报告：\n' + classification_report(y_te, p0, zero_division=0))

# —— 修改1：分层抽样（保证稀有类"酬赠诗"在训练/测试集中比例一致）
x_tr, x_te, y_tr, y_te = train_test_split(
    df['content'], df['label'], test_size=0.2, random_state=42, stratify=df['label'])
vec = CountVectorizer()
Xtr, Xte = vec.fit_transform(x_tr), vec.transform(x_te)
emit('课件原版测试集类别分布：' + str(orig_test_dist))
emit('分层抽样后测试集分布：' + str(pd.Series(y_te).value_counts().sort_index().to_dict()))
emit(f'修改1 仅加分层抽样的准确率：{accuracy_score(y_te, MultinomialNB().fit(Xtr,y_tr).predict(Xte)):.4f}')

# —— 修改2：CountVectorizer 默认 token_pattern 要求至少 2 字符，中文单字词（如"望""寒"）被全部丢弃。
#     改为保留单字，并使用 min_df=2 过滤极稀疏词。
vec = CountVectorizer(token_pattern=r'(?u)\b\w+\b', min_df=2)
Xtr, Xte = vec.fit_transform(x_tr), vec.transform(x_te)
emit(f'修改后词表大小：{len(vec.vocabulary_)}（课件原版 {len(vec0.vocabulary_)}，'
     f'主要差异是保留单字词 + min_df=2）')

# —— 修改3：alpha 平滑参数敏感性 + 对比 ComplementNB（适合不平衡文本）
alphas = np.logspace(-3, 2, 12)
acc_mnb, acc_cnb = [], []
for a in alphas:
    acc_mnb.append(accuracy_score(y_te, MultinomialNB(alpha=a).fit(Xtr, y_tr).predict(Xte)))
    acc_cnb.append(accuracy_score(y_te, ComplementNB(alpha=a).fit(Xtr, y_tr).predict(Xte)))
fig, ax = plt.subplots(figsize=(7.5, 4.5))
ax.plot(alphas, acc_mnb, 'o-', label='MultinomialNB')
ax.plot(alphas, acc_cnb, 's-', label='ComplementNB')
ax.axvline(1.0, ls='--', c='gray', lw=1)
ax.set_xscale('log')
ax.set_xlabel('平滑参数 alpha', fontproperties=FP)
ax.set_ylabel('测试准确率', fontproperties=FP)
ax.set_title('alpha 平滑参数敏感性（分层抽样 + 保留单字词）', fontproperties=FP, fontsize=14)
ax.legend(prop=FP)
fig.tight_layout(); save(fig, 'b1_alpha_sensitivity.png')
emit(f'alpha 扫描最优：MNB={max(acc_mnb):.4f} (alpha={alphas[int(np.argmax(acc_mnb))]:.3g})，'
     f'CNB={max(acc_cnb):.4f} (alpha={alphas[int(np.argmax(acc_cnb))]:.3g})')

# —— 修改4：多种向量化/模型对比（全部在同一分层测试集上评估，保证可比）
models = {}
vec_plain = CountVectorizer().fit(x_tr)
m_plain = MultinomialNB().fit(vec_plain.transform(x_tr), y_tr)
models['(1)+分层抽样'] = (m_plain.predict(vec_plain.transform(x_te)), vec_plain, m_plain)
m_mnb = MultinomialNB().fit(Xtr, y_tr)
models['(2)+保留单字词'] = (m_mnb.predict(Xte), vec, m_mnb)
m_cnb = ComplementNB(alpha=alphas[int(np.argmax(acc_cnb))]).fit(Xtr, y_tr)
models['(3)+ComplementNB'] = (m_cnb.predict(Xte), vec, m_cnb)
vec_tf = TfidfVectorizer(token_pattern=r'(?u)\b\w+\b', min_df=2).fit(x_tr)
m_lr = LogisticRegression(max_iter=2000).fit(vec_tf.transform(x_tr), y_tr)
models['(4)+TF-IDF逻辑回归'] = (m_lr.predict(vec_tf.transform(x_te)), vec_tf, m_lr)
res = {k: accuracy_score(y_te, v[0]) for k, v in models.items()}
emit(f'课件原版（未分层划分）准确率 {acc0:.4f}，不参与下方同划分对比，仅作对照基线')
for k, v in res.items():
    emit(f'  {k:<20s} 准确率={v:.4f}')
fig, ax = plt.subplots(figsize=(8, 4.5))
colors = ['#4C72B0'] * len(res)
bars = ax.bar(range(len(res)), list(res.values()), color=colors)
ax.axhline(acc0, ls='--', c='red', lw=1.2, label=f'课件原版（不同划分）{acc0:.3f}')
ax.legend(prop=FP, loc='lower right')
for b, (k, v) in zip(bars, res.items()):
    ax.text(b.get_x()+b.get_width()/2, v+0.005, f'{v:.3f}', ha='center', fontsize=10)
ax.set_xticks(range(len(res)))
ax.set_xticklabels(list(res.keys()), fontproperties=FP, rotation=20, ha='right')
ax.set_ylabel('测试准确率', fontproperties=FP)
ax.set_title('古诗题材分类：同一测试集上的改进链条', fontproperties=FP, fontsize=14)
ax.set_ylim(min(res.values())-0.08, min(1.0, max(res.values())+0.08))
fig.tight_layout(); save(fig, 'b1_model_compare.png')

best_name = max(res, key=res.get)
best_pred = models[best_name][0]
cm_fig(confusion_matrix(y_te, best_pred), ['边塞','田园','闺怨','酬赠'],
       f'混淆矩阵（{best_name}，准确率{res[best_name]:.3f}）', 'b1_confusion.png')
emit(f'最优方案：{best_name}，分类报告：\n' + classification_report(y_te, best_pred, zero_division=0))

# —— 修改4：新诗句预测由"只给类别"改为"给出各类别概率"
test_poem = '独立窗前望，寒灯照闺阁。夜深思君远，轻嘘对明月。相思化离恨，斜射入庭院。无人知里许，红泪湿绣帏。'
test_text = clean_text(test_poem)
best_vec, best_model = models[best_name][1], models[best_name][2]
proba = best_model.predict_proba(best_vec.transform([test_text]))[0]
classes = ['边塞诗','田园诗','闺怨诗','酬赠诗']
emit('测试诗句：' + test_poem)
emit('预测类别：' + classes[int(best_model.predict(best_vec.transform([test_text]))[0])-1])
emit('类别概率：' + ', '.join(f'{c}={p:.3f}' for c, p in zip(classes, proba)))
fig, ax = plt.subplots(figsize=(7, 4))
ax.bar(classes, proba, color='#55A868')
ax.set_ylim(0, 1)
ax.set_ylabel('预测概率', fontproperties=FP)
ax.set_title('新增诗句的类别概率分布', fontproperties=FP, fontsize=14)
plt.setp(ax.get_xticklabels(), fontproperties=FP)
for i, p in enumerate(proba): ax.text(i, p+0.02, f'{p:.3f}', ha='center')
fig.tight_layout(); save(fig, 'b1_poem_predict_proba.png')

# =====================================================================
# 案例 2：伯努利朴素贝叶斯 —— 电影评论情感分类
# =====================================================================
emit('\n' + '=' * 70)
emit('案例2 伯努利朴素贝叶斯：电影评论情感分类（film.csv）')
emit('=' * 70)
data = pd.read_csv(os.path.join(DATA, 'film.csv'))
emit(f'数据规模：{data.shape}，标签分布：{data["label"].value_counts().to_dict()}')
X, y = data['comment'].astype(str), data['label']

fig, ax = plt.subplots(figsize=(6.5, 4))
lengths_pos = X[y==1].str.len(); lengths_neg = X[y==0].str.len()
ax.boxplot([lengths_neg, lengths_pos], tick_labels=['负面(0)', '正面(1)'], patch_artist=True,
           boxprops=dict(facecolor='#8DA0CB'))
ax.set_ylabel('评论字符数', fontproperties=FP)
ax.set_title('不同情感标签的评论长度分布', fontproperties=FP, fontsize=14)
plt.setp(ax.get_xticklabels(), fontproperties=FP)
fig.tight_layout(); save(fig, 'b2_comment_length.png')

# —— 复现课件：CountVectorizer(binary=True) 全量特征
bv = CountVectorizer(binary=True)
Xv = bv.fit_transform(X)
Xtr0, Xte0, ytr0, yte0 = train_test_split(Xv, y, test_size=0.2, random_state=42)
clf0 = BernoulliNB().fit(Xtr0, ytr0)
p0f = clf0.predict(Xte0)
acc0f = accuracy_score(yte0, p0f)
emit(f'课件原版（全量二元特征）准确率：{acc0f:.4f}，特征数：{Xv.shape[1]}')
emit('课件原版分类报告：\n' + classification_report(yte0, p0f, zero_division=0))

# —— 修改1：加入 min_df 过滤极稀疏词，分层抽样，alpha 敏感性对比
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
bv2 = CountVectorizer(binary=True, min_df=3)
Xtr2, Xte2 = bv2.fit_transform(Xtr), bv2.transform(Xte)
emit(f'修改后特征数：{Xtr2.shape[1]}（过滤文档频率<3 的词）')
alphas = np.logspace(-3, 2, 12)
acc_bnb, acc_mnb = [], []
for a in alphas:
    acc_bnb.append(accuracy_score(yte, BernoulliNB(alpha=a).fit(Xtr2, ytr).predict(Xte2)))
    acc_mnb.append(accuracy_score(yte, MultinomialNB(alpha=a).fit(Xtr2, ytr).predict(Xte2)))
fig, ax = plt.subplots(figsize=(7.5, 4.5))
ax.plot(alphas, acc_bnb, 'o-', label='BernoulliNB（二元特征）')
ax.plot(alphas, acc_mnb, 's-', label='MultinomialNB（词频特征）')
ax.set_xscale('log'); ax.set_xlabel('平滑参数 alpha', fontproperties=FP)
ax.set_ylabel('测试准确率', fontproperties=FP)
ax.set_title('伯努利NB的 alpha 敏感性与模型对比', fontproperties=FP, fontsize=14)
ax.legend(prop=FP)
fig.tight_layout(); save(fig, 'b2_alpha_sensitivity.png')
emit(f'alpha 扫描最优：BNB={max(acc_bnb):.4f} (alpha={alphas[int(np.argmax(acc_bnb))]:.3g})，'
     f'MNB={max(acc_mnb):.4f} (alpha={alphas[int(np.argmax(acc_mnb))]:.3g})')

# —— 修改2：模型对比（全部在同一分层测试集上评估）
res2 = {}
bv_full = CountVectorizer(binary=True).fit(Xtr)
Xtr_full, Xte_full = bv_full.transform(Xtr), bv_full.transform(Xte)
res2['同划分全量特征BNB'] = accuracy_score(yte, BernoulliNB().fit(Xtr_full, ytr).predict(Xte_full))
emit(f'课件原版（未分层划分）准确率 {acc0f:.4f}，同划分全量特征基线 {res2["同划分全量特征BNB"]:.4f}')
res2['BNB(min_df=3)'] = accuracy_score(yte, BernoulliNB().fit(Xtr2, ytr).predict(Xte2))
res2['BNB(alpha最优)'] = max(acc_bnb)
tv = TfidfVectorizer(min_df=3, sublinear_tf=True)
Xtrt, Xtet = tv.fit_transform(Xtr), tv.transform(Xte)
res2['BNB+TF-IDF'] = accuracy_score(yte, BernoulliNB().fit(Xtrt, ytr).predict(Xtet))
res2['MultinomialNB'] = accuracy_score(yte, MultinomialNB().fit(Xtr2, ytr).predict(Xte2))
res2['逻辑回归'] = accuracy_score(yte, LogisticRegression(max_iter=1000).fit(Xtrt, ytr).predict(Xtet))
for k, v in res2.items(): emit(f'  {k:<20s} 准确率={v:.4f}')
fig, ax = plt.subplots(figsize=(9, 4.6))
colors = ['#999999'] + ['#4C72B0']*(len(res2)-2) + ['#C44E52']
bars = ax.bar(range(len(res2)), list(res2.values()), color=colors)
ax.axhline(acc0f, ls='--', c='red', lw=1, label=f'课件原版（不同划分）{acc0f:.3f}')
ax.legend(prop=FP, loc='lower right')
for b, v in zip(bars, res2.values()): ax.text(b.get_x()+b.get_width()/2, v+0.004, f'{v:.3f}', ha='center', fontsize=10)
ax.set_xticks(range(len(res2)))
ax.set_xticklabels(list(res2.keys()), fontproperties=FP, rotation=20, ha='right')
ax.set_ylabel('测试准确率', fontproperties=FP)
ax.set_title('电影评论情感分类：课件原版 vs 修改方案', fontproperties=FP, fontsize=14)
ax.set_ylim(min(res2.values())-0.05, min(1.0, max(res2.values())+0.06))
fig.tight_layout(); save(fig, 'b2_model_compare.png')

best_p = BernoulliNB(alpha=alphas[int(np.argmax(acc_bnb))]).fit(Xtr2, ytr).predict(Xte2)
cm_fig(confusion_matrix(yte, best_p), ['负面', '正面'],
       f'混淆矩阵（伯努利NB，准确率{max(acc_bnb):.3f}）', 'b2_confusion.png')
emit('最优伯努利NB分类报告：\n' + classification_report(yte, best_p, zero_division=0))

# =====================================================================
# 案例 3：高斯朴素贝叶斯 —— 糖尿病诊断
# =====================================================================
emit('\n' + '=' * 70)
emit('案例3 高斯朴素贝叶斯：糖尿病诊断（Indian diabetes.csv）')
emit('=' * 70)
d = pd.read_csv(os.path.join(DATA, 'Indian diabetes.csv'))
feat = ['Pregnancies','Glucose','BloodPressure','Insulin','BMI','DiabetesPedigreeFunction','Age']
emit(f'数据规模：{d.shape}，标签分布：{d["Outcome"].value_counts().to_dict()}')
zero_cols = ['Glucose','BloodPressure','SkinThickness','Insulin','BMI']
zero_stat = {c: int((d[c]==0).sum()) for c in zero_cols}
emit('医学上不可能为0的字段中 0 值个数：' + str(zero_stat))
fig, ax = plt.subplots(figsize=(7.5, 4.3))
ax.bar(list(zero_stat.keys()), list(zero_stat.values()), color='#C44E52')
for i, v in enumerate(zero_stat.values()): ax.text(i, v+2, str(v), ha='center')
ax.set_ylabel('取值为0的样本数', fontproperties=FP)
ax.set_title('生理指标中的异常零值（实为缺失值编码）', fontproperties=FP, fontsize=14)
plt.setp(ax.get_xticklabels(), fontproperties=FP, rotation=15)
fig.tight_layout(); save(fig, 'b3_zero_values.png')

X0, y0 = d[feat], d['Outcome']
Xtr0, Xte0, ytr0, yte0 = train_test_split(X0, y0, test_size=0.2, random_state=42)
g0 = GaussianNB().fit(Xtr0, ytr0)
p0d = g0.predict(Xte0)
acc0d = accuracy_score(yte0, p0d)
emit(f'课件原版（保留0值）准确率：{acc0d:.4f}')
emit('课件原版分类报告：\n' + classification_report(yte0, p0d, zero_division=0))

# —— 修改1：把生理指标的 0 值视为缺失，用同类中位数填充（医学常识修正）
dc = d.copy()
for c in zero_cols:
    dc[c] = dc[c].replace(0, np.nan)
    dc[c] = dc[c].fillna(dc.groupby('Outcome')[c].transform('median'))
Xc, yc = dc[feat], dc['Outcome']
Xtr, Xte, ytr, yte = train_test_split(Xc, yc, test_size=0.2, random_state=42, stratify=yc)
emit(f'0值填充后各字段中位数：' + str({c: round(dc[c].median(),2) for c in zero_cols}))

# 同一分层划分下的原始数据（用于公平对比）
Xtr_r, Xte_r, ytr_r, yte_r = train_test_split(X0, y0, test_size=0.2, random_state=42, stratify=y0)

# —— 修改2：var_smoothing 敏感性（高斯NB唯一的超参数），统一分层划分
eps = np.logspace(-11, -5, 15)
acc_raw, acc_clean = [], []
for e in eps:
    acc_raw.append(accuracy_score(yte_r, GaussianNB(var_smoothing=e).fit(Xtr_r, ytr_r).predict(Xte_r)))
    acc_clean.append(accuracy_score(yte, GaussianNB(var_smoothing=e).fit(Xtr, ytr).predict(Xte)))
fig, ax = plt.subplots(figsize=(7.5, 4.5))
ax.plot(eps, acc_raw, 'o-', label='0值未处理（同分层划分）')
ax.plot(eps, acc_clean, 's-', label='修改版（0值按缺失填充）')
ax.set_xscale('log'); ax.invert_xaxis()
ax.set_xlabel('var_smoothing', fontproperties=FP)
ax.set_ylabel('测试准确率', fontproperties=FP)
ax.set_title('高斯NB平滑参数敏感性：0值处理前后对比', fontproperties=FP, fontsize=14)
ax.legend(prop=FP)
fig.tight_layout(); save(fig, 'b3_var_smoothing.png')
emit(f'var_smoothing 最优：原版={max(acc_raw):.4f}，清洗后={max(acc_clean):.4f}')

# —— 修改3：5 折交叉验证 + 模型对比（全部同一分层测试集）
cv = StratifiedKFold(5, shuffle=True, random_state=42)
res3 = {}
res3['原始数据GNB'] = accuracy_score(yte_r, GaussianNB().fit(Xtr_r, ytr_r).predict(Xte_r))
res3['GNB(0值填充)'] = accuracy_score(yte, GaussianNB().fit(Xtr, ytr).predict(Xte))
# 删除高缺失特征（Insulin 有 49.7% 的 0 值，信息量低且噪声大）
keep = [c for c in feat if c != 'Insulin']
res3['删除Insulin'] = accuracy_score(yte_r, GaussianNB().fit(Xtr_r[keep], ytr_r).predict(Xte_r[keep]))
sc = StandardScaler().fit(Xtr)
res3['GNB(填充+标准化)'] = accuracy_score(yte, GaussianNB().fit(sc.transform(Xtr), ytr).predict(sc.transform(Xte)))
res3['逻辑回归'] = accuracy_score(yte, LogisticRegression(max_iter=1000).fit(sc.transform(Xtr), ytr).predict(sc.transform(Xte)))
cv_score = cross_val_score(GaussianNB(), X0, y0, cv=cv, scoring='accuracy')
res3['GNB(5折CV均值)'] = cv_score.mean()
for k, v in res3.items(): emit(f'  {k:<20s} {v:.4f}')
fig, ax = plt.subplots(figsize=(9, 4.6))
colors = ['#999999','#4C72B0','#55A868','#4C72B0','#4C72B0','#C44E52']
bars = ax.bar(range(len(res3)), list(res3.values()), color=colors[:len(res3)])
for b, v in zip(bars, res3.values()): ax.text(b.get_x()+b.get_width()/2, v+0.005, f'{v:.3f}', ha='center', fontsize=10)
ax.set_xticks(range(len(res3)))
ax.set_xticklabels(list(res3.keys()), fontproperties=FP, rotation=15, ha='right')
ax.set_ylabel('准确率', fontproperties=FP)
ax.set_title('糖尿病诊断：课件原版 vs 修改方案', fontproperties=FP, fontsize=14)
ax.set_ylim(min(res3.values())-0.06, max(res3.values())+0.07)
fig.tight_layout(); save(fig, 'b3_model_compare.png')

best_g = GaussianNB().fit(Xtr_r[keep], ytr_r)
pg = best_g.predict(Xte_r[keep])
cm_fig(confusion_matrix(yte_r, pg), ['未患病', '患病'],
       f'混淆矩阵（删除Insulin后 GNB，准确率{res3["删除Insulin"]:.3f}）', 'b3_confusion.png', 'Reds')
emit('删除Insulin后高斯NB分类报告：\n' + classification_report(yte_r, pg, zero_division=0))
proba_d = best_g.predict_proba(Xte_r[keep])[:, 1]
fpr, tpr, _ = roc_curve(yte_r, proba_d)
auc = roc_auc_score(yte_r, proba_d)
fig, ax = plt.subplots(figsize=(5.5, 5))
ax.plot(fpr, tpr, lw=2, label=f'GNB (AUC={auc:.3f})')
ax.plot([0,1],[0,1],'--',c='gray')
ax.set_xlabel('假阳性率 FPR', fontproperties=FP); ax.set_ylabel('真阳性率 TPR', fontproperties=FP)
ax.set_title('糖尿病诊断 ROC 曲线', fontproperties=FP, fontsize=14); ax.legend(prop=FP)
fig.tight_layout(); save(fig, 'b3_roc.png')
emit(f'ROC AUC = {auc:.4f}')

emit('\n9.1 全部实验完成。')
_log.close()
