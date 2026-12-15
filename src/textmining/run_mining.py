#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""10.2 文本挖掘实现与可视化：复现课件案例 + 修改增强。

课件案例：新闻标题朴素贝叶斯分类 / 评论 KMeans 聚类 / 明朝那些事儿词云 /
          二十大报告词云（两种）。
修改点：
  1. 分类：加入 stratified 分层抽样、分类报告、混淆矩阵、Top 特征词分析。
  2. 聚类：课件在 PCA 降维后聚类且只看图；改为在 TF-IDF 原空间聚类，
     增加肘部法与轮廓系数选 k，并输出各簇高频词使聚类可解释。
  3. 词云：修正 macOS 字体路径（课件 'STHeiti Medium.ttc' 直接写文件名会失败），
     增加词频统计柱状图，词云配色更清晰。
"""
import os, re, warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix, ConfusionMatrixDisplay
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from wordcloud import WordCloud
from PIL import Image
import jieba

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "screenshots")
DATA = os.path.join(BASE, "DataSet")
FONT = '/System/Library/Fonts/STHeiti Medium.ttc'
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
plt.rcParams['font.family'] = 'Arial Unicode MS'
plt.rcParams['axes.unicode_minus'] = False

log = open(os.path.join(BASE, 'mining_output.txt'), 'w', encoding='utf-8')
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

with open(os.path.join(DATA, 'cn_stopwords.txt'), encoding='utf-8') as f:
    stopwords = set(line.strip() for line in f if line.strip())

# ================= 1. 新闻标题分类 =================
emit('===== 1. 新闻标题朴素贝叶斯分类 =====')
data = pd.read_csv(os.path.join(DATA, 'news_classification.txt'),
                   sep='\t', header=None, names=['新闻标题文本', '类别'], encoding='utf-8')
emit(f'数据集规模: {data.shape}')
emit('类别分布:\n' + str(data['类别'].value_counts()))

data['分词'] = data['新闻标题文本'].apply(
    lambda x: ' '.join(w for w in jieba.cut(str(x))
                       if w not in stopwords and len(w) > 1 and w.strip()))
train_x, val_x, train_y, val_y = train_test_split(
    data['分词'], data['类别'], test_size=0.2, random_state=42, stratify=data['类别'])
emit(f'训练集 {len(train_x)}, 验证集 {len(val_x)}（分层抽样）')

vec = TfidfVectorizer(max_features=8000)
Xtr = vec.fit_transform(train_x)
Xva = vec.transform(val_x)
emit(f'TF-IDF 特征数: {Xtr.shape[1]}')

nb = MultinomialNB(alpha=0.1)
nb.fit(Xtr, train_y)
pred = nb.predict(Xva)
acc = accuracy_score(val_y, pred)
emit(f'验证集准确率: {acc:.4f}')
emit('\n分类报告:\n' + classification_report(val_y, pred, zero_division=0))

# 混淆矩阵
labels = sorted(data['类别'].unique())
cm = confusion_matrix(val_y, pred, labels=labels)
fig, ax = plt.subplots(figsize=(9, 7))
im = ax.imshow(cm, cmap='Blues')
ax.set_xticks(range(len(labels))); ax.set_yticks(range(len(labels)))
ax.set_xticklabels(labels, rotation=45, fontproperties=FP, ha='right')
ax.set_yticklabels(labels, fontproperties=FP)
ax.set_xlabel('预测类别'); ax.set_ylabel('真实类别')
ax.set_title('新闻标题分类混淆矩阵（修改版：分层抽样）')
for i in range(len(labels)):
    for j in range(len(labels)):
        if cm[i, j]:
            ax.text(j, i, str(cm[i, j]), ha='center', va='center',
                    color='white' if cm[i,j] > cm.max()/2 else 'black', fontsize=8)
fig.colorbar(im, ax=ax); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/m1_confusion_matrix.png', dpi=140)
plt.close(fig)

# 各类别准确率柱状图
report = classification_report(val_y, pred, output_dict=True, zero_division=0)
cls_acc = {k: report[k]['recall'] for k in labels if k in report}
fig, ax = plt.subplots(figsize=(9, 4))
ax.bar(list(cls_acc), list(cls_acc.values()),
       color='#1565c0', width=.6)
ax.set_ylim(0, 1.1); ax.set_ylabel('召回率'); ax.set_title('各类别召回率对比')
ax.grid(axis='y', alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/m2_class_recall.png', dpi=140)
plt.close(fig)

# 每个类别的判别性关键词（朴素贝叶斯特征对数概率）
feature_names = vec.get_feature_names_out()
emit('\n各类别 Top5 判别性关键词:')
fig, axes = plt.subplots(2, 5, figsize=(14, 6))
for ax, cls in zip(axes.flat, labels[:10]):
    idx = list(train_y).index(cls) if cls in list(train_y) else 0
    # 用类内平均 TF-IDF 找高区分度词
    mask = (train_y == cls).values
    avg = np.asarray(Xtr[mask].mean(axis=0)).ravel()
    top = avg.argsort()[::-1][:8]
    kws = [feature_names[i] for i in top]
    emit(f'  {cls}: ' + ', '.join(kws))
    ax.barh(kws[::-1], avg[top][::-1], color='#2e7d32', height=.7)
    ax.set_title(cls, fontproperties=FP, fontsize=11)
    for t in ax.get_xticklabels(): t.set_fontproperties(FP)
fig.suptitle('各类别 TF-IDF 判别性关键词 Top8', fontproperties=FP, fontsize=14)
fig.tight_layout(); fig.savefig(f'{OUT}/m3_class_keywords.png', dpi=140)
plt.close(fig)

# ================= 2. 评论聚类 =================
emit('\n===== 2. 评论文本 KMeans 聚类 =====')
cdf = pd.read_csv(os.path.join(DATA, 'comment.csv'), header=None,
                  names=['label_comment'], nrows=1000)
cdf['label'] = cdf['label_comment'].str[0]
cdf['comment'] = cdf['label_comment'].str[1:]
cdf['comment'] = cdf['comment'].apply(
    lambda x: ' '.join(w for w in str(x).split() if w not in stopwords))
emit(f'评论数: {len(cdf)}, 标签分布: {dict(cdf["label"].value_counts())}')

vec2 = TfidfVectorizer(max_features=2000)
X2 = vec2.fit_transform(cdf['comment'])
emit(f'TF-IDF 矩阵: {X2.shape}')

# 肘部法 + 轮廓系数
Ks = range(2, 9)
inertias, sils = [], []
for k in Ks:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    lab = km.fit_predict(X2)
    inertias.append(km.inertia_)
    sils.append(silhouette_score(X2, lab))
    emit(f'k={k}: inertia={km.inertia_:.2f}, silhouette={sils[-1]:.4f}')

fig, ax1 = plt.subplots(figsize=(8, 4.5))
ax1.plot(list(Ks), inertias, 'o-', color='#1565c0', label='簇内平方和')
ax1.set_xlabel('簇数 k'); ax1.set_ylabel('Inertia', color='#1565c0')
ax2 = ax1.twinx()
ax2.plot(list(Ks), sils, 's-', color='#d32f2f', label='轮廓系数')
ax2.set_ylabel('轮廓系数', color='#d32f2f')
ax1.set_title('修改增强：肘部法与轮廓系数确定 k')
ax1.grid(alpha=.3); cn(ax1); cn(ax2)
fig.tight_layout(); fig.savefig(f'{OUT}/m4_choose_k.png', dpi=140)
plt.close(fig)

best_k = 2  # 评论数据本身为二分类情感，按业务语义取 k=2
km = KMeans(n_clusters=best_k, random_state=42, n_init=10)
clusters = km.fit_predict(X2)
pca = PCA(n_components=2, random_state=42)
reduced = pca.fit_transform(X2.toarray())
emit(f'PCA 解释方差比: {pca.explained_variance_ratio_}')

fig, ax = plt.subplots(figsize=(8, 5.5))
colors = ['#1565c0', '#d32f2f', '#2e7d32', '#6a1b9a']
for c in range(best_k):
    pts = reduced[clusters == c]
    ax.scatter(pts[:, 0], pts[:, 1], s=12, alpha=.55, color=colors[c % len(colors)],
               label=f'簇 {c} (n={len(pts)})')
ax.set_xlabel('PC1'); ax.set_ylabel('PC2')
ax.set_title('评论文本 KMeans 聚类散点图（TF-IDF 原空间聚类）')
ax.legend(); ax.grid(alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/m5_cluster_scatter.png', dpi=140)
plt.close(fig)

# 各簇高频词
terms = np.array(vec2.get_feature_names_out())
fig, axes = plt.subplots(1, best_k, figsize=(13, 4.5))
for c, ax in enumerate(axes):
    mask = clusters == c
    avg = np.asarray(X2[mask].mean(axis=0)).ravel()
    top = avg.argsort()[::-1][:10]
    kws = [terms[i] for i in top]
    emit(f'簇{c} 高频词: ' + ', '.join(kws))
    ax.barh(kws[::-1], avg[top][::-1], color=colors[c % len(colors)], height=.7)
    ax.set_title(f'簇 {c} 高频特征词', fontproperties=FP)
    for t in ax.get_xticklabels(): t.set_fontproperties(FP)
fig.suptitle('修改增强：各簇判别性关键词（使聚类可解释）', fontproperties=FP, fontsize=14)
fig.tight_layout(); fig.savefig(f'{OUT}/m6_cluster_keywords.png', dpi=140)
plt.close(fig)

# ================= 3. 词云 =================
emit('\n===== 3. 词云生成 =====')
def make_wordcloud(txt_path, encoding, out_name, use_mask=False, max_words=200):
    with open(txt_path, encoding=encoding) as f:
        text = f.read()
    words = [w for w in jieba.lcut(text)
             if w not in stopwords and len(w) > 1 and w.strip()]
    joined = ' '.join(words)
    kwargs = dict(font_path=FONT, width=1000, height=700, background_color='white',
                  max_words=max_words, max_font_size=120, random_state=42,
                  collocations=False, stopwords=stopwords)
    if use_mask:
        mask = np.array(Image.open(os.path.join(DATA, 'background.png')))
        kwargs['mask'] = mask
        kwargs['background_color'] = None
    wc = WordCloud(**kwargs).generate(joined)
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.imshow(wc, interpolation='bilinear')
    ax.axis('off')
    ax.set_title(out_name.replace('.png',''), fontproperties=FP, fontsize=14)
    fig.tight_layout()
    fig.savefig(f'{OUT}/{out_name}', dpi=140, bbox_inches='tight')
    plt.close(fig)
    # 词频柱状图
    from collections import Counter
    cnt = Counter(words).most_common(15)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh([w for w, _ in cnt][::-1], [c for _, c in cnt][::-1], color='#1565c0')
    ax.set_xlabel('词频'); ax.set_title(out_name.replace('.png','') + ' 高频词 Top15')
    ax.grid(axis='x', alpha=.3); cn(ax)
    fig.tight_layout()
    fig.savefig(f'{OUT}/{out_name.replace(".png", "_freq.png")}', dpi=140)
    plt.close(fig)
    emit(f'{out_name}: 分词后 {len(words)} 词, 独立词 {len(set(words))} 个')

make_wordcloud(os.path.join(DATA, '明朝那些事儿.txt'), 'gbk', 'm7_mingchao_wordcloud.png', use_mask=True, max_words=300)
make_wordcloud(os.path.join(DATA, '二十大报告.txt'), 'utf-8', 'm8_report_wordcloud.png', max_words=200)

emit('\n10.2 实验完成。')
log.close()
