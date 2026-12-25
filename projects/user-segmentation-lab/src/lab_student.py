# -*- coding: utf-8 -*-
"""
《人工智能营销》第二章 第五节　实验：从行为数据到兴趣模型
================================================================
本脚本按学号生成互不重复的实验样本。同一班级内，各样本的用户规模、
观测窗口长度、衰减系数、聚类结果与推荐结果均不相同，结果不可互换。

使用方式
    1. 本文件无需修改；
    2. 在 my_answers.py 中完成四项公式填空；
    3. 按菜单顺序执行五项任务，将输出数值填入实验报告。

运行
    python lab_student.py
================================================================
"""

import os
import re
import sys
import hashlib
import csv
import datetime
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

os.environ.setdefault("LOKY_MAX_CPU_COUNT", "1")

try:
    import numpy as np
    import pandas as pd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.cluster import KMeans
    from sklearn.decomposition import PCA, TruncatedSVD
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import roc_auc_score, confusion_matrix
    from sklearn.preprocessing import StandardScaler
    from scipy.sparse import coo_matrix
except ImportError as e:
    print("\n" + "=" * 62)
    print("依赖库缺失：" + str(e.name))
    print("=" * 62)
    print("请在 Anaconda Prompt 中执行以下命令：")
    print("    pip install pandas scikit-learn matplotlib scipy")
    print("若安装失败，请与任课教师联系。")
    print("=" * 62)
    input("\n按回车键退出。")
    sys.exit(1)

plt.rcParams["figure.dpi"] = 140
plt.rcParams["font.sans-serif"] = [ "SimHei", "DejaVu Sans","Heiti TC"]
plt.rcParams["axes.unicode_minus"] = False

DATA = "user_behavior.csv"
RECORD = Path("实验记录.csv")
STUDENT = {"name": "", "sid": "", "seed": 0}

# 参考实现：学生实现不可用时作为回退
REF = {
    "time_weight":    lambda d, lam: np.exp(-lam * np.asarray(d, dtype=float)),
    "normalize_rows": lambda M: np.divide(
        M, M.sum(axis=1, keepdims=True),
        out=np.zeros_like(M),
        where=M.sum(axis=1, keepdims=True) != 0),
    "cosine":         lambda a, b: float(
        np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12)),
    "top_k":          lambda s, k, seen: np.argsort(
        np.where(np.isin(np.arange(len(s)), list(seen)), -1.0, s))[::-1][:k],
}


# ============================== 输出与输入 ==============================
def line(title=""):
    print("\n" + "=" * 64)
    if title:
        print("  " + title)
        print("=" * 64)


def ask(prompt, default=""):
    hint = f"（回车采用默认值 {default}）" if default != "" else ""
    v = input(f"  {prompt}{hint}： ").strip()
    return v if v else str(default)


def ask_required(prompt):
    while True:
        v = input(f"  {prompt}： ").strip()
        if v:
            return v
        print("  该项为必填项，请重新输入。")


def ask_int(prompt, default, lo, hi):
    while True:
        raw = ask(prompt, default)
        try:
            v = int(str(raw).strip())
        except ValueError:
            print(f"  请输入 {lo} 至 {hi} 之间的整数。")
            continue
        if lo <= v <= hi:
            return v
        print(f"  取值应位于 {lo} 至 {hi} 之间，请重新输入。")


def load_answers():
    """导入 my_answers.py，并逐项读取四项实现"""
    try:
        import my_answers as m
    except Exception as e:
        print("\n  【错误】my_answers.py 导入失败：" + str(e))
        print("         常见原因为括号或引号未成对。")
        print("         请恢复该文件，或重新获取空白模板。")
        print("         本次实验将全程采用参考实现。\n")
        input("  按回车键继续。")
        return {}, {}

    funcs = {
        "time_weight": getattr(m, "time_weight", None),
        "normalize_rows": getattr(m, "normalize_rows", None),
        "cosine": getattr(m, "cosine", None),
        "top_k": getattr(m, "top_k", None),
    }
    return funcs, {}


CACHE = {}


def fill(name):
    """检测学生实现是否可用：可调用且返回非空即视为已完成。
    结果缓存，避免同一项重复检测。"""
    if name in CACHE:
        return CACHE[name]
    fn = FUNCS.get(name)
    ok = False
    if fn is not None:
        try:
            if name == "time_weight":
                probe = fn(np.array([0.0, 1.0, 10.0]), 0.1)
            elif name == "normalize_rows":
                probe = fn(np.array([[1.0, 1.0], [3.0, 1.0]]))
            elif name == "cosine":
                probe = fn(np.array([1.0, 0.0]), np.array([1.0, 0.0]))
            else:
                probe = fn(np.array([0.1, 0.9, 0.5]), 1, [])
            ok = probe is not None
        except Exception:
            ok = False
    CACHE[name] = ok
    return ok


def run(name, *args):
    """调用计算函数：优先使用学生实现，不可用时回退参考实现。"""
    if fill(name):
        try:
            return FUNCS[name](*args), True
        except Exception:
            pass
    return REF[name](*args), False


def record(task, params, summary):
    new = not RECORD.exists()
    with open(RECORD, "a", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["时间", "学号", "姓名", "实验编号", "任务",
                        "参数", "结果摘要"])
        w.writerow([datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    STUDENT["sid"], STUDENT["name"],
                    f"E-{STUDENT['seed'] % 100:02d}", task, params, summary])
    print(f"\n  [已写入 {RECORD}]")


def need_student():
    if STUDENT["name"]:
        return
    line("信息登记：学号用于生成实验样本，请如实填写")
    while True:
        sid = ask_required("学号（例：20230117）").strip()
        d = re.sub(r"\D", "", sid)
        if len(d) >= 4:
            STUDENT["sid"] = sid
            STUDENT["seed"] = int(d[-8:])
            break
        print("  学号应包含至少 4 位数字，请重新输入。")
    STUDENT["name"] = ask_required("姓名")


# ============================== 样本生成 ==============================
def profile():
    """由学号派生本次实验的全部随机参数

    以完整学号计算 SHA-256 摘要并取前若干位作为随机种子，而非直接使用
    学号末两位。若仅以末两位作为种子，学号相邻的两名学生会得到高度相近
    的样本规模、观测窗口与衰减系数，个体差异不足以支持独立分析。
    学号末两位仅用于生成便于核对的实验编号。
    """
    sid = STUDENT["sid"]
    h = int(hashlib.sha256(sid.encode("utf-8")).hexdigest()[:12], 16)
    return {
        "code": f"E-{STUDENT['seed'] % 100:02d}",
        "finger": f"{h & 0xFFFFFF:06x}",
        "n_users": 900 + h % 401,               # 用户规模 900~1300
        "window": 21 + (h >> 8) % 10,           # 观测窗口 21~30 天
        "lam": round(0.05 + ((h >> 16) % 20) / 100, 2),   # 衰减系数 0.05~0.24
        "seed": h % (2 ** 31),
    }


def load_my_data(p):
    """按观测窗口截取时间范围，并按学号种子抽取用户子集。"""
    if not Path(DATA).exists():
        print(f"\n  未找到数据文件 {DATA}。请将其与本脚本置于同一目录。")
        input("  按回车键退出。")
        sys.exit(1)
    df = pd.read_csv(DATA, parse_dates=["timestamp"])

    end = df.timestamp.max()
    start = end - pd.Timedelta(days=p["window"])
    df = df[(df.timestamp >= start) & (df.timestamp <= end)]

    users = df.user_id.unique()
    rng = np.random.default_rng(p["seed"])
    take = rng.choice(users, size=min(p["n_users"], len(users)), replace=False)
    df = df[df.user_id.isin(take)].sort_values("timestamp").reset_index(drop=True)
    return df


# ============================== 任务 1 ==============================
def task1():
    need_student()
    p = profile()
    line(f"任务 1　实验样本与数据概况（实验编号 {p['code']}）")
    df = load_my_data(p)

    n_u = df.user_id.nunique()
    n_i = df.item_id.nunique()
    dist = df.behavior_type.value_counts()
    buy = dist.get("buy", 0)

    print(f"  实验编号      {p['code']}　　数据指纹 {p['finger']}")
    print("                （编号取自学号末两位；指纹由完整学号生成。二者共同确定样本唯一性）")
    print(f"  观测窗口      {p['window']} 天　　{df.timestamp.min():%m-%d} 至 {df.timestamp.max():%m-%d}")
    print(f"  样本规模      {len(df):,} 条记录")
    print(f"  用户数        {n_u:,} 人")
    print(f"  商品数        {n_i:,} 个")
    print(f"  衰减系数 λ    {p['lam']}　（取值越大，历史行为权重衰减越快）")
    print("\n  行为类型分布：")
    for k, v in dist.items():
        print(f"    {k:<5}{v:>9,}   {v/len(df)*100:6.2f}%")
    print(f"\n  amount 缺失率    {df.amount.isna().mean()*100:6.2f}%")
    print(f"  category 缺失率  {df.category.isna().mean()*100:6.2f}%")

    print("\n" + "-" * 64)
    print("  【实验结果填写区 · 表 1】")
    print("-" * 64)
    print(f"  ① 实验编号            {p['code']}")
    print(f"  ② 观测窗口天数        {p['window']}")
    print(f"  ③ 用户数              {n_u}")
    print(f"  ④ 行为总条数          {len(df)}")
    print(f"  ⑤ 购买行为占比        {buy/len(df)*100:.2f}%")
    print(f"  ⑥ 时间衰减系数 λ      {p['lam']}")

    print("\n  【分析要点】")
    print("        衰减系数 λ 决定历史行为的权重衰减速度：λ 越大，观测期内较早的行为")
    print("        权重越低，兴趣表征越集中于近期行为。该参数属于建模选择，")
    print("        并非数据的客观属性，其取值应结合业务对时效性的要求确定。")

    record("任务1 实验样本", f"学号={STUDENT['sid']}；λ={p['lam']}；窗口={p['window']}天",
           f"用户={n_u}; 记录={len(df)}; buy占比={buy/len(df)*100:.2f}%")
    input("\n  按回车键返回主菜单。")


# ============================== 任务 2 ==============================
def task2():
    need_student()
    p = profile()
    line("任务 2　时间衰减权重的计算")
    df = load_my_data(p)

    print("  在兴趣建模中，不同时点的行为对当前兴趣的贡献并不相等：")
    print("  昨天的浏览记录，相比三个月前的浏览记录，在兴趣表征中的权重更高。")
    print(f"  本次实验的衰减系数 λ = {p['lam']}\n")

    fill("time_weight")
    ok = CACHE.get("time_weight")
    print("  [第 1 题] " + ("【已采用】学生实现" if ok else "【参考实现】未检测到有效实现"))

    now = df.timestamp.max()
    days_ago = (now - df.timestamp).dt.total_seconds() / 86400.0
    w, _ = run("time_weight", days_ago.values, p["lam"])
    df = df.copy()
    df["days_ago"] = days_ago.values
    df["weight"] = np.asarray(w, dtype=float)

    # 选取近期仍活跃、行为次数较多的用户作为样本，
    # 避免因用户已长期不活跃而使权重整体趋近于零，干扰对公式的观察
    recent = df[df.timestamp >= now - pd.Timedelta(days=2)]
    pool = recent.user_id.value_counts()
    if len(pool) == 0:
        pool = df.user_id.value_counts()
    top_u = pool.index[0]
    sub = df[df.user_id == top_u]
    last_gap = float(sub["days_ago"].min())
    print(f"\n  样本用户：近 2 日内有行为且记录最多的用户 {top_u}"
          f"（共 {len(sub)} 条行为，最近一次行为距今 {last_gap:.1f} 天）")
    print(f"    等权计数：每条行为权重记为 1　　　　　兴趣强度 = {len(sub)}")
    print(f"    衰减加权：权重随距今天数指数衰减　　　兴趣强度 = {sub.weight.sum():.2f}")
    print("    该用户最近 3 条行为的权重："
          + ", ".join(f"{v:.3f}" for v in
                     sub.sort_values("days_ago").weight.head(3)))
    print("    两种口径下同一用户的兴趣强度差异，即为时间衰减产生的效应。")

    print("\n" + "-" * 64)
    print("  【实验结果填写区 · 表 2】")
    print("-" * 64)
    print(f"  ① 衰减系数 λ                   {p['lam']}")
    print(f"  ② 该用户等权计数               {len(sub)}")
    print(f"  ③ 该用户衰减加权强度           {sub.weight.sum():.2f}")
    print(f"  ④ 距今第 0 天行为权重          "
          f"{float(run('time_weight', np.array([0.0]), p['lam'])[0][0]):.3f}")
    print(f"  ⑤ 距今第 7 天行为权重          "
          f"{float(run('time_weight', np.array([7.0]), p['lam'])[0][0]):.3f}")
    print(f"  ⑥ 距今第 {p['window']-1} 天行为权重        "
          f"{float(run('time_weight', np.array([float(p['window']-1)]), p['lam'])[0][0]):.3f}")

    print("\n  【分析要点】")
    print("        若某用户的行为集中于观测期起始阶段，其衰减加权强度将显著低于等权计数。")
    print("        该差异可能源于用户兴趣的自然减弱，也可能源于观测窗口的截取方式，")
    print("        二者需要通过延长观测期或引入更长的历史数据加以区分。")

    record("任务2 时间衰减", f"λ={p['lam']}；第1题={'已完成' if ok else '未完成'}",
           f"样本用户 等权={len(sub)} 加权={sub.weight.sum():.2f}")
    input("\n  按回车键返回主菜单。")


# ============================== 任务 3 ==============================
def build_embedding(df, p, k_comp=6):
    """加权、归一化、SVD 降维，得到用户向量与品类向量

    分解在「用户 × 品类」矩阵上进行，而非「用户 × 商品」矩阵。
    商品维度的取值数千，矩阵密度不足 1%，分解所得因子以噪声为主；
    品类维度仅十余项，矩阵密度较高，因子具备可解释性。
    """
    d = df.dropna(subset=["category"]).copy()
    u_codes, u_uniq = pd.factorize(d.user_id)
    c_codes, c_uniq = pd.factorize(d.category)
    M = coo_matrix((d.weight.values, (u_codes, c_codes)),
                   shape=(len(u_uniq), len(c_uniq))).toarray().astype(np.float32)

    fill("normalize_rows")
    ok = CACHE.get("normalize_rows")
    Mn, _ = run("normalize_rows", M)
    Mn = np.asarray(Mn, dtype=np.float32)
    if Mn.shape != M.shape:
        Mn = REF["normalize_rows"](M).astype(np.float32)

    k = max(1, min(k_comp, min(Mn.shape) - 1))
    # 归一化后各用户向量均位于非负象限，任意两者的余弦相似度普遍接近 1。
    # 扣除全站平均品类偏好后，剩余分量为用户相对于全站均值的偏好偏移，
    # 相似度方具备区分度。
    Mc = Mn - Mn.mean(axis=0, keepdims=True)
    svd = TruncatedSVD(n_components=k, random_state=p["seed"])
    U = svd.fit_transform(Mc)          # 用户向量 (用户数, k)
    V = svd.components_                # 品类向量 (k, 品类数)
    return d, M, Mn, Mc, U, V, u_uniq, c_uniq, svd, ok


def task3():
    need_student()
    p = profile()
    line("任务 3　兴趣向量表示与相似用户检索")
    df = load_my_data(p)
    now = df.timestamp.max()
    df["days_ago"] = (now - df.timestamp).dt.total_seconds() / 86400.0
    w, _ = run("time_weight", df.days_ago.values, p["lam"])
    df["weight"] = np.asarray(w, dtype=float)

    miss = df.category.isna().mean() * 100
    print(f"  样本中有 {miss:.1f}% 的行为缺少品类标识（category 为空），")
    print("  该部分记录无法参与兴趣建模，予以剔除。此为用户行为数据中的常规损耗。\n")

    d, M, Mn, Mc, U, V, u_uniq, c_uniq, svd, ok2 = build_embedding(df, p)
    dens = M.astype(bool).sum() / M.size * 100
    print(f"  原始矩阵      {M.shape[0]:,} 用户 × {M.shape[1]} 品类，矩阵密度 {dens:.1f}%")
    print("  [第 2 题]     " + ("【已采用】学生实现" if ok2 else "【参考实现】未检测到有效实现"))
    print(f"  降维结果      {U.shape[0]:,} 用户 × {U.shape[1]} 个潜在因子")
    print(f"  {U.shape[1]} 个潜在因子累计解释 {svd.explained_variance_ratio_.sum()*100:.1f}% 的方差")
    print("  （每个潜在因子为若干品类偏好分量的线性组合）")
    print("  （相似度计算前已扣除全站平均品类偏好，剩余分量为相对偏好偏移）")

    # 选取行为记录较充分的目标用户
    rng = np.random.default_rng(p["seed"] + 1)
    active = df.groupby("user_id").size()
    cands = active[active >= 5].index.values
    target = int(rng.choice(cands)) if len(cands) else int(active.index[0])
    ti = int(np.where(u_uniq == target)[0][0])

    print(f"\n  目标用户：{target}")

    # ---- 相似用户检索（第 3 题）----
    fill("cosine")
    ok3 = CACHE.get("cosine")
    print("  [第 3 题]     " + ("【已采用】学生实现" if ok3 else "【参考实现】未检测到有效实现"))
    sims = np.array([run("cosine", U[ti], U[j])[0] for j in range(len(U))])
    order = [j for j in np.argsort(sims)[::-1] if j != ti][:5]
    others = np.delete(sims, ti)
    print(f"\n  该用户与全站用户的相似度分布：最小值 {others.min():.3f}，"
          f"中位数 {np.median(others):.3f}，最大值 {others.max():.3f}")
    print("  品类维度较低时，余弦相似度整体偏高属正常现象；")
    print("  其相对排序较绝对值更具解释意义。")

    print("\n  相似度最高的 5 位用户（末列为该用户的品类偏好占比，非行为次数）：")
    print(f"    {'排序':<4}{'用户 ID':<12}{'相似度':<9}{'行为条数':<9}品类偏好构成")
    for r, j in enumerate(order, 1):
        uu = int(u_uniq[j])
        row = Mn[j]
        top2 = [k for k in np.argsort(row)[::-1][:2] if row[k] > 0.01]
        his = "、".join(f"{c_uniq[k]} {row[k]*100:.0f}%" for k in top2)
        print(f"    {r:<4}{uu:<12}{sims[j]:<9.3f}{int(active.get(uu, 0)):<9}"
              f"{his if his else '—'}")

    # ---- 品类拓展建议（第 4 题）----
    fill("top_k")
    ok4 = CACHE.get("top_k")
    print("\n  [第 4 题]     " + ("【已采用】学生实现" if ok4 else "【参考实现】未检测到有效实现"))

    bought = d.loc[d.user_id == target, "category"].unique()
    seen_cat = [int(np.where(c_uniq == c)[0][0]) for c in bought if c in set(c_uniq)]
    prof = Mn[ti]

    print("\n  目标用户的品类偏好占比（◆ 表示已购买该品类）：")
    for j in np.argsort(prof)[::-1][:6]:
        if prof[j] <= 0:
            continue
        mark = "◆" if j in seen_cat else " "
        print(f"    {mark} {c_uniq[j]:<38}{prof[j]*100:5.1f}%")

    neighbors = order[:20]
    simw = np.clip(sims[neighbors], 0, None)
    pref_nb = (simw[:, None] * Mn[neighbors]).sum(0) / (simw.sum() + 1e-9)
    # 计算相似人群相对目标用户的品类偏好偏移，而非绝对偏好
    lift = pref_nb - prof
    cand, _ = run("top_k", lift, len(c_uniq), seen_cat)
    cand = np.asarray(cand).astype(int)

    print("\n  品类拓展建议：以相似度最高的 20 位用户为参照，")
    print("  计算目标用户的品类偏好偏移（已排除已购买品类）：")
    seen_items = set(df.loc[df.user_id == target, "item_id"])
    shown = []
    for j in cand:
        if len(shown) >= 2:
            break
        if j in seen_cat:
            continue
        cat = c_uniq[j]
        pool = d[(d.category == cat) & (~d.item_id.isin(seen_items))]
        pop = pool.groupby("item_id").size().sort_values(ascending=False)
        item = int(pop.index[0]) if len(pop) else None
        shown.append((cat, float(lift[j]), item))
        sign = "高于" if lift[j] >= 0 else "低于"
        print(f"    {len(shown)}. {cat:<36}偏好{sign}目标用户 {abs(lift[j])*100:4.1f} 个百分点"
              f"　候选商品 {item if item else '—'}")

    if shown:
        best = shown[0][1] * 100
        print(f"\n    相似人群与目标用户的偏好偏移最大为 {best:.1f} 个百分点。")
        if best < 2:
            print("    该结果反映平台用户兴趣分布较为集中，品类拓展空间有限。")
            print("    营销含义：相对于品类拓展，在既有品类内提升渗透率更为可行。")
        else:
            print("    该偏移可支撑新品类试推。")

    print("\n" + "-" * 64)
    print("  【实验结果填写区 · 表 3】")
    print("-" * 64)
    print(f"  ① 目标用户 ID            {target}")
    print(f"  ② 潜在因子个数           {U.shape[1]}")
    print(f"  ③ 方差解释比例           {svd.explained_variance_ratio_.sum()*100:.1f}%")
    print(f"  ④ 最高相似度             {sims[order[0]]:.3f}")
    if shown:
        print(f"  ⑤ 首选拓展品类           {shown[0][0]}")
        print(f"  ⑥ 偏好偏移               {shown[0][1]*100:+.1f} 个百分点")
    else:
        print("  ⑤ 首选拓展品类           无可用品类")
        print("  ⑥ 偏好偏移               —")

    print("\n  【分析要点】")
    print("        品类拓展推荐指向未购买品类，复购推荐指向已购买品类。")
    print("        前者有助于扩大品类覆盖，但转化路径较长；后者转化效率较高，")
    print("        但会使品类结构趋于集中。两者取舍取决于业务所处阶段。")

    record("任务3 兴趣向量", f"目标用户={target}；因子数={U.shape[1]}；"
           f"第2题={'已完成' if ok2 else '未完成'}；第3题={'已完成' if ok3 else '未完成'}；"
           f"第4题={'已完成' if ok4 else '未完成'}",
           f"方差解释={svd.explained_variance_ratio_.sum()*100:.1f}%; "
           f"最高相似度={sims[order[0]]:.3f}; 首选拓展品类={shown[0][0] if shown else '无'}")
    input("\n  按回车键返回主菜单。")


# ============================== 任务 4 ==============================
def task4():
    need_student()
    p = profile()
    line("任务 4　购买行为预测模型")
    df = load_my_data(p)

    print("  方法：将观测期按时间切分为两段，前 70% 用于构造特征，后 30% 用于确定标签。")
    print("  特征窗口与标签窗口不重叠，以避免标签泄露。\n")

    t0, t1 = df.timestamp.min(), df.timestamp.max()
    cut = t0 + (t1 - t0) * 0.7

    past = df[df.timestamp <= cut].copy()
    future = df[df.timestamp > cut].copy()
    print(f"  特征窗口  {t0:%m-%d %H:%M} 至 {cut:%m-%d %H:%M}　　{len(past):,} 条记录")
    print(f"  标签窗口  {cut:%m-%d %H:%M} 至 {t1:%m-%d %H:%M}　　{len(future):,} 条记录")

    now = past.timestamp.max()
    past["days_ago"] = (now - past.timestamp).dt.total_seconds() / 86400.0
    w, _ = run("time_weight", past.days_ago.values, p["lam"])
    past["weight"] = np.asarray(w, dtype=float)

    g = past.groupby("user_id")
    feat = pd.DataFrame({
        "活跃天数": g["timestamp"].apply(lambda s: s.dt.date.nunique()),
        "行为次数": g.size(),
        "加购次数": past[past.behavior_type == "cart"].groupby("user_id").size(),
        "浏览品类数": g["category"].nunique(),
        "平均间隔天数": g["days_ago"].apply(
            lambda s: s.sort_values().diff().mean() if len(s) > 1 else 0),
        "加权兴趣强度": g["weight"].sum(),
    }).fillna(0.0)

    bought = set(future.loc[future.behavior_type == "buy", "user_id"].unique())
    feat["是否购买"] = [1 if u in bought else 0 for u in feat.index]

    pos = int(feat["是否购买"].sum())
    print(f"\n  可建模用户 {len(feat):,} 人，其中标签窗口内发生购买的用户 {pos} 人"
          f"（{pos/max(len(feat),1)*100:.1f}%）")

    if pos < 5 or pos > len(feat) - 5:
        print("\n  本样本的正负类比例过于失衡，无法建模。请更换设备或与任课教师联系。")
        record("任务4 购买预测", "样本不可用", f"正例={pos}")
        input("\n  按回车键返回主菜单。")
        return

    X = feat.drop(columns=["是否购买"])
    y = feat["是否购买"].values
    Xs = StandardScaler().fit_transform(X.values)

    model = LogisticRegression(class_weight="balanced", max_iter=2000,
                              random_state=p["seed"] % 1000)
    model.fit(Xs, y)
    prob = model.predict_proba(Xs)[:, 1]
    auc = roc_auc_score(y, prob)
    pred = (prob >= 0.5).astype(int)
    cm = confusion_matrix(y, pred)

    print("\n  模型：逻辑回归（类别权重平衡，以处理样本不平衡）")
    print(f"  AUC = {auc:.3f}　（0.5 相当于随机排序；0.8 以上具备实际应用价值）")
    print("\n  混淆矩阵（行：实际类别；列：预测类别）：")
    print("                    预测未购买    预测购买")
    print(f"    实际未购买    {cm[0,0]:>10}  {cm[0,1]:>10}")
    print(f"    实际购买      {cm[1,0]:>10}  {cm[1,1]:>10}")
    print("  注：类别权重平衡会使模型倾向预测正类，故预测购买人数明显多于实际购买人数。")
    print("      实际应用时可依据业务目标调整判定阈值。")

    imp = pd.Series(model.coef_[0], index=X.columns).sort_values(
        key=lambda s: s.abs(), ascending=False)
    print("\n  特征重要性排序（标准化回归系数，绝对值越大贡献越高）：")
    for k, v in imp.items():
        bar = "█" * min(int(abs(v) * 8), 30)
        print(f"    {k:<12}{v:+7.2f}  {bar}")

    print("\n  注：行为次数与加权兴趣强度存在较强共线性，个别系数可能为负。")
    print("      应以排序判断特征重要性，不宜单独解释单个系数的符号。")

    print("\n" + "-" * 64)
    print("  【实验结果填写区 · 表 4】")
    print("-" * 64)
    print(f"  ① 建模用户数            {len(feat)}")
    print(f"  ② 正样本数              {pos}")
    print(f"  ③ AUC                   {auc:.3f}")
    print(f"  ④ 最重要特征            {imp.index[0]}")
    print(f"  ⑤ 该特征系数            {imp.iloc[0]:+.2f}")

    print("\n  【分析要点】")
    print("        AUC 为 0.6 量级时，模型仅具备弱区分能力，不宜直接用于资源分配；")
    print("        可作为候选池筛选的辅助依据，并与人工规则结合使用。")
    print("        AUC 偏低通常源于正样本稀少、特征信息不足或行为周期过短。")

    record("任务4 购买预测", f"λ={p['lam']}；逻辑回归 class_weight=balanced",
           f"样本={len(feat)}; 正例={pos}; AUC={auc:.3f}; 首位特征={imp.index[0]}")
    input("\n  按回车键返回主菜单。")


# ============================== 任务 5 ==============================
def task5():
    need_student()
    p = profile()
    line("任务 5　用户分群与群体命名")
    df = load_my_data(p)

    now = df.timestamp.max()
    df["days_ago"] = (now - df.timestamp).dt.total_seconds() / 86400.0
    w, _ = run("time_weight", df.days_ago.values, p["lam"])
    df["weight"] = np.asarray(w, dtype=float)

    g = df.groupby("user_id")
    ft = pd.DataFrame({
        "活跃天数": g["timestamp"].apply(lambda s: s.dt.date.nunique()),
        "购买次数": df[df.behavior_type == "buy"].groupby("user_id").size(),
        "加购次数": df[df.behavior_type == "cart"].groupby("user_id").size(),
        "加权兴趣强度": g["weight"].sum(),
    }).fillna(0.0)

    print("  聚类前执行两项预处理：")
    print("    ① 对数变换 log(1+x)：压缩少数高频用户的极端取值，避免其单独成簇，")
    print("       致使其余多数用户集中于同一簇。")
    print("    ② 标准化：消除量纲差异，使四项特征处于同一尺度。")
    Ft = np.log1p(ft.values)
    print()
    for i, col in enumerate(ft.columns):
        print(f"    {col:<12}原始最大值 {ft[col].max():>9.1f}　"
              f"对数变换后最大值 {Ft[:, i].max():>6.2f}")

    K = ask_int("拟划分的群体数量（2 至 6）", 3, 2, 6)
    X = StandardScaler().fit_transform(Ft)
    km = KMeans(n_clusters=K, n_init=10, random_state=p["seed"] % 10000)
    ft["cluster"] = km.fit_predict(X)

    summary = ft.groupby("cluster").mean().round(2)
    summary["人数"] = ft.cluster.value_counts().sort_index()
    summary["占比"] = (summary["人数"] / len(ft) * 100).round(1).astype(str) + "%"
    print("\n  各类群体的平均特征：\n")
    print(summary.to_string())

    print("\n" + "-" * 64)
    print("  为每一类用户命名。命名依据：是否发生购买、购买频次、活跃程度。")
    print("  命名应便于业务方理解，例如「高价值常客」「高活跃未转化」「低活跃用户」。")
    print("-" * 64)

    names = {}
    for c in summary.index:
        r = summary.loc[c]
        if r["购买次数"] >= 1:
            hint = "该群体已发生购买，关注客单价、复购率与忠诚度"
        elif r["活跃天数"] >= summary["活跃天数"].median():
            hint = "该群体未发生购买但活跃度较高，属高兴趣低转化"
        else:
            hint = "该群体未发生购买且活跃度较低，属沉睡或流失风险"
        print(f"\n  第 {c} 类：{int(r['人数'])} 人（{r['占比']}），"
              f"活跃 {r['活跃天数']:.1f} 天，购买 {r['购买次数']:.2f} 次")
        print(f"    {hint}")
        names[c] = ask_required(f"第 {c} 类用户命名")

    ft["群名"] = ft["cluster"].map(names)
    ccol = {c: ["#1F3A64", "#B53A28", "#5B8C5A", "#C08A2E", "#6A4C93", "#2A9D8F"][i % 6]
            for i, c in enumerate(summary.index)}

    # 图 1：加权兴趣强度分布
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    ax.hist(ft["加权兴趣强度"], bins=25, edgecolor="white", color="#1F3A64")
    ax.set_xlabel("Weighted interest strength")
    ax.set_ylabel("Number of users")
    ax.set_title("Distribution of Time-decayed Interest Strength")
    fig.tight_layout()
    fig.savefig("结果_任务5_图1_兴趣强度分布.png")
    plt.close(fig)

    # 图 2：各群体平均指标
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.5))
    labels = [names[c] for c in summary.index]
    for ax, col in zip(axes, ["active days", "number of days", "weighted interest"]):
        bars = ax.bar(labels, summary[col], color=[ccol[c] for c in summary.index])
        ax.bar_label(bars, fmt="%.1f", fontsize=8, padding=2)
        ax.set_title(col)
        ax.tick_params(axis="x", rotation=15, labelsize=9)
        ax.margins(y=0.18)
    fig.suptitle("Average Metrics by Segment")
    fig.tight_layout()
    fig.savefig("结果_任务5_图2_群体对比.png")
    plt.close(fig)

    # 图 3：主成分二维投影
    X2 = PCA(n_components=2, random_state=p["seed"] % 1000).fit_transform(X)
    fig, ax = plt.subplots(figsize=(6, 5))
    for c in summary.index:
        m = ft.cluster == c
        ax.scatter(X2[m, 0], X2[m, 1], s=12, alpha=0.7, color=ccol[c],
                   label=f"{names[c]} (n={m.sum()})")
    ax.set_xlabel("PC1")
    ax.set_ylabel("PC2")
    ax.set_title("User Segments in 2D (PCA)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig("结果_任务5_图3_分群散点.png")
    plt.close(fig)

    ft.to_csv("结果_任务5_用户分群表.csv", encoding="utf-8-sig")

    print("\n  已生成 3 张图表与 1 份分群结果表：")
    for f in ["结果_任务5_图1_兴趣强度分布.png", "结果_任务5_图2_群体对比.png",
              "结果_任务5_图3_分群散点.png", "结果_任务5_用户分群表.csv"]:
        print("    " + f)

    print("\n" + "-" * 64)
    print("  【实验结果填写区 · 表 5】")
    print("-" * 64)
    print(f"  ① K = {K}")
    for c in summary.index:
        r = summary.loc[c]
        print(f"  ② {names[c]:<8} 人数 {int(r['人数']):>5}　占比 {r['占比']:>6}　"
              f"购买 {r['购买次数']:.2f}　活跃 {r['活跃天数']:.1f}")

    record("任务5 用户分群", f"K={K}；群体命名={names}",
           "人数=" + ",".join(str(int(v)) for v in summary["人数"]))
    input("\n  按回车键返回主菜单。")


# ============================== 主菜单 ==============================
def main():
    line("《人工智能营销》第二章 第五节　实验：从行为数据到兴趣模型")
    print("""
  本实验依次完成兴趣建模流程的五个环节：

     任务 1　数据准备　　按学号生成实验样本
     任务 2　特征构造　　计算时间衰减权重                    【第 1 题】
     任务 3　表示学习　　矩阵分解、相似用户检索、品类拓展    【第 2/3/4 题】
     任务 4　预测建模　　构造特征、训练分类模型、评估效果
     任务 5　业务落地　　用户分群、群体命名、策略输出

""")

    while True:
        print("=" * 64)
        print("  1　任务 1　实验样本与数据概况")
        print("  2　任务 2　时间衰减权重　　　　　【第 1 题】")
        print("  3　任务 3　兴趣向量与相似用户　　【第 2/3/4 题】")
        print("  4　任务 4　购买行为预测")
        print("  5　任务 5　用户分群与命名")
        print("  9　公式完成情况")
        print("  0　退出")
        print("=" * 64)
        try:
            c = input("  选择：").strip()
        except EOFError:
            print("\n  （输入已结束，程序退出）")
            break
        if c == "0":
            print("\n  实验记录.csv 须与实验报告一并提交。\n")
            break
        if c == "9":
            need_student()
            print()
            for k, v in [("time_weight", "第 1 题　时间衰减权重"),
                         ("normalize_rows", "第 2 题　兴趣归一化"),
                         ("cosine", "第 3 题　余弦相似度"),
                         ("top_k", "第 4 题　推荐 Top-K")]:
                print(f"    {v:<24}"
                      + ("【已完成】" if fill(k) else "【未完成】"))
            continue
        fn = {"1": task1, "2": task2, "3": task3, "4": task4, "5": task5}.get(c)
        if fn is None:
            print("  请输入 0 至 9 之间的编号。")
            continue
        try:
            fn()
        except KeyboardInterrupt:
            print("\n  已中断，返回主菜单。")
        except Exception as e:
            print(f"\n  执行出错：{type(e).__name__}: {e}")
            print("  请将错误信息截图提交任课教师。")


FUNCS = {}


if __name__ == "__main__":
    _f, _ = load_answers()
    FUNCS.update(_f)
    main()
