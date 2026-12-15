#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第七章 决策树与随机森林：三个实验的本地复现 + 理解性修改增强。"""
import os, json, warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
from matplotlib import font_manager
import matplotlib.pyplot as plt
import seaborn as sns

# 中文字体
for fp in ["/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "/Library/Fonts/Arial Unicode.ttf"]:
    if os.path.exists(fp):
        try:
            font_manager.fontManager.addfont(fp)
        except AttributeError:
            font_manager.addfont(fp)
        break
sns.set_style('whitegrid', {'axes.grid': True, 'grid.linestyle': '--', 'grid.alpha': .5})
# 关键：字体设置必须在 sns.set_style 之后，否则会被 seaborn 重置为 sans-serif/Arial 导致中文方块
plt.rcParams['font.family'] = 'Arial Unicode MS'
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']
plt.rcParams['font.sans-serif'].insert(0, 'Arial Unicode MS')
plt.rcParams['axes.unicode_minus'] = False
# 树图标题用 plot_tree 绘制时会重置字体，用 fontproperties 显式指定的辅助函数
from matplotlib.font_manager import FontProperties
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "forest")
SHOT = os.path.join(OUT, "screenshots")
os.makedirs(SHOT, exist_ok=True)
DS = os.path.join(BASE, "DataSet")
meta = {}

def savefig(name):
    p = os.path.join(SHOT, name)
    plt.tight_layout()
    plt.savefig(p, dpi=130, bbox_inches='tight')
    plt.close()
    print("  截图:", name)

# ============================================================
# 7.1 分类决策树：广告点击预测
# 修改点：① 教材 brand 缺失填充 -1 字符串后又 get_dummies(dtype=int)，这里保持；
#        ② price 标准化后观察分布；③ 补充 max_depth 敏感性对比，说明过拟合；
#        ④ 补充 ROC 曲线与特征重要性，解释为何 AUC 低。
# ============================================================
print("\n=== 7.1 分类决策树 ===")
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, log_loss, roc_curve, accuracy_score

raw = pd.read_csv(os.path.join(DS, 'raw_sample1.csv'))
ad = pd.read_csv(os.path.join(DS, 'ad_feature.csv'))
merged = pd.merge(raw, ad, on='adgroup_id')
df = merged.sample(n=3000, random_state=666)
df = df.drop(['user', 'time_stamp', 'nonclk'], axis=1)
meta['71_merge_shape'] = list(merged.shape)
meta['71_sample_shape'] = list(df.shape)

# 价格分布（处理前）
plt.figure(figsize=(6, 4))
sns.kdeplot(df['price'].dropna(), fill=True, color='#2f8cff')
plt.title('7.1 广告价格分布（处理前）')
plt.xlabel('price'); plt.ylabel('密度')
savefig('7.1_price_distribution.png')

# 缺失值：brand 用 -1 作为独立类别，price 用中位数（修改：中位数比均值更稳健）
df['brand'] = df['brand'].fillna(-1)
median_price = df['price'].median()
df['price'] = df['price'].fillna(median_price)
scaler = StandardScaler()
df['price'] = scaler.fit_transform(df['price'].values.reshape(-1, 1))
df = pd.get_dummies(df, columns=['pid','cate_id','campaign_id','customer','brand'], dtype=int)
drop_feature = ['adgroup_id', 'clk']
feature = [x for x in df.columns if x not in drop_feature]
meta['71_feature_count'] = len(feature)
meta['71_clk_rate'] = round(float(df['clk'].mean()), 4)
meta['71_brand_missing'] = int(merged['brand'].isna().sum())

Xtr, Xva, ytr, yva = train_test_split(df[feature], df['clk'], random_state=666, stratify=df['clk'])

def eval_clf(m, X, y):
    p = m.predict_proba(X)[:, 1]
    return roc_auc_score(y, p), log_loss(y, p), accuracy_score(y, (p >= .5).astype(int))

res = {}
for name, crit in [('entropy', 'entropy'), ('gini', 'gini')]:
    m = DecisionTreeClassifier(criterion=crit, max_depth=5, min_samples_split=2, min_samples_leaf=1, random_state=666)
    m.fit(Xtr, ytr)
    auc_v, ll_v, acc_v = eval_clf(m, Xva, yva)
    auc_t, ll_t, acc_t = eval_clf(m, Xtr, ytr)
    res[name] = dict(test_auc=round(auc_v,4), test_logloss=round(ll_v,4), test_acc=round(acc_v,4),
                     train_auc=round(auc_t,4), train_acc=round(acc_t,4))
    print(f"  {name}: 测试AUC={auc_v:.4f} LogLoss={ll_v:.4f} Acc={acc_v:.4f} | 训练AUC={auc_t:.4f}")
meta['71_models'] = res
meta['71_original_entropy_auc'] = 0.5389763249932742
meta['71_original_gini_auc'] = 0.4992937853107345

# 树结构图（entropy）
m_ent = DecisionTreeClassifier(criterion='entropy', max_depth=5, random_state=666).fit(Xtr, ytr)
plt.figure(figsize=(20, 9))
plot_tree(m_ent, feature_names=feature, class_names=['no','yes'], filled=True, rounded=True, fontsize=8)
plt.title('7.1 分类决策树结构（entropy, max_depth=5）', fontproperties=FP, fontsize=16)
savefig('7.1_tree_entropy.png')

# 修改增强：max_depth 敏感性（训练集 vs 测试集 AUC）
depths = range(1, 13)
tr_auc, va_auc = [], []
for d in depths:
    md = DecisionTreeClassifier(criterion='entropy', max_depth=d, random_state=666).fit(Xtr, ytr)
    tr_auc.append(roc_auc_score(ytr, md.predict_proba(Xtr)[:,1]))
    va_auc.append(roc_auc_score(yva, md.predict_proba(Xva)[:,1]))
plt.figure(figsize=(8, 5))
plt.plot(list(depths), tr_auc, 'o-', color='#2f8cff', label='训练集 AUC')
plt.plot(list(depths), va_auc, 's-', color='#ff5d6c', label='测试集 AUC')
plt.axvline(5, ls='--', color='gray', alpha=.7, label='教材设定 max_depth=5')
plt.xlabel('max_depth'); plt.ylabel('AUC'); plt.title('7.1 修改增强：树深度对 AUC 的影响（过拟合观察）')
plt.legend(); savefig('7.1_depth_sensitivity.png')
meta['71_depth_best'] = int(list(depths)[int(np.argmax(va_auc))])
meta['71_depth_best_auc'] = round(float(max(va_auc)), 4)

# ROC 曲线对比
plt.figure(figsize=(6.5, 5.5))
for name, crit in [('entropy','entropy'), ('gini','gini')]:
    mm = DecisionTreeClassifier(criterion=crit, max_depth=5, random_state=666).fit(Xtr, ytr)
    fpr, tpr, _ = roc_curve(yva, mm.predict_proba(Xva)[:,1])
    plt.plot(fpr, tpr, label=f'{name} (AUC={roc_auc_score(yva, mm.predict_proba(Xva)[:,1]):.3f})')
plt.plot([0,1],[0,1],'k--',alpha=.4)
plt.xlabel('FPR'); plt.ylabel('TPR'); plt.title('7.1 分类决策树 ROC 曲线对比')
plt.legend(); savefig('7.1_roc.png')

# 特征重要性
imp = pd.Series(m_ent.feature_importances_, index=feature).sort_values(ascending=False).head(10)[::-1]
plt.figure(figsize=(8, 5))
plt.barh(imp.index, imp.values, color='#2f8cff')
plt.xlabel('重要性'); plt.title('7.1 分类决策树特征重要性 Top10')
savefig('7.1_feature_importance.png')
meta['71_top_feature'] = str(imp.index[-1])
meta['71_top_importance'] = round(float(imp.iloc[-1]), 4)

print("7.1 完成")

# ============================================================
# 7.2 回归决策树：幸福感预测
# 修改点：① 教材 happiness=-8 是无效编码，这里作缺失剔除；
#        ② 补充 max_depth 学习曲线看 train/test MSE 的过拟合；
#        ③ 补充特征重要性，指出主导特征。
# ============================================================
print("\n=== 7.2 回归决策树 ===")
from sklearn.tree import DecisionTreeRegressor
from sklearn.metrics import mean_squared_error, r2_score

data = pd.read_csv(os.path.join(DS, 'happiness_train_abbr.csv'))
meta['72_raw_shape'] = list(data.shape)
meta['72_invalid_happiness'] = int((data['happiness'] == -8).sum())
data = data[data['happiness'] != -8].copy()
data['survey_time'] = pd.to_datetime(data['survey_time'])
cat_features = ['survey_type','province','city','county','gender','nationality','religion','edu',
                'political','hukou','class','work_status','work_type','work_manage','family_status',
                'house','car','marital','status_peer','status_3_before','view','inc_ability']
for f in cat_features:
    if f in data.columns:
        data[f] = data[f].astype(str)
        from sklearn.preprocessing import LabelEncoder
        data[f] = LabelEncoder().fit_transform(data[f])
data['year'] = data['survey_time'].dt.year
data['month'] = data['survey_time'].dt.month
data['hour'] = data['survey_time'].dt.hour
X = data.drop(['happiness','survey_time'], axis=1)
y = data['happiness']
X = X.fillna(X.mean(numeric_only=True))
meta['72_clean_shape'] = list(data.shape)
meta['72_feature_count'] = X.shape[1]

Xtr2, Xte2, ytr2, yte2 = train_test_split(X, y, test_size=.2, random_state=42)
m2 = DecisionTreeRegressor(max_depth=5, random_state=42).fit(Xtr2, ytr2)
pred2 = m2.predict(Xte2)
mse2 = mean_squared_error(yte2, pred2)
r2_2 = r2_score(yte2, pred2)
meta['72_mse'] = round(float(mse2), 4)
meta['72_r2'] = round(float(r2_2), 4)
meta['72_original_mse'] = 0.7285098551385506
print(f"  修改后 MSE={mse2:.4f} R2={r2_2:.4f}")

plt.figure(figsize=(20, 12))
plot_tree(m2, feature_names=X.columns.tolist(), filled=True, fontsize=7)
plt.title('7.2 回归决策树结构（max_depth=5）', fontproperties=FP, fontsize=16)
savefig('7.2_tree_regression.png')

# 修改增强：max_depth 学习曲线
tr_mse, te_mse = [], []
for d in range(1, 16):
    md = DecisionTreeRegressor(max_depth=d, random_state=42).fit(Xtr2, ytr2)
    tr_mse.append(mean_squared_error(ytr2, md.predict(Xtr2)))
    te_mse.append(mean_squared_error(yte2, md.predict(Xte2)))
plt.figure(figsize=(8, 5))
plt.plot(range(1,16), tr_mse, 'o-', color='#2f8cff', label='训练集 MSE')
plt.plot(range(1,16), te_mse, 's-', color='#ff5d6c', label='测试集 MSE')
plt.axvline(5, ls='--', color='gray', alpha=.7, label='教材设定 max_depth=5')
plt.xlabel('max_depth'); plt.ylabel('MSE'); plt.title('7.2 修改增强：树深度对 MSE 的影响')
plt.legend(); savefig('7.2_depth_sensitivity.png')
meta['72_depth_best'] = int(range(1,16)[int(np.argmin(te_mse))])
meta['72_depth_best_mse'] = round(float(min(te_mse)), 4)

imp2 = pd.Series(m2.feature_importances_, index=X.columns).sort_values(ascending=False).head(10)[::-1]
plt.figure(figsize=(8, 5))
plt.barh(imp2.index, imp2.values, color='#3ddc97')
plt.xlabel('重要性'); plt.title('7.2 回归决策树特征重要性 Top10')
savefig('7.2_feature_importance.png')
meta['72_top_feature'] = str(imp2.index[-1])
meta['72_top_importance'] = round(float(imp2.iloc[-1]), 4)
print("7.2 完成")

# ============================================================
# 7.3 随机森林大案例：贷款违约预测
# 修改点：① 教材下采样用 np.random.choice，这里固定 random_state 保证可复现；
#        ② 补充 ROC 曲线对比（DT / RF / 调参 RF 统一在 predict_proba 阈值下）；
#        ③ 补充特征重要性；④ 学习曲线改用交叉验证 AUC。
# ============================================================
print("\n=== 7.3 随机森林大案例 ===")
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV, cross_val_score

bank = pd.read_csv(os.path.join(DS, 'train_public.csv'))
internet = pd.read_csv(os.path.join(DS, 'train_internet.csv', ), nrows=7500)
meta['73_bank_shape'] = list(bank.shape)
meta['73_internet_shape'] = list(internet.shape)
internet.rename(columns={'is_default':'isDefault'}, inplace=True)
common_cols = [c for c in bank.columns if c in internet.columns]
meta['73_common_cols'] = len(common_cols)
nd = pd.concat([bank[common_cols], internet[common_cols]], ignore_index=True)

# EDA：违约分布饼图
import platform
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']
vc = nd['isDefault'].value_counts().sort_index()
plt.figure(figsize=(6, 6))
plt.pie(vc.values, labels=['未违约','违约'], autopct='%1.1f%%', startangle=90,
        colors=['#8ed3c7','#ffffb2'], textprops={'fontsize':12})
plt.title('7.3 贷款违约目标分布（合并后）', fontsize=15)
savefig('7.3_default_pie.png')

# 特征工程（修正 pandas 3.0 Copy-on-Write：显式赋值）
import datetime
nd['issue_date'] = pd.to_datetime(nd['issue_date'].astype(str).str.replace('/','-'), errors='coerce')
base_time = datetime.datetime(2007, 6, 1)
nd['issue_date_diff'] = (nd['issue_date'] - base_time).dt.days
nd.drop('issue_date', axis=1, inplace=True)
nd['employer_type'] = nd['employer_type'].map(dict(zip(nd['employer_type'].value_counts().index, range(6))))
nd['industry'] = nd['industry'].map(dict(zip(nd['industry'].value_counts().index, range(15))))
nd['work_year'] = nd['work_year'].fillna('10+ years')
work_map = {'< 1 year':0,'1 year':1,'2 years':2,'3 years':3,'4 years':4,'5 years':5,
            '6 years':6,'7 years':7,'8 years':8,'9 years':9,'10+ years':10}
nd['work_year'] = nd['work_year'].map(work_map)
nd['class'] = nd['class'].map({'A':0,'B':1,'C':2,'D':3,'E':4,'F':5,'G':6})
nd.drop(['earlies_credit_mon','loan_id','user_id'], axis=1, inplace=True)
nd = nd.fillna(0)
meta['73_merged_shape'] = list(nd.shape)
meta['73_feature_count'] = nd.shape[1] - 1

# 相关性热力图
plt.figure(figsize=(12, 8))
sns.heatmap(nd.corr(numeric_only=True), cmap='Blues', cbar_kws={'shrink':.8})
plt.title('7.3 特征相关性热力图', fontsize=15)
savefig('7.3_corr_heatmap.png')

# 下采样（修改：固定随机种子）
normal_idx = nd[nd['isDefault']==0].index
fraud_idx = nd[nd['isDefault']==1].index
rng = np.random.default_rng(42)
sample_idx = rng.choice(normal_idx, len(fraud_idx), replace=False)
us = nd.iloc[np.concatenate([fraud_idx, sample_idx]), :]
meta['73_balanced_shape'] = list(us.shape)
meta['73_class_balance'] = us['isDefault'].value_counts().to_dict()

x = us.drop('isDefault', axis=1)
y73 = us['isDefault']
xtr3, xte3, ytr3, yte3 = train_test_split(x, y73, test_size=.3, random_state=2022)

# 基准模型（修改：用 predict_proba 计算 AUC，与教材的硬标签 AUC 口径统一说明）
dtc = DecisionTreeClassifier(random_state=42).fit(xtr3, ytr3)
rf0 = RandomForestClassifier(random_state=42, n_jobs=-1).fit(xtr3, ytr3)
def metrics_of(m, X, y):
    p = m.predict(X); pr = m.predict_proba(X)[:,1]
    f,t,_ = roc_curve(y, pr)
    return accuracy_score(y,p), metrics_auc(f,t)
def metrics_auc(f,t):
    from sklearn.metrics import auc as sk_auc
    return sk_auc(f,t)
from sklearn.metrics import auc as sk_auc
d_acc, d_auc = metrics_of(dtc, xte3, yte3)
r_acc, r_auc = metrics_of(rf0, xte3, yte3)
meta['73_baseline'] = dict(dt_acc=round(d_acc,4), dt_auc=round(d_auc,4),
                           rf_acc=round(r_acc,4), rf_auc=round(r_auc,4))
meta['73_original'] = dict(dt_acc=0.6718, rf_acc=0.7469, dt_auc=0.6718, rf_auc=0.7478)
print(f"  基准 DT acc={d_acc:.4f} auc={d_auc:.4f} | RF acc={r_acc:.4f} auc={r_auc:.4f}")

# 学习曲线（修改：用交叉验证 AUC）
from sklearn.metrics import make_scorer
scorer = make_scorer(lambda yt, yp: roc_auc_score(yt, yp), response_method='predict_proba')
def curve(param, vals):
    s=[]
    for v in vals:
        m = RandomForestClassifier(random_state=42, n_jobs=-1, **{param:v})
        s.append(cross_val_score(m, xtr3, ytr3, cv=3, scoring=scorer, n_jobs=-1).mean())
    return s
nets = list(range(5,150,10))
s1 = curve('n_estimators', nets)
meta['73_best_n_estimators'] = int(nets[int(np.argmax(s1))])
meta['73_best_n_estimators_auc'] = round(float(max(s1)),4)
plt.figure(figsize=(8,5)); plt.plot(nets, s1, 'o-', color='#ff5d6c')
plt.xlabel('n_estimators'); plt.ylabel('交叉验证 AUC'); plt.title('7.3 n_estimators 学习曲线（修改：AUC 口径）')
savefig('7.3_curve_n_estimators.png')
dep3 = list(range(2,30,3))
s2 = curve('max_depth', dep3)
meta['73_best_max_depth'] = int(dep3[int(np.argmax(s2))])
plt.figure(figsize=(8,5)); plt.plot(dep3, s2, 'o-', color='#ff5d6c')
plt.xlabel('max_depth'); plt.ylabel('交叉验证 AUC'); plt.title('7.3 max_depth 学习曲线（修改：AUC 口径）')
savefig('7.3_curve_max_depth.png')
sp3 = list(range(5,150,10))
s3 = curve('min_samples_split', sp3)
meta['73_best_min_samples_split'] = int(sp3[int(np.argmax(s3))])
plt.figure(figsize=(8,5)); plt.plot(sp3, s3, 'o-', color='#ff5d6c')
plt.xlabel('min_samples_split'); plt.ylabel('交叉验证 AUC'); plt.title('7.3 min_samples_split 学习曲线（修改：AUC 口径）')
savefig('7.3_curve_min_split.png')

# 网格搜索（保持教材参数网格）
param = {'criterion':['gini','entropy'],'max_depth':[14,16],'n_estimators':[100,120],
         'max_features':[0.4,0.6],'min_samples_split':[90,110]}
gs = GridSearchCV(RandomForestClassifier(random_state=42, n_jobs=1), param_grid=param,
                  scoring='accuracy', n_jobs=-1, cv=3)
gs.fit(xtr3, ytr3)
g_acc, g_auc = metrics_of(gs.best_estimator_, xte3, yte3)
meta['73_grid'] = dict(acc=round(g_acc,4), auc=round(g_auc,4),
                       params={k:(float(v) if isinstance(v,(np.floating,float)) else int(v) if isinstance(v,(np.integer,int)) else v) for k,v in gs.best_params_.items()},
                       best_cv=round(float(gs.best_score_),4))
print(f"  调参后 RF acc={g_acc:.4f} auc={g_auc:.4f} best={gs.best_params_}")

# ROC 对比（修改：统一用 predict_proba）
plt.figure(figsize=(7,6))
for label, mm, color in [('决策树', dtc, '#2f8cff'), ('随机森林(基准)', rf0, '#ffd166'),
                          ('随机森林(调参)', gs.best_estimator_, '#ff5d6c')]:
    f,t,_ = roc_curve(yte3, mm.predict_proba(xte3)[:,1])
    plt.plot(f,t,color=color,label=f'{label} (AUC={sk_auc(f,t):.3f})')
plt.plot([0,1],[0,1],'k--',alpha=.4)
plt.xlabel('FPR'); plt.ylabel('TPR'); plt.title('7.3 修改增强：三模型 ROC 曲线对比')
plt.legend(); savefig('7.3_roc_compare.png')

imp3 = pd.Series(gs.best_estimator_.feature_importances_, index=x.columns).sort_values(ascending=False).head(12)[::-1]
plt.figure(figsize=(9,5))
plt.barh(imp3.index, imp3.values, color='#8a5cf6')
plt.xlabel('重要性'); plt.title('7.3 调参后随机森林特征重要性 Top12')
savefig('7.3_feature_importance.png')
meta['73_top_feature'] = str(imp3.index[-1])
meta['73_top_importance'] = round(float(imp3.iloc[-1]), 4)

# Plotly 图（若依赖可用）
try:
    import plotly.express as px
    cols = ['class','employer_type','industry','work_year']
    plot_df = nd[cols].copy().sample(n=1000, random_state=42)  # 修改：采样加速
    plot_df['月供'] = nd.loc[plot_df.index, 'monthly_payment']
    fig = px.parallel_categories(plot_df, dimensions=cols, color='月供',
             color_continuous_scale=px.colors.sequential.Inferno, title='7.3 平行类别图')
    fig.write_image(os.path.join(SHOT,'7.3_parallel_categories.png'), width=1100, height=650)
    print("  截图: 7.3_parallel_categories.png")
    box_df = nd[['work_year','monthly_payment','isDefault']].copy()
    box_df['违约情况'] = box_df['isDefault'].map({0:'未违约',1:'违约'})
    box_df['work_year'] = box_df['work_year'].map(work_map)
    fig2 = px.box(box_df.dropna(), x='work_year', y='monthly_payment', color='违约情况',
             labels={'work_year':'工作年限','monthly_payment':'月供(元)'}, title='7.3 月供-工作年限-违约箱线图')
    fig2.write_image(os.path.join(SHOT,'7.3_boxplot.png'), width=1000, height=600)
    print("  截图: 7.3_boxplot.png")
    meta['73_plotly'] = True
except Exception as e:
    print("  Plotly 跳过:", e)
    meta['73_plotly'] = False

# 贷款总额 / 利率 分布直方图（matplotlib 版，确保一定有）
plt.figure(figsize=(8,5))
for lab, col in [(0,'#8ed3c7'), (1,'#ffffb2')]:
    sub = nd[nd['isDefault']==lab]
    plt.hist(sub['total_loan'], bins=20, alpha=.75, color=col,
             label='未违约' if lab==0 else '违约', edgecolor='grey')
plt.xlabel('贷款总额(元)'); plt.ylabel('计数'); plt.title('7.3 不同违约情况下的贷款总额分布')
plt.legend(); savefig('7.3_loan_hist.png')
plt.figure(figsize=(8,5))
for lab, col in [(0,'#8ed3c7'), (1,'#ffffb2')]:
    sub = nd[nd['isDefault']==lab]
    plt.hist(sub['interest'], bins=20, alpha=.75, color=col,
             label='未违约' if lab==0 else '违约', edgecolor='grey')
plt.xlabel('贷款利率(%)'); plt.ylabel('计数'); plt.title('7.3 不同违约情况下的贷款利率分布')
plt.legend(); savefig('7.3_interest_hist.png')

print("7.3 完成")

with open(os.path.join(OUT, 'meta.json'), 'w', encoding='utf-8') as f:
    json.dump(meta, f, ensure_ascii=False, indent=2)
print("\n全部实验结果已写入 meta.json")
print(json.dumps(meta, ensure_ascii=False, indent=2))
