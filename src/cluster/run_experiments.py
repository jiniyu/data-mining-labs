# -*- coding: utf-8 -*-
"""
第六章 聚类分析 实验脚本
6.1 基于划分的聚类：K-means / K-means++（含教材代码复现 + 改进）
6.2 基于层次的聚类：AGNES / DIANA（含教材代码复现 + 改进）
6.3 基于密度的聚类：数据集中断且无实验代码，报告中说明
"""
import os
import sys
import json
import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import PCA
from sklearn import metrics
from scipy.cluster.hierarchy import dendrogram, linkage

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "cluster")
SHOT = os.path.join(OUT, "screenshots")
os.makedirs(SHOT, exist_ok=True)

log = []
def P(*args):
    s = ' '.join(str(a) for a in args)
    print(s)
    log.append(s)

from matplotlib import font_manager as fm
CN_FONT = '/System/Library/Fonts/Supplemental/Arial Unicode.ttf'
fm.fontManager.addfont(CN_FONT)
_cn = fm.FontProperties(fname=CN_FONT).get_name()
plt.rcParams['font.family'] = _cn
plt.rcParams['font.sans-serif'] = [_cn]
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 120
P("中文字体:", _cn, CN_FONT)

FIG = {'n': 0}
def savefig(name):
    FIG['n'] += 1
    p = os.path.join(SHOT, f"fig{FIG['n']:02d}_{name}.png")
    plt.tight_layout()
    plt.savefig(p, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close('all')
    P(f"[截图] {os.path.basename(p)}")
    return p

P("="*70)
P("第六章 聚类分析实验  ——  运行日志")
P("环境: Python 3.13 / scikit-learn 1.9.1 / pandas 3.0 / numpy 2.5")
P("="*70)

# ======================================================================
# 实验 6.1-A  K-means（客户分群）
# ======================================================================
P("\n" + "#"*70)
P("实验 6.1-A  K-means 客户分群（教材 1. kmeans.ipynb 复现与改进）")
P("#"*70)

df = pd.read_csv(os.path.join(BASE, "6.1 基于划分的聚类/DataSet/kmeans.csv"))
P("数据形状:", df.shape, "| 字段:", list(df.columns))
P("缺失值总数:", int(df.isnull().sum().sum()))
P("字段取值示例:\n", df.head(3).to_string())

feat = df.drop('ID', axis=1)
scaler = StandardScaler()
scaled = scaler.fit_transform(feat)
P("\n--- 教材代码：KMeans(n_clusters=3, random_state=42) ---")
km = KMeans(n_clusters=3, random_state=42, n_init=10).fit(scaled)
df['Cluster'] = km.labels_
cnt = df['Cluster'].value_counts().sort_index()
P("各类客户数量:\n", cnt.to_string())
P("各类客户占比:\n", (cnt/len(df)*100).round(2).to_string())

# 复现原图：散点 + 饼图
plt.figure(figsize=(13,5))
plt.subplot(1,2,1)
plt.scatter(df['Age'], df['Income'], c=df['Cluster'], cmap='viridis', s=22, alpha=.8)
plt.xlabel('年龄 Age'); plt.ylabel('收入 Income')
plt.title('教材复现：年龄 vs 收入的 K-means 聚类 (k=3)')
plt.colorbar(label='簇')
plt.subplot(1,2,2)
plt.pie(cnt, labels=[f'簇{i}' for i in cnt.index], autopct='%1.1f%%', startangle=140,
        colors=sns.color_palette('viridis', 3))
plt.title('教材复现：聚类比例')
plt.axis('equal')
savefig('kmeans_original')

# 图：标准化前后对比（改进点1）
plt.figure(figsize=(12,4.5))
plt.subplot(1,2,1)
plt.scatter(df['Age'], df['Income'], c=df['Cluster'], cmap='viridis', s=18, alpha=.8)
plt.xlabel('Age'); plt.ylabel('Income'); plt.title('原始量纲散点（Age-Income）')
plt.subplot(1,2,2)
plt.scatter(scaled[:, 2], scaled[:, 4], c=df['Cluster'], cmap='viridis', s=18, alpha=.8)
plt.scatter(km.cluster_centers_[:,2], km.cluster_centers_[:,4], c='red', marker='X', s=160, label='质心')
plt.xlabel('标准化 Age'); plt.ylabel('标准化 Income'); plt.title('标准化空间 + 质心')
plt.legend()
savefig('kmeans_scaled_centers')

# 图：热力图（教材原步骤8，簇均值画像）
plt.figure(figsize=(11,5))
hm = df.groupby('Cluster').mean(numeric_only=True).drop(columns=['ID'], errors='ignore')
sns.heatmap(hm, annot=True, fmt='.2f', cmap='coolwarm', linewidths=.5)
plt.title('教材复现：各簇特征均值热力图（簇画像）')
savefig('kmeans_heatmap')

# ---- 改进1：肘部法 + 轮廓系数共同确定 k ----
P("\n--- 改进1：肘部法(SSE) + 轮廓系数确定最佳 k ---")
ks = range(2, 9)
sse, sil = [], []
for k in ks:
    m = KMeans(n_clusters=k, random_state=42, n_init=10).fit(scaled)
    sse.append(m.inertia_)
    sil.append(metrics.silhouette_score(scaled, m.labels_))
for k, a, b in zip(ks, sse, sil):
    P(f"  k={k}  SSE={a:10.2f}  轮廓系数={b:.4f}")
best_k = list(ks)[int(np.argmax(sil))]
P(f"轮廓系数最优 k = {best_k} (silhouette={max(sil):.4f}); 教材固定 k=3")

plt.figure(figsize=(12,4.6))
plt.subplot(1,2,1)
plt.plot(list(ks), sse, 'o-', color='#2f7dfc', lw=2)
plt.xlabel('k'); plt.ylabel('SSE (簇内平方和)'); plt.title('肘部法：SSE 随 k 变化')
plt.axvline(best_k, color='red', ls='--', alpha=.7)
plt.subplot(1,2,2)
plt.plot(list(ks), sil, 'o-', color='#3ddc97', lw=2)
plt.xlabel('k'); plt.ylabel('Silhouette'); plt.title('轮廓系数随 k 变化（越大越好）')
plt.axvline(best_k, color='red', ls='--', alpha=.7)
savefig('kmeans_k_selection')

# ---- 改进2：不同初始化策略对比 ----
P("\n--- 改进2：K-means 初始化策略对比（random vs k-means++）---")
for init in ['random', 'k-means++']:
    ms = [KMeans(n_clusters=3, init=init, random_state=i, n_init=1).fit(scaled) for i in range(10)]
    inert = [m.inertia_ for m in ms]
    P(f"  init={init:10s}  10次SSE均值={np.mean(inert):.2f}  标准差={np.std(inert):.2f}  "
      f"最好={min(inert):.2f}  最差={max(inert):.2f}")
P("  说明：k-means++ 通过距离加权选初始中心，SSE 更稳定且更接近最优。")

# 保存结果
df.to_csv(os.path.join(OUT, 'kmeans_results.csv'), index=False, encoding='utf-8-sig')

# ======================================================================
# 实验 6.1-B  K-means++（信用卡客户分群）
# ======================================================================
P("\n" + "#"*70)
P("实验 6.1-B  K-means++ 信用卡客户分群（教材 2. kmeans++.ipynb 复现与改进）")
P("#"*70)

data = pd.read_csv(os.path.join(BASE, "6.1 基于划分的聚类/DataSet/kmeans++.csv"))
P("数据形状:", data.shape)
P("缺失值列数:", int((data.isnull().sum()>0).sum()), "| 缺失值总数:", int(data.isnull().sum().sum()))

features = ['BALANCE','BALANCE_FREQUENCY','PURCHASES','ONEOFF_PURCHASES','INSTALLMENTS_PURCHASES',
 'CASH_ADVANCE','PURCHASES_FREQUENCY','ONEOFF_PURCHASES_FREQUENCY','PURCHASES_INSTALLMENTS_FREQUENCY',
 'CASH_ADVANCE_FREQUENCY','CASH_ADVANCE_TRX','PURCHASES_TRX','CREDIT_LIMIT','PAYMENTS',
 'MINIMUM_PAYMENTS','PRC_FULL_PAYMENT','TENURE']
imp = SimpleImputer(strategy='mean')
data[features] = imp.fit_transform(data[features])
sc2 = StandardScaler()
data_scaled = sc2.fit_transform(data[features])

P("\n--- 教材代码：KMeans(n_clusters=4, init='k-means++', max_iter=300, n_init=10, random_state=0) ---")
km2 = KMeans(n_clusters=4, init='k-means++', max_iter=300, n_init=10, random_state=0)
data['cluster'] = km2.fit_predict(data_scaled)
c2 = data['cluster'].value_counts().sort_index()
P("各簇客户数:\n", c2.to_string())
P("各簇占比:\n", (c2/len(data)*100).round(2).to_string())

# 复现原图：饼图 + 相关性热力图
plt.figure(figsize=(14,6))
plt.subplot(1,2,1)
data['cluster'].value_counts().plot(kind='pie', autopct='%1.1f%%', startangle=90,
    colors=['skyblue','yellowgreen','orange','pink'])
plt.title('教材复现：K-means++ 客户分群占比'); plt.ylabel('')
plt.subplot(1,2,2)
corr = data[features].corr()
sns.heatmap(corr, cmap='coolwarm', cbar_kws={'shrink':.8})
plt.title('教材复现：特征相关性热力图')
savefig('kmeanspp_original')

# 改进：簇画像（关键特征均值，标准化后）
P("\n--- 改进：4 个客户簇的关键特征画像（标准化均值）---")
prof = pd.DataFrame(data_scaled, columns=features).groupby(data['cluster']).mean()
key = ['BALANCE','PURCHASES','CASH_ADVANCE','PURCHASES_FREQUENCY','CREDIT_LIMIT','PAYMENTS','TENURE']
P(prof[key].round(2).to_string())

plt.figure(figsize=(12,5))
sns.heatmap(prof[key].T, annot=True, fmt='.2f', cmap='RdYlGn', linewidths=.5)
plt.title('改进：K-means++ 各簇关键特征画像（标准化均值）')
plt.ylabel('特征'); plt.xlabel('簇')
savefig('kmeanspp_profile')

# 改进：k 选择与轮廓系数
P("\n--- 改进：k=2~7 的轮廓系数（信用卡客户）---")
sil2=[]
for k in range(2,8):
    m=KMeans(n_clusters=k, init='k-means++', n_init=10, random_state=0).fit(data_scaled)
    sil2.append(metrics.silhouette_score(data_scaled, m.labels_))
    P(f"  k={k}  silhouette={sil2[-1]:.4f}")
P(f"  最优 k={list(range(2,8))[int(np.argmax(sil2))]}, 教材固定 k=4")

plt.figure(figsize=(7,4.5))
plt.plot(list(range(2,8)), sil2, 'o-', color='#9b8cff', lw=2)
plt.xlabel('k'); plt.ylabel('Silhouette'); plt.title('K-means++ 轮廓系数随 k 变化')
plt.axvline(list(range(2,8))[int(np.argmax(sil2))], color='red', ls='--')
savefig('kmeanspp_k_select')

data.to_csv(os.path.join(OUT, 'K-means++_results.csv'), index=False, encoding='utf-8-sig')

# ======================================================================
# 实验 6.2  层次聚类（文本）
# ======================================================================
P("\n" + "#"*70)
P("实验 6.2  AGNES / DIANA 层次聚类（教材 层次聚类.ipynb 复现与改进）")
P("#"*70)

txt = pd.read_csv(os.path.join(BASE, "6.2 基于层次的聚类/DataSet/层次聚类data.csv"), sep='\t')
P("数据形状:", txt.shape, "| 字段:", list(txt.columns))
P(f"qid 取值数量: {txt['qid'].nunique()}（qid 为文档唯一编号，非类别标签；数据无监督标签）")
P("文本样例:\n", txt.head(3).to_string()[:600])

vec = TfidfVectorizer(max_features=1000, stop_words='english')
X = vec.fit_transform(txt['text_a'])
P("TF-IDF 矩阵:", X.shape, "| 稀疏度: %.2f%%" % (100*(1-X.nnz/(X.shape[0]*X.shape[1]))))

Xd = X.toarray()
P("\n--- 教材代码：AGNES(n_clusters=3, ward) / DIANA(n_clusters=3, complete+euclidean) ---")
agnes = AgglomerativeClustering(n_clusters=3).fit_predict(Xd)
diana = AgglomerativeClustering(n_clusters=3, linkage='complete', metric='euclidean').fit_predict(Xd)
P("AGNES 各类数量:\n", pd.Series(agnes).value_counts().sort_index().to_string())
P("DIANA 各类数量:\n", pd.Series(diana).value_counts().sort_index().to_string())
a_s = metrics.silhouette_score(Xd, agnes, metric='euclidean')
d_s = metrics.silhouette_score(Xd, diana, metric='euclidean')
P(f"AGNES 轮廓系数 = {a_s:.4f}")
P(f"DIANA 轮廓系数 = {d_s:.4f}")

# 教材复现图：PCA 散点
pca = PCA(n_components=2, random_state=42)
Xr = pca.fit_transform(Xd)
P("PCA 累计解释方差: %.2f%%" % (100*pca.explained_variance_ratio_.sum()))

plt.figure(figsize=(13,5.5))
plt.subplot(1,2,1)
plt.scatter(Xr[:,0], Xr[:,1], c=agnes, cmap='Set1', s=16, alpha=.55)
plt.title(f'教材复现：AGNES (ward) 轮廓={a_s:.3f}')
plt.xlabel('PC1'); plt.ylabel('PC2')
plt.subplot(1,2,2)
plt.scatter(Xr[:,0], Xr[:,1], c=diana, cmap='Set1', s=16, alpha=.55)
plt.title(f'教材复现：DIANA (complete) 轮廓={d_s:.3f}')
plt.xlabel('PC1'); plt.ylabel('PC2')
savefig('hier_original')

# 改进1：四种 linkage 对比
P("\n--- 改进1：四种 linkage 的轮廓系数对比 (k=3) ---")
linkages = ['ward','complete','average','single']
res={}
for lk in linkages:
    lab = AgglomerativeClustering(n_clusters=3, linkage=lk).fit_predict(Xd)
    res[lk] = metrics.silhouette_score(Xd, lab, metric='euclidean')
    P(f"  linkage={lk:9s} silhouette={res[lk]:.4f}")
P(f"  最优 linkage = {max(res,key=res.get)}")

plt.figure(figsize=(8,4.8))
plt.bar(list(res.keys()), list(res.values()), color=['#2f7dfc','#3ddc97','#ffd166','#ff5d6c'])
for i,(k,v) in enumerate(res.items()): plt.text(i, v+.005, f'{v:.3f}', ha='center')
plt.ylabel('Silhouette'); plt.title('改进：不同 linkage 的聚类效果对比 (k=3)')
plt.ylim(0, max(res.values())*1.2)
savefig('hier_linkage_compare')

# 改进2：谱系图 dendrogram（ ward，抽样展示）
P("\n--- 改进2：Ward 谱系图（dendrogram，抽样 60 条）---")
sample_idx = np.linspace(0, Xd.shape[0]-1, 60).astype(int)
Z = linkage(Xd[sample_idx], method='ward')
plt.figure(figsize=(14,5))
dendrogram(Z, no_labels=True, color_threshold=Z[-3,2])
plt.axhline(Z[-3,2], c='red', ls='--', lw=1.2)
plt.title('改进：Ward 层次聚类谱系图（红线为 3 簇切分位置，抽样 60 条文本）')
plt.xlabel('样本'); plt.ylabel('合并距离')
savefig('hier_dendrogram')

# 改进3：稳定性检验——不同随机抽样下轮廓系数的波动（无监督数据无可比真值）
P("\n--- 改进3：聚类稳定性检验（5 次 80% 抽样，k=3）---")
rng = np.random.default_rng(42)
for lk in ['ward','complete']:
    scores=[]
    for t in range(5):
        idx = rng.choice(Xd.shape[0], int(Xd.shape[0]*0.8), replace=False)
        lab = AgglomerativeClustering(n_clusters=3, linkage=lk).fit_predict(Xd[idx])
        scores.append(metrics.silhouette_score(Xd[idx], lab))
    P(f"  linkage={lk:9s} 5次轮廓系数={[round(s,4) for s in scores]} "
      f"均值={np.mean(scores):.4f} 标准差={np.std(scores):.4f}")
P("  说明：本数据集 qid 是文档编号而非类别标签，无外部真值可比对，故采用抽样稳定性评估聚类可靠性。")

# 改进4：各簇高频主题词
P("\n--- 改进4：AGNES 各簇 TF-IDF 高频主题词（TOP8）---")
terms = np.array(vec.get_feature_names_out())
for c in sorted(set(agnes)):
    idx = np.where(agnes==c)[0]
    mean_tf = Xd[idx].mean(axis=0)
    top = terms[np.argsort(mean_tf)[-8:]][::-1]
    P(f"  簇{c} ({len(idx)}条): {' / '.join(top)}")

P("\n" + "="*70)
P("实验运行完成。所有截图保存至:", SHOT)
P("="*70)

with open(os.path.join(OUT, 'experiment_log.txt'), 'w', encoding='utf-8') as f:
    f.write('\n'.join(log))

meta = {
    'figs': sorted(os.listdir(SHOT)),
    'kmeans_sil_best_k': best_k,
    'sil_best': float(max(sil)),
    'agnes_sil': float(a_s), 'diana_sil': float(d_s),
    'linkage_scores': {k:float(v) for k,v in res.items()},
    'best_linkage': max(res, key=res.get),
}
with open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print('\nMETA:', json.dumps(meta, ensure_ascii=False))
