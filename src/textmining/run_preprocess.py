#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""10.1 文本预处理：复现课件案例 + 结合理解的修改增强。

课件案例：正则清洗 / BeautifulSoup / 大小写转换 / 停用词 / 三种分词 /
          词性标注 / TF-IDF / 2-gram / Word2Vec。
修改点：
  1. 正则清洗改为保留中文（课件只保留 A-Za-z0-9，会误删所有汉字）。
  2. 停用词从硬编码小字典改为读取完整停用词表，并加装自定义领域词。
  3. 三种分词模式做对比统计，直观展示粒度差异。
  4. TF-IDF 从单文档改为多文档，输出真正的权重矩阵并做归一化。
  5. Word2Vec 用按句切分的语料训练（课件把全文当一句话训练，无意义），
     并对比不同 target_word 的相似词。
"""
import os, re, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "screenshots")
DATA = os.path.join(BASE, "DataSet")
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
plt.rcParams['font.family'] = 'Arial Unicode MS'
plt.rcParams['axes.unicode_minus'] = False

import jieba
import jieba.posseg as pseg
from sklearn.feature_extraction.text import TfidfVectorizer
from gensim.models import Word2Vec
from bs4 import BeautifulSoup

log = open(os.path.join(BASE, 'preprocess_output.txt'), 'w', encoding='utf-8')
def emit(s=''):
    print(s)
    log.write(str(s) + '\n')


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


# ---------- 1. 正则清洗：修改版保留中文 ----------
emit('===== 1. 正则表达式清洗对比 =====')
html_text = "<p>This is <b>bold</b> and <i>italic</i> text with 特殊字符 like @ and #.</p>"
old_clean = re.sub(r'[^A-Za-z0-9]+', ' ', re.sub('<.*?>', '', html_text))
new_clean = re.sub(r'[^\u4e00-\u9fa5A-Za-z0-9]+', ' ', re.sub('<.*?>', '', html_text))
emit('课件版（只保留英数）: ' + old_clean)
emit('修改版（保留中文）  : ' + new_clean)

soup = BeautifulSoup(html_text, 'html.parser')
emit('BeautifulSoup 提取文本: ' + soup.get_text())
emit('标签列表: ' + ', '.join(t.name for t in soup.find_all()))

text = "Hello world! Welcome to Python!"
words = [w.lower() for w in re.findall(r'\b\w+\b', text)]
emit('大小写转换: ' + ' '.join(words))

# ---------- 2. 停用词表 ----------
with open(os.path.join(DATA, 'cn_stopwords.txt'), encoding='utf-8') as f:
    stopwords = set(line.strip() for line in f if line.strip())
emit(f'\n停用词表规模: {len(stopwords)} 个')

test_path = os.path.join(DATA, 'test.txt')
raw_lines = open(test_path, encoding='gbk').read().splitlines()
emit(f'test.txt 行数: {len(raw_lines)}')

seg_lines, clean_lines = [], []
for line in raw_lines:
    if not line.strip():
        continue
    seg = [w for w in jieba.cut(line, cut_all=False)]
    seg_lines.append(' '.join(seg))
    clean = [w for w in seg if w not in stopwords and w.strip() and len(w) > 1]
    clean_lines.append(' '.join(clean))

emit('\n===== 2. 分词与去停用词示例（前3行） =====')
for i in range(min(3, len(seg_lines))):
    emit(f'原文  : {raw_lines[i]}')
    emit(f'分词  : {seg_lines[i]}')
    emit(f'去停用: {clean_lines[i]}')

with open(os.path.join(BASE, 'result_preprocess.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(clean_lines))

# 清洗前后词数对比图
counts_before = [len(l.split()) for l in seg_lines]
counts_after = [len(l.split()) for l in clean_lines]
fig, ax = plt.subplots(figsize=(9, 4))
x = range(1, len(counts_before) + 1)
ax.plot(x, counts_before, 'o-', label='分词后词数', color='#1565c0')
ax.plot(x, counts_after, 's-', label='去停用词后词数', color='#d32f2f')
ax.set_xlabel('句子序号'); ax.set_ylabel('词数')
ax.set_title('修改增强：去停用词前后词数对比')
ax.legend(); ax.grid(alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/p1_stopwords_effect.png', dpi=140)
plt.close(fig)

# ---------- 3. 三种分词模式对比 ----------
emit('\n===== 3. 三种分词模式对比 =====')
text3 = ('在北京市新型冠状病毒肺炎疫情防控工作第348场新闻发布会上，'
         '市委宣传部副部长、市政府新闻办主任徐和建介绍，'
         '北京已连续6天实现新冠肺炎病例数下降，昨日社会面病例数实现清零，'
         '8个区已稳定实现社会面清零，本轮疫情已得到有效控制。')
modes = {
    '精确模式': list(jieba.cut(text3, cut_all=False)),
    '全模式': list(jieba.cut(text3, cut_all=True)),
    '搜索引擎模式': list(jieba.cut_for_search(text3)),
}
for name, segs in modes.items():
    emit(f'{name}（{len(segs)}词）: ' + '/'.join(segs[:30]) + ' ...')

fig, ax = plt.subplots(figsize=(6, 4))
bars = ax.bar(list(modes), [len(v) for v in modes.values()],
              color=['#1565c0', '#90a4ae', '#2e7d32'], width=.55)
for b, v in zip(bars, [len(v) for v in modes.values()]):
    ax.text(b.get_x()+b.get_width()/2, v, str(v), ha='center', va='bottom')
ax.set_ylabel('分词数量'); ax.set_title('三种分词模式产出词数对比')
ax.grid(axis='y', alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/p2_seg_modes.png', dpi=140)
plt.close(fig)

# 词性标注（用固定文本代替 input()）
emit('\n===== 4. 词性标注示例 =====')
pos_text = '北京已连续6天实现新冠肺炎病例数下降'
pos_result = [(w, f) for w, f in pseg.cut(pos_text)]
emit(' '.join(f'{w}/{f}' for w, f in pos_result))

# ---------- 5. TF-IDF 多文档矩阵 ----------
emit('\n===== 5. TF-IDF 特征（修改版：多文档） =====')
docs = seg_lines if seg_lines else [' '.join(jieba.cut(text3))]
vec = TfidfVectorizer(max_features=30)
tfidf = vec.fit_transform(docs)
features = vec.get_feature_names_out()
emit(f'特征词数: {len(features)}, 矩阵形状: {tfidf.shape}')
emit('Top特征词: ' + ', '.join(features[:20]))

# 第一句 TF-IDF Top10
row = tfidf.toarray()[0]
top_idx = row.argsort()[::-1][:10]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.barh([features[i] for i in top_idx][::-1], [row[i] for i in top_idx][::-1], color='#1565c0')
ax.set_xlabel('TF-IDF 权重'); ax.set_title('修改增强：首句 TF-IDF 权重 Top10')
ax.grid(axis='x', alpha=.3); cn(ax)
fig.tight_layout(); fig.savefig(f'{OUT}/p3_tfidf_top.png', dpi=140)
plt.close(fig)

# 2-gram
vec2 = TfidfVectorizer(ngram_range=(2, 2), max_features=25)
tfidf2 = vec2.fit_transform(docs)
emit(f'2-gram 特征数: {len(vec2.get_feature_names_out())}')
emit('2-gram 示例: ' + ', '.join(vec2.get_feature_names_out()[:12]))

# ---------- 6. Word2Vec（修改版：按句训练） ----------
emit('\n===== 6. Word2Vec 词向量 =====')
with open(os.path.join(DATA, '二十大报告.txt'), encoding='utf-8') as f:
    report = f.read()
# 按标点切句，每句分词成独立文档（课件把全文当一条，无法学到上下文）
sentences = re.split(r'[。！？；\n]', report)
corpus = []
for s in sentences:
    if not s.strip():
        continue
    words = [w for w in jieba.lcut(s) if len(w) > 1 and w not in stopwords]
    if len(words) >= 2:
        corpus.append(words)
emit(f'有效句子数: {len(corpus)}, 总词数: {sum(len(s) for s in corpus)}')
# 语料仅约 5 千词，维度取 30 并增加到 50 轮，避免高维向量在小语料上过拟合（相似度全为 1）
w2v = Word2Vec(sentences=corpus, vector_size=30, window=5, min_count=2,
               workers=1, seed=42, epochs=50)
emit(f'词表大小: {len(w2v.wv.index_to_key)}')
for target in ['发展', '人民', '改革']:
    if target in w2v.wv:
        sims = w2v.wv.most_similar(target, topn=10)
        emit(f"与'{target}'最相似的词: " + ', '.join(f'{w}({s:.3f})' for w, s in sims))
        fig, ax = plt.subplots(figsize=(7, 4.5))
        ax.barh([w for w, _ in sims][::-1], [s for _, s in sims][::-1], color='#2e7d32')
        ax.set_xlabel('余弦相似度'); ax.set_title(f'与“{target}”最相似的10个词')
        ax.grid(axis='x', alpha=.3); cn(ax)
        fig.tight_layout()
        fig.savefig(f'{OUT}/p4_word2vec_{target}.png', dpi=140)
        plt.close(fig)

emit('\n10.1 实验完成，截图与输出已保存。')
log.close()
