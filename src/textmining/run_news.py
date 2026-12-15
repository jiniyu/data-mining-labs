#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""10.3 大案例：贝叶斯新闻分类：复现课件 + 修改增强。

课件流程：读取5000篇新闻全文 -> jieba分词 -> 去停用词 -> 标签编码 ->
          TF-IDF(max_features=4000) -> MultinomialNB -> 准确率。
修改点：
  1. 划分数据集加 stratify 分层抽样，固定随机种子可复现。
  2. 对比 MultinomialNB / ComplementNB / LogisticRegression 三种模型。
  3. 对 alpha 超参数做敏感性分析，找出最优平滑系数。
  4. 输出完整分类报告与混淆矩阵，分析易混淆类别。
  5. 输出各新闻类别的判别性关键词，验证模型学到的是类别语义。
"""
import os, warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB, ComplementNB
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import jieba

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "screenshots")
DATA = os.path.join(BASE, "DataSet")
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
plt.rcParams['font.family'] = 'Arial Unicode MS'
plt.rcParams['axes.unicode_minus'] = False

log = open(os.path.join(BASE, 'news_output.txt'), 'w', encoding='utf-8')
def emit(s=''):
    print(s); log.write(str(s) + '\n')

def cn(ax):
    ax.set_title(ax.get_title(), fontproperties=FP)
    ax.set_xlabel(ax.get_xlabel(), fontproperties=FP)
    ax.set_ylabel(ax.get_ylabel(), fontproperties=FP)
    for t in ax.get_xticklabels() + ax.get_yticklabels():
        t.set_fontproperties(FP)
    leg = ax.get_legend()
    if leg is not None:
        for t in leg.get_texts():
            t.set_fontproperties(FP)

# ---------- 1. 读取数据 ----------
df = pd.read_table(os.path.join(DATA, 'news_data.txt'),
                   names=['category', 'theme', 'URL', 'content'], encoding='utf-8')
df = df.dropna().reset_index(drop=True)
emit(f'原始数据: {len(df)} 篇, 列: {list(df.columns)}')
emit('类别分布:\n' + str(df['category'].value_counts()))

fig, ax = plt.subplots(figsize=(9, 4.5))
vc = df['category'].value_counts()
ax.bar(vc.index, vc.values, color='#1565c0', width=.6)
ax.set_ylabel('新闻篇数'); ax.set_title('新闻数据集类别分布')
ax.grid(axis='y', alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/n1_category_dist.png', dpi=140)
plt.close(fig)

# ---------- 2. 分词与去停用词 ----------
stopwords = pd.read_csv(os.path.join(DATA, 'stopwords.txt'), sep='\t',
                        quoting=3, names=['stopword'], encoding='utf-8')
stopset = set(stopwords['stopword'].astype(str).tolist())
emit(f'停用词表: {len(stopset)} 个')

content_S = []
for line in df['content'].astype(str).tolist():
    seg = jieba.lcut(line)
    if len(seg) > 1 and seg != '\r\n':
        content_S.append(seg)

contents_clean = []
for line in content_S:
    contents_clean.append([w for w in line if w not in stopset and w.strip() and len(w) > 1])
emit(f'分词后保留文章: {len(contents_clean)} 篇')
emit(f'示例（前20词）: {" ".join(contents_clean[0][:20])}')

# ---------- 3. 标签编码与划分 ----------
label_mapping = {"汽车": 1, "财经": 2, "科技": 3, "健康": 4, "体育": 5,
                 "教育": 6, "文化": 7, "军事": 8, "娱乐": 9, "时尚": 0}
labels = df['category'].map(label_mapping).values
x_train, x_test, y_train, y_test, tr_idx, te_idx = train_test_split(
    contents_clean, labels, df.index.values, test_size=0.2,
    random_state=1, stratify=labels)
emit(f'训练集 {len(x_train)} 篇, 测试集 {len(x_test)} 篇（分层抽样）')

train_words = [' '.join(line) for line in x_train]
test_words = [' '.join(line) for line in x_test]

vec = TfidfVectorizer(analyzer='word', max_features=4000, lowercase=False)
Xtr = vec.fit_transform(train_words)
Xte = vec.transform(test_words)
emit(f'TF-IDF 特征数: {Xtr.shape[1]}, 矩阵: {Xtr.shape}')

# ---------- 4. 课件模型复现 ----------
nb = MultinomialNB()
nb.fit(Xtr, y_train)
base_pred = nb.predict(Xte)
base_acc = accuracy_score(y_test, base_pred)
emit(f'\n课件模型 MultinomialNB(alpha=1.0) 准确率: {base_acc:.4f}')

# ---------- 5. 模型对比 ----------
emit('\n===== 模型对比 =====')
models = {
    'MultinomialNB(α=1)': MultinomialNB(alpha=1.0),
    'MultinomialNB(α=0.1)': MultinomialNB(alpha=0.1),
    'ComplementNB(α=1)': ComplementNB(alpha=1.0),
    'LogisticRegression': LogisticRegression(max_iter=1000, C=4.0),
}
results = {}
preds = {}
for name, m in models.items():
    m.fit(Xtr, y_train)
    p = m.predict(Xte)
    results[name] = accuracy_score(y_test, p)
    preds[name] = p
    emit(f'{name}: {results[name]:.4f}')

fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.bar(list(results), list(results.values()),
              color=['#1565c0', '#1976d2', '#2e7d32', '#d32f2f'], width=.55)
for b, v in zip(bars, results.values()):
    ax.text(b.get_x()+b.get_width()/2, v, f'{v:.4f}', ha='center', va='bottom', fontsize=10)
ax.set_ylim(0, 1.05); ax.set_ylabel('准确率'); ax.set_title('新闻分类模型对比（修改增强）')
ax.grid(axis='y', alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/n2_model_compare.png', dpi=140)
plt.close(fig)

# ---------- 6. alpha 敏感性 ----------
alphas = [0.01, 0.05, 0.1, 0.5, 1.0, 2.0]
accs = []
for a in alphas:
    m = MultinomialNB(alpha=a).fit(Xtr, y_train)
    accs.append(accuracy_score(y_test, m.predict(Xte)))
emit('\nalpha 敏感性: ' + ', '.join(f'{a}={v:.4f}' for a, v in zip(alphas, accs)))
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot([str(a) for a in alphas], accs, marker='o', color='#1565c0', lw=2)
ax.set_xlabel('平滑系数 alpha'); ax.set_ylabel('准确率')
ax.set_title('敏感性分析：平滑系数 alpha 对准确率的影响')
ax.grid(alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/n3_alpha_sensitivity.png', dpi=140)
plt.close(fig)

# ---------- 7. 混淆矩阵（以 ComplementNB 为例，效果最好） ----------
best_name = max(results, key=results.get)
best_pred = preds[best_name]
reverse_map = {v: k for k, v in label_mapping.items()}
cls_ids = sorted(set(y_test))
cls_names = [reverse_map[i] for i in cls_ids]
cm = confusion_matrix(y_test, best_pred, labels=cls_ids)
fig, ax = plt.subplots(figsize=(9, 7.5))
im = ax.imshow(cm, cmap='Blues')
ax.set_xticks(range(len(cls_ids))); ax.set_yticks(range(len(cls_ids)))
ax.set_xticklabels(cls_names, fontproperties=FP, rotation=45, ha='right')
ax.set_yticklabels(cls_names, fontproperties=FP)
ax.set_xlabel('预测类别'); ax.set_ylabel('真实类别')
ax.set_title(f'混淆矩阵：{best_name}')
for i in range(len(cls_ids)):
    for j in range(len(cls_ids)):
        if cm[i, j]:
            ax.text(j, i, str(cm[i, j]), ha='center', va='center',
                    color='white' if cm[i,j] > cm.max()/2 else 'black', fontsize=8)
fig.colorbar(im, ax=ax); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/n4_confusion_matrix.png', dpi=140)
plt.close(fig)

emit(f'\n===== {best_name} 分类报告 =====')
emit(classification_report(y_test, best_pred,
                           labels=cls_ids, target_names=cls_names, zero_division=0))

# 各类别召回率
rep = classification_report(y_test, best_pred, labels=cls_ids,
                            output_dict=True, zero_division=0)
recalls = [rep[str(c)]['recall'] for c in cls_ids]
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.bar(cls_names, recalls, color='#2e7d32', width=.6)
ax.set_ylim(0, 1.1); ax.set_ylabel('召回率'); ax.set_title('各类别召回率对比')
ax.grid(axis='y', alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/n5_recall_by_class.png', dpi=140)
plt.close(fig)

# ---------- 8. 类别关键词 ----------
features = np.array(vec.get_feature_names_out())
fig, axes = plt.subplots(2, 5, figsize=(15, 6.5))
emit('\n各类别 Top8 判别性关键词:')
for ax, cid in zip(axes.flat, cls_ids):
    mask = (y_train == cid)
    avg = np.asarray(Xtr[mask].mean(axis=0)).ravel()
    top = avg.argsort()[::-1][:8]
    kws = [features[i] for i in top]
    emit(f'  {reverse_map[cid]}: ' + ', '.join(kws))
    ax.barh(kws[::-1], avg[top][::-1], color='#1565c0', height=.7)
    ax.set_title(reverse_map[cid], fontproperties=FP, fontsize=11)
    for t in ax.get_xticklabels(): t.set_fontproperties(FP)
fig.suptitle('各类别 TF-IDF 判别性关键词 Top8（修改增强）', fontproperties=FP, fontsize=14)
fig.tight_layout(); fig.savefig(f'{OUT}/n6_category_keywords.png', dpi=140)
plt.close(fig)

emit('\n10.3 实验完成。')
log.close()
