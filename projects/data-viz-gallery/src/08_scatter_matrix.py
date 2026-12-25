import os
# -*- coding: utf-8 -*-
"""实验8：散点图矩阵（pandas scatter_matrix）
提示词：生成多名学生四门课成绩数据，用散点图矩阵观察变量间关系，对角线用核密度图。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd
from pandas.plotting import scatter_matrix

FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
os.makedirs(OUT, exist_ok=True)

rng = np.random.default_rng(99)
n = 120
chinese = rng.normal(75, 10, n)
math = chinese * 0.6 + rng.normal(30, 8, n)      # 与语文正相关
english = rng.normal(78, 9, n)
physics = math * 0.7 + rng.normal(22, 7, n)      # 与数学正相关
df = pd.DataFrame({
    "语文": np.clip(chinese, 0, 100),
    "数学": np.clip(math, 0, 100),
    "英语": np.clip(english, 0, 100),
    "物理": np.clip(physics, 0, 100),
})

axes = scatter_matrix(df, alpha=0.6, figsize=(8, 8),
                       diagonal="kde", marker="o",
                       color="#457B9D", grid=True)
fig = plt.gcf()
fig.suptitle("四门课成绩散点图矩阵", fontsize=14, y=0.92)
fig.savefig(f"{OUT}/08_scatter_matrix.png", dpi=120)
plt.close(fig)
print("scatter matrix saved")
