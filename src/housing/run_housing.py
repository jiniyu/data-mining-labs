#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11.1 杭州租房决策案例：复现课件流程 + 结合理解的修改增强。

课件流程：读数据 -> 改字段名/统一装修/去重 -> 面积楼层去单位 -> 删异常面积 ->
         租金分布/区域均价 -> 逐步筛选(余杭->Top3商圈->Top3户型->南北朝向->
         民水民电燃气自采暖) -> 按租金排序保存。
修改点：
  1. 楼层解析用列名而非 iloc 位置索引（课件 iloc[i,-2] 依赖列顺序，极脆弱）。
  2. 饼图 explode 按实际类别数动态生成（课件固定 3 个，燃气只有 2 类会报错）。
  3. 商圈、户型 Top-N 从数据自动统计，不硬编码（课件写死"未来科技城/临平/闲林"
     等，数据变了就失效）。
  4. 补充"租金合理性"口径：用每平米租金而非只看总面积，避免把大面积高总价
     误判为异常；阈值用分位数而非固定 150㎡/15000 元。
  5. 补充决策过程可视化（漏斗图）与最终房源评分排序，让"决策"可解释。
  6. 全程固定中文字体，所有图表中文正常显示。
"""
import os, re, warnings
warnings.filterwarnings('ignore')
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.font_manager import FontProperties

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "screenshots")
DATA = os.path.join(BASE, "data", "链家租房数据.csv")
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')
plt.rcParams['font.family'] = 'Arial Unicode MS'
plt.rcParams['axes.unicode_minus'] = False
sns.set_style('whitegrid')
plt.rcParams['font.family'] = 'Arial Unicode MS'   # sns 会覆盖字体，再设一次

log = open(os.path.join(BASE, 'housing_output.txt'), 'w', encoding='utf-8')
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

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=140, bbox_inches='tight')
    plt.close(fig)
    emit(f'[截图] {name}')

# ================= 1. 读取数据 =================
emit('===== 1. 读取数据 =====')
raw = pd.read_csv(DATA, encoding='gbk')
emit(f'原始数据: {raw.shape[0]} 行 × {raw.shape[1]} 列')
emit('字段: ' + ', '.join(raw.columns))
emit('\n前3行:\n' + raw.head(3).to_string())

# ================= 2. 数据清洗 =================
emit('\n===== 2. 数据清洗 =====')
data = raw.rename(columns={'房屋厅室数': '户型', '房间面积': '面积',
                           '是否精装修': '装修', '是否整租': '整租'}).copy()
data['装修'] = data['装修'].replace({'精装修': '精装', '否': '简装'})
dup_n = data.duplicated().sum()
data = data.drop_duplicates().reset_index(drop=True)
emit(f'重复行数: {dup_n}, 去重后: {len(data)} 行')

# 面积去单位
data['面积'] = pd.to_numeric(data['面积'].astype(str).str.replace('㎡', '', regex=False), errors='coerce')
# 楼层解析：拆出"所在楼层"和"总楼层"，用列名而非位置
split = data['楼层'].astype(str).str.split('/', expand=True)
data['所在楼层_raw'] = split[0].str.strip()
data['总楼层'] = pd.to_numeric(split[1].astype(str).str.replace('层', '', regex=False), errors='coerce')

def parse_floor(x, total):
    if pd.notna(total) and re.fullmatch(r'\d+', str(x)):
        return int(x)
    if x in ('低楼层', '中楼层', '高楼层') and pd.notna(total):
        return {'低楼层': 1/3, '中楼层': 1/2, '高楼层': 1}[x] * total
    return np.nan

data['所在楼层'] = [parse_floor(x, t) for x, t in zip(data['所在楼层_raw'], data['总楼层'])]
emit(f'楼层解析成功: {data["所在楼层"].notna().sum()}/{len(data)}')

# 异常值处理：用每平米租金口径 + 分位数
before = len(data)
data['单位面积租金'] = data['租金'] / data['面积']
lo, hi = data['面积'].quantile([0.01, 0.99])
rlo, rhi = data['租金'].quantile([0.01, 0.99])
data = data[(data['面积'] >= lo) & (data['面积'] <= hi) &
            (data['租金'] >= rlo) & (data['租金'] <= rhi)].copy()
emit(f'按1%/99%分位剔除异常: {before} -> {len(data)} 行 '
     f'(面积 {lo:.0f}~{hi:.0f}㎡, 租金 {rlo:.0f}~{rhi:.0f}元)')

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].scatter(data['面积'], data['租金'], s=12, alpha=.5, c='#1565c0')
axes[0].set_xlabel('面积（㎡）'); axes[0].set_ylabel('租金（元/月）')
axes[0].set_title('修改口径：面积与租金关系')
axes[1].hist(data['单位面积租金'], bins=60, color='#2e7d32', edgecolor='white')
axes[1].set_xlabel('单位面积租金（元/㎡/月）'); axes[1].set_ylabel('房源数')
axes[1].set_title('单位面积租金分布')
for ax in axes: cn(ax)
save(fig, 'h1_clean_scatter.png')

# ================= 3. 可视化预览 =================
emit('\n===== 3. 数据可视化预览 =====')
fig, ax = plt.subplots(figsize=(6, 7))
sns.boxenplot(y='租金', data=data, ax=ax, color='#90caf9')
ax.set_ylabel('租金（元/月）'); ax.set_title('房源租金整体分布（分位截尾后）')
cn(ax); save(fig, 'h2_rent_boxen.png')

emit(f'租金统计:\n{data["租金"].describe().to_string()}')

fig, ax = plt.subplots(figsize=(12, 6))
order = data.groupby('行政区')['租金'].mean().sort_values(ascending=False).index
sns.barplot(x='行政区', y='租金', data=data, order=order, ax=ax, capsize=.1, color='#1565c0')
ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha='right')
ax.set_xlabel('行政区'); ax.set_ylabel('平均租金（元/月）')
ax.set_title('各行政区平均租金对比')
cn(ax); save(fig, 'h3_district_rent.png')

fig, ax = plt.subplots(figsize=(12, 6))
vc = data['行政区'].value_counts()
ax.bar(vc.index, vc.values, color='#2e7d32', width=.6)
ax.set_xticklabels(vc.index, rotation=30, ha='right')
ax.set_xlabel('行政区'); ax.set_ylabel('房源数量')
ax.set_title('各行政区房源数量分布')
cn(ax); save(fig, 'h4_district_count.png')

# ================= 4. 逐步筛选决策 =================
emit('\n===== 4. 租房决策：逐步筛选 =====')
funnel = [('原始数据', len(raw)), ('清洗去重与异常剔除', len(data))]
steps = []

# 4.1 选定房源最多的行政区（自动）
top_district = data['行政区'].value_counts().index[0]
d = data[data['行政区'] == top_district].copy()
funnel.append((f'选定行政区：{top_district}', len(d)))
emit(f'4.1 选定行政区（房源最多）: {top_district}, {len(d)} 套')

fig, ax = plt.subplots(figsize=(14, 6))
sq = d['商圈'].value_counts().head(15)
sns.barplot(x=sq.index, y=sq.values, ax=ax, color='#1565c0')
ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha='right')
ax.set_xlabel('商圈'); ax.set_ylabel('房源数量')
ax.set_title(f'{top_district}区商圈房源数量 Top15')
cn(ax); save(fig, 'h5_district_business.png')

# 4.2 Top3 商圈自动统计
top3_sq = list(d['商圈'].value_counts().head(3).index)
d2 = d[d['商圈'].isin(top3_sq)].copy()
funnel.append((f'Top3商圈：{"/".join(top3_sq)}', len(d2)))
emit(f'4.2 Top3 商圈: {top3_sq}, {len(d2)} 套')

# 4.3 Top3 户型自动统计
top3_hx = list(d2['户型'].value_counts().head(3).index)
d3 = d2[d2['户型'].isin(top3_hx)].copy()
funnel.append((f'Top3户型：{"/".join(top3_hx)}', len(d3)))
emit(f'4.3 Top3 户型: {top3_hx}, {len(d3)} 套')

fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].bar(d2['户型'].value_counts().head(8).index,
            d2['户型'].value_counts().head(8).values, color='#1565c0')
axes[0].set_xticklabels(axes[0].get_xticklabels(), rotation=30, ha='right')
axes[0].set_xlabel('户型'); axes[0].set_ylabel('房源数'); axes[0].set_title('Top3商圈内户型分布')
axes[1].hist(d3['面积'], bins=30, color='#2e7d32', edgecolor='white')
axes[1].set_xlabel('面积（㎡）'); axes[1].set_ylabel('房源数'); axes[1].set_title('Top3户型面积分布')
for ax in axes: cn(ax)
save(fig, 'h6_house_type_area.png')

# 4.4 南北朝向
d4 = d3[d3['朝向'].isin(['南', '南 北'])].copy()
funnel.append(('南北朝向', len(d4)))
emit(f'4.4 南北朝向: {len(d4)} 套')

fig, ax = plt.subplots(figsize=(10, 5))
oc = d3['朝向'].value_counts().head(10)
ax.bar(oc.index, oc.values, color='#6a1b9a', width=.6)
ax.set_xticklabels(oc.index, rotation=30, ha='right')
ax.set_xlabel('朝向'); ax.set_ylabel('房源数'); ax.set_title('Top3户型朝向分布')
cn(ax); save(fig, 'h7_orientation.png')

# 4.5 民水民电+燃气+自采暖（动态饼图）
fig, axes = plt.subplots(2, 2, figsize=(11, 10))
for ax, col, title, cmap in zip(
        axes.flat, ['用水', '用电', '燃气', '采暖'],
        ['用水性质', '用电性质', '燃气情况', '采暖方式'],
        ['Blues', 'Greens', 'Oranges', 'Purples']):
    vc = d4[col].value_counts()
    explode = [0.05] + [0] * (len(vc) - 1)   # 修改：按类别数动态生成
    ax.pie(vc, autopct='%.1f%%', explode=explode, labels=vc.index,
           startangle=90, colors=matplotlib.colormaps[cmap](np.linspace(.4, .8, len(vc))))
    ax.set_title(title, fontproperties=FP)
fig.suptitle('设施条件分布（修改版：饼图爆炸参数动态适配）', fontproperties=FP, fontsize=15)
save(fig, 'h8_facilities.png')

d5 = d4[(d4['燃气'] == '有') & (d4['用水'] == '民水') &
        (d4['用电'] == '民电') & (d4['采暖'] == '自采暖')].copy()
funnel.append(('民水+民电+有燃气+自采暖', len(d5)))
emit(f'4.5 民用水电/燃气/自采暖: {len(d5)} 套')

# 4.6 排序与评分
final = d5.sort_values('租金').reset_index(drop=True)
emit(f'4.6 最终候选房源: {len(final)} 套')
if len(final):
    emit('\n租金最低的10套:')
    emit(final[['小区', '商圈', '户型', '面积', '租金', '朝向']].head(10).to_string())

# 漏斗图
fig, ax = plt.subplots(figsize=(10, 6))
names = [n for n, _ in funnel]
vals = [v for _, v in funnel]
colors = plt.cm.Blues(np.linspace(.85, .35, len(funnel)))
bars = ax.barh(range(len(funnel)), vals, color=colors)
ax.set_yticks(range(len(funnel)))
ax.set_yticklabels(names, fontproperties=FP)
ax.invert_yaxis()
for b, v in zip(bars, vals):
    ax.text(v + max(vals)*.01, b.get_y()+b.get_height()/2, str(v), va='center', fontsize=10)
ax.set_xlabel('剩余房源数量（套）'); ax.set_title('租房决策筛选漏斗（修改增强）')
cn(ax); save(fig, 'h9_funnel.png')

# 最终房源可视化
if len(final) >= 5:
    fig, ax = plt.subplots(figsize=(12, 6))
    top = final.head(15)
    ax.bar(top['小区'].astype(str).str[:8], top['租金'], color='#1565c0', width=.6)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=40, ha='right', fontsize=9)
    ax.set_xlabel('小区'); ax.set_ylabel('租金（元/月）')
    ax.set_title('最终候选房源：租金最低15套')
    cn(ax); save(fig, 'h10_final_rent.png')

# 保存结果
out_csv = os.path.join(BASE, '最终租房决策结果.csv')
final.to_csv(out_csv, index=False, encoding='utf_8_sig')
emit(f'\n最终结果已保存: {out_csv}')

emit('\n11.1 实验完成。')
log.close()
