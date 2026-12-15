# -*- coding: utf-8 -*-
"""第九章 9.2 贝叶斯网络实验：复现课件 + 结合理解的修改增强
案例1：癌症诊断网络；案例2：推荐信网络
"""
import os, warnings
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.font_manager import FontProperties
from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination

warnings.filterwarnings('ignore')
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOT = os.path.join(BASE, 'screenshots')
os.makedirs(SHOT, exist_ok=True)

sns_font = None
plt.rcParams['font.family'] = 'Arial Unicode MS'
plt.rcParams['axes.unicode_minus'] = False
FP = FontProperties(fname='/System/Library/Fonts/Supplemental/Arial Unicode.ttf')

_log = open(os.path.join(BASE, 'run_bayesian_network.log'), 'w', encoding='utf-8')
def emit(msg=''):
    print(msg); _log.write(str(msg)+'\n'); _log.flush()

def save(fig, name):
    fig.savefig(os.path.join(SHOT, name), dpi=150, bbox_inches='tight', facecolor='white')
    plt.close(fig); emit(f'[截图] {name}')

def draw_bn(edges, name, title, node_colors=None, layout=None):
    """绘制贝叶斯网络结构图"""
    G = nx.DiGraph(); G.add_edges_from(edges)
    pos = layout or nx.spring_layout(G, seed=42, k=1.2)
    fig, ax = plt.subplots(figsize=(8, 5.5))
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=2400,
                           node_color=node_colors or ['#B3D4E6']*len(G.nodes),
                           edgecolors='#2C3E50', linewidths=1.5)
    nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, arrowsize=22,
                           edge_color='#34495E', width=2,
                           connectionstyle='arc3,rad=0.05', node_size=2400)
    labels = {n: ('\n'.join(n.split('_')) if '_' in n else n) for n in G.nodes}
    nx.draw_networkx_labels(G, pos, labels, ax=ax, font_size=11, font_family='Arial Unicode MS')
    ax.set_title(title, fontproperties=FP, fontsize=15)
    ax.axis('off'); fig.tight_layout(); save(fig, name)

def qv(infer, variables, evidence=None):
    """查询并返回概率字典（兼容 pgmpy 1.x 字符串变量名）"""
    res = infer.query(variables=variables, evidence=evidence or {})
    name = variables[0]
    states = res.state_names[name] if hasattr(res, 'state_names') else [0, 1]
    return {int(k): float(v) for k, v in zip(states, res.values)}

# =====================================================================
# 案例 1：癌症诊断贝叶斯网络
# =====================================================================
emit('='*70)
emit('案例1 癌症诊断贝叶斯网络（课件 9.2 第1部分）')
emit('='*70)

edges1 = [('Pollution','Cancer'), ('Smoker','Cancer'),
          ('Cancer','Xray'), ('Cancer','Dyspnoea')]
lay1 = {'Pollution':(0,1), 'Smoker':(2,1), 'Cancer':(1,0),
        'Xray':(0,-1), 'Dyspnoea':(2,-1)}
draw_bn(edges1, 'c1_network_structure.png', '癌症诊断贝叶斯网络结构', layout=lay1)

cancer_model = DiscreteBayesianNetwork(edges1)
cpd_poll = TabularCPD('Pollution', 2, [[0.9],[0.1]])
cpd_smoke = TabularCPD('Smoker', 2, [[0.3],[0.7]])
cpd_cancer = TabularCPD('Cancer', 2,
    [[0.03, 0.05, 0.001, 0.02], [0.97, 0.95, 0.999, 0.98]],
    evidence=['Smoker','Pollution'], evidence_card=[2,2])
cpd_xray = TabularCPD('Xray', 2, [[0.9,0.2],[0.1,0.8]], evidence=['Cancer'], evidence_card=[2])
cpd_dysp = TabularCPD('Dyspnoea', 2, [[0.65,0.3],[0.35,0.7]], evidence=['Cancer'], evidence_card=[2])
cancer_model.add_cpds(cpd_poll, cpd_smoke, cpd_cancer, cpd_xray, cpd_dysp)
emit(f'模型校验 check_model() = {cancer_model.check_model()}')
emit('课件 CPD 参数：\n' + '\n'.join(str(c) for c in cancer_model.get_cpds()))

infer1 = VariableElimination(cancer_model)

# —— 复现课件查询
q0 = qv(infer1, ['Cancer'], {'Smoker':0})
emit(f'课件原查询 P(Cancer|Smoker=0) = {q0}')

# —— 修改1：多角度推理（先验 / 因果 / 诊断 / 联合证据）
queries1 = {
    '先验 P(Cancer)': {},
    'P(Cancer|Smoker=0)': {'Smoker':0},
    'P(Cancer|Smoker=1)': {'Smoker':1},
    'P(Cancer|Pollution=1)': {'Pollution':1},
    'P(Cancer|Smoker=1,Pollution=1)': {'Smoker':1,'Pollution':1},
    'P(Cancer|Xray=1)': {'Xray':1},
    'P(Cancer|Dyspnoea=1)': {'Dyspnoea':1},
    'P(Cancer|Xray=1,Dyspnoea=1)': {'Xray':1,'Dyspnoea':1},
}
res1 = {}
for name, ev in queries1.items():
    r = qv(infer1, ['Cancer'], ev)
    res1[name] = r[1]
    emit(f'{name:<36s} = {r[1]:.4f}')

fig, ax = plt.subplots(figsize=(10, 5.5))
names = list(res1.keys())
vals = list(res1.values())
colors = ['#95A5A6'] + ['#3498DB']*4 + ['#E67E22']*3
bars = ax.barh(range(len(names)), vals, color=colors)
ax.set_yticks(range(len(names)))
ax.set_yticklabels(names, fontproperties=FP, fontsize=10)
ax.set_xlabel('P(Cancer=1)', fontproperties=FP)
ax.set_xlim(0, 1.05)
ax.set_title('癌症诊断网络：多组证据下的后验概率', fontproperties=FP, fontsize=14)
for i, v in enumerate(vals): ax.text(v+0.01, i, f'{v:.3f}', va='center', fontsize=10)
ax.invert_yaxis(); fig.tight_layout(); save(fig, 'c1_posterior_compare.png')

# —— 修改2：风险因素敏感性曲线（污染概率从0到1变化时，先验患癌概率如何变）
poll_prob = np.linspace(0, 1, 11)
smoke_risk = []
for pp in poll_prob:
    cp = TabularCPD('Pollution', 2, [[1-pp],[pp]])
    m_tmp = DiscreteBayesianNetwork(edges1)
    m_tmp.add_cpds(cp, cpd_smoke, cpd_cancer, cpd_xray, cpd_dysp)
    smoke_risk.append(qv(VariableElimination(m_tmp), ['Cancer'])[1])
fig, ax = plt.subplots(figsize=(7, 4.5))
ax.plot(poll_prob, smoke_risk, 'o-', lw=2, color='#C0392B')
ax.set_xlabel('环境污染发生时 P(Pollution=1)', fontproperties=FP)
ax.set_ylabel('患癌先验概率 P(Cancer=1)', fontproperties=FP)
ax.set_title('污染发生率对患癌先验的影响', fontproperties=FP, fontsize=14)
fig.tight_layout(); save(fig, 'c1_sensitivity.png')
emit('污染概率敏感性：' + ', '.join(f'{p:.1f}→{v:.3f}' for p,v in zip(poll_prob, smoke_risk)))

# —— 修改4：诊断课件 CPD 参数问题并修正
# 课件 cpd_cancer 第1行对应 Cancer=0（未患病），填入 0.03/0.05/0.001/0.02，
# 第2行对应 Cancer=1（患病），填入 0.97/0.95/0.999/0.98 —— 两行写反，
# 导致"不吸烟者患癌概率 96.8%"这类违反医学常识的结果（真实基线患癌率约 3%）。
emit('课件 CPD 诊断：cpd_cancer 的患病/未患病两行概率填反，基线患癌率被算成 96.8%（应为约 3%）')
cpd_cancer_fixed = TabularCPD('Cancer', 2,
    [[0.97, 0.95, 0.999, 0.98], [0.03, 0.05, 0.001, 0.02]],
    evidence=['Smoker','Pollution'], evidence_card=[2,2])
model_fixed = DiscreteBayesianNetwork(edges1)
model_fixed.add_cpds(cpd_poll, cpd_smoke, cpd_cancer_fixed, cpd_xray, cpd_dysp)
emit(f'修正后模型校验 = {model_fixed.check_model()}')
infer_fixed = VariableElimination(model_fixed)
fix_queries = {
    '先验': {}, 'Smoker=0': {'Smoker':0}, 'Smoker=1': {'Smoker':1},
    'Pollution=1': {'Pollution':1}, 'Xray=1': {'Xray':1},
    'Xray=1,Dysp=1': {'Xray':1,'Dyspnoea':1},
}
orig_vals, fix_vals = [], []
for k, ev in fix_queries.items():
    orig_vals.append(qv(infer1, ['Cancer'], ev)[1])
    fix_vals.append(qv(infer_fixed, ['Cancer'], ev)[1])
    emit(f'{k:<16s} 课件={orig_vals[-1]:.4f}  修正={fix_vals[-1]:.4f}')
# 仅交换两行后虽使基线合理，但出现"吸烟反而降低患癌率"，说明课件数值排列也有问题。
# 按经典 Asia 网络重设：P(C|S=0,P=0)=0.001, P(C|S=0,P=1)=0.005, P(C|S=1,P=0)=0.03, P(C|S=1,P=1)=0.05
emit('仅交换行后吸烟反而成为保护因素，说明课件数值排列亦有问题；按经典 Asia 网络重设参数（吸烟提高患癌率）')
cpd_cancer_asia = TabularCPD('Cancer', 2,
    [[0.999, 0.995, 0.97, 0.95], [0.001, 0.005, 0.03, 0.05]],
    evidence=['Smoker','Pollution'], evidence_card=[2,2])
model_asia = DiscreteBayesianNetwork(edges1)
model_asia.add_cpds(cpd_poll, cpd_smoke, cpd_cancer_asia, cpd_xray, cpd_dysp)
infer_asia = VariableElimination(model_asia)
asia_vals = [qv(infer_asia, ['Cancer'], ev)[1] for ev in fix_queries.values()]
for k, a in zip(fix_queries, asia_vals): emit(f'{k:<16s} Asia标准参数={a:.4f}')

fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(fix_queries)); w = 0.26
ax.bar(x-w, orig_vals, w, label='课件参数（两行颠倒）', color='#C44E52')
ax.bar(x, fix_vals, w, label='仅交换行', color='#F0A35E')
ax.bar(x+w, asia_vals, w, label='Asia标准参数（推荐）', color='#55A868')
ax.set_xticks(x); ax.set_xticklabels(list(fix_queries.keys()), fontproperties=FP, rotation=15)
ax.set_ylabel('P(Cancer=1)', fontproperties=FP)
ax.set_title('癌症网络 CPD 参数三级对比', fontproperties=FP, fontsize=14)
ax.legend(prop=FP)
fig.tight_layout(); save(fig, 'c1_cpd_fix_compare.png')

# —— 修改5：证据似然 P(证据|Cancer)，体现"诊断推理"方向
evid_lh = []
for x in [0, 1]:
    for d in [0, 1]:
        p = infer1.query(variables=['Xray','Dyspnoea'], evidence={'Cancer':1}).values[x, d]
        evid_lh.append((f'Xray={x},Dyspnoea={d}', float(p)))
emit('给定患癌时各证据组合的似然：' + str(evid_lh))

# =====================================================================
# 案例 2：推荐信贝叶斯网络
# =====================================================================
emit('\n' + '='*70)
emit('案例2 推荐信贝叶斯网络（课件 9.2 第2部分）')
emit('='*70)

edges2 = [('D','G'), ('I','G'), ('I','S'), ('G','L')]
lay2 = {'D':(0,1), 'I':(2,1), 'G':(1,0), 'S':(2.6,-0.6), 'L':(0,-1)}
draw_bn(edges2, 'c2_network_structure.png', '学生是否获得推荐信贝叶斯网络', layout=lay2)

letter_bn = DiscreteBayesianNetwork(edges2)
d_cpd = TabularCPD('D', 2, [[0.6],[0.4]])
i_cpd = TabularCPD('I', 2, [[0.7],[0.3]])
g_cpd = TabularCPD('G', 3,
    [[0.3,0.05,0.9,0.5], [0.4,0.25,0.08,0.3], [0.3,0.7,0.02,0.2]],
    evidence=['I','D'], evidence_card=[2,2])
s_cpd = TabularCPD('S', 2, [[0.95,0.2],[0.05,0.8]], evidence=['I'], evidence_card=[2])
l_cpd = TabularCPD('L', 2, [[0.1,0.4,0.99],[0.9,0.6,0.01]], evidence=['G'], evidence_card=[3])
letter_bn.add_cpds(d_cpd, i_cpd, g_cpd, s_cpd, l_cpd)
emit(f'模型校验 check_model() = {letter_bn.check_model()}')
emit('课件 CPD 参数：\n' + '\n'.join(str(c) for c in letter_bn.get_cpds()))

infer2 = VariableElimination(letter_bn)
q_orig = infer2.query(['L'], evidence={'I':1,'D':1})
emit(f'课件原查询 P(L|I=1,D=1) = {q_orig}')

# —— 修改1：多组推理（正向预测 / 反向诊断 / 解释消除）
qL = lambda ev: qv(infer2, ['L'], ev)[1]
qG = lambda ev: qv(infer2, ['G'], ev)
qI = lambda ev: qv(infer2, ['I'], ev)

scenarios = {
    '先验 P(L=1)': {},
    'P(L=1|I=1,D=1)': {'I':1,'D':1},
    'P(L=1|G=2)': {'G':2},
    'P(L=1|G=0)': {'G':0},
    'P(L=1|S=1)': {'S':1},
    'P(L=1|S=0)': {'S':0},
    'P(L=1|I=1,S=1)': {'I':1,'S':1},
}
res2 = {k: qL(v) for k, v in scenarios.items()}
for k, v in res2.items(): emit(f'{k:<24s} = {v:.4f}')
fig, ax = plt.subplots(figsize=(9, 4.8))
bars = ax.bar(range(len(res2)), list(res2.values()),
              color=['#95A5A6']+['#3498DB']*(len(res2)-1))
for b, v in zip(bars, res2.values()): ax.text(b.get_x()+b.get_width()/2, v+0.015, f'{v:.3f}', ha='center')
ax.set_xticks(range(len(res2)))
ax.set_xticklabels(list(res2.keys()), fontproperties=FP, rotation=18, ha='right')
ax.set_ylabel('P(L=1) 获得推荐信概率', fontproperties=FP)
ax.set_ylim(0, 1.1)
ax.set_title('推荐信网络：不同证据下的获得推荐信概率', fontproperties=FP, fontsize=14)
fig.tight_layout(); save(fig, 'c2_L_posterior.png')

# —— 修改2：解释消除（explaining away）现象验证
# 观察到的 S=1 本来指向 I=1；若再知道 G=2（好成绩，也指向 I=1），I=1 的后验应被"解释掉"
pI_prior = qI({})[1]
pI_S1 = qI({'S':1})[1]
pI_S1_G2 = qI({'S':1, 'G':2})[1]
emit(f'解释消除验证：P(I=1)={pI_prior:.4f} → P(I=1|S=1)={pI_S1:.4f} → P(I=1|S=1,G=2)={pI_S1_G2:.4f}')
fig, ax = plt.subplots(figsize=(7, 4.5))
labels = ['先验 P(I=1)', '已知 S=1', '再已知 G=2']
vals = [pI_prior, pI_S1, pI_S1_G2]
bars = ax.bar(labels, vals, color=['#95A5A6','#3498DB','#E67E22'])
for b, v in zip(bars, vals): ax.text(b.get_x()+b.get_width()/2, v+0.01, f'{v:.3f}', ha='center')
ax.set_ylabel('P(I=1) 聪明的概率', fontproperties=FP)
ax.set_ylim(0, 1.05)
ax.set_title('贝叶斯网络的解释消除现象', fontproperties=FP, fontsize=14)
plt.setp(ax.get_xticklabels(), fontproperties=FP)
fig.tight_layout(); save(fig, 'c2_explaining_away.png')

# —— 修改3：G 成绩等级的后验对比（诊断推理：已知推荐信反推成绩）
g_prior = qG({})
g_L1 = qG({'L':1})
fig, ax = plt.subplots(figsize=(7.5, 4.5))
x = np.arange(3); w = 0.35
ax.bar(x-w/2, [g_prior[k] for k in [0,1,2]], w, label='先验 P(G)', color='#95A5A6')
ax.bar(x+w/2, [g_L1[k] for k in [0,1,2]], w, label='P(G|L=1)', color='#3498DB')
ax.set_xticks(x); ax.set_xticklabels(['G=0 差','G=1 中','G=2 好'], fontproperties=FP)
ax.set_ylabel('概率', fontproperties=FP)
ax.set_title('由推荐信反推成绩等级（诊断推理）', fontproperties=FP, fontsize=14)
ax.legend(prop=FP)
fig.tight_layout(); save(fig, 'c2_G_diagnosis.png')
emit('成绩后验对比：先验=' + str(g_prior) + '，已知获推荐信后=' + str(g_L1))

emit('\n9.2 全部实验完成。')
_log.close()
