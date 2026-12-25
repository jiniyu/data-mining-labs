import os
# -*- coding: utf-8 -*-
"""实验7：Seaborn 热力图（相关性分析）
提示词：生成一组房价相关特征数据，计算相关系数矩阵并用热力图展示，标注数值。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
import pandas as pd
import seaborn as sns

FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
os.makedirs(OUT, exist_ok=True)

rng = np.random.default_rng(2024)
n = 200
area = rng.normal(100, 25, n)            # 面积 m^2
bedrooms = (area / 30 + rng.normal(0, 0.5, n)).round().clip(1, 5)
age = rng.integers(0, 30, n)             # 房龄 年
school = rng.uniform(60, 100, n)         # 学区评分
# 价格由面积、学区正向影响，房龄负向影响，叠加噪声
price = (area * 0.6 + school * 1.5 - age * 0.8
         + rng.normal(0, 15, n) + 50)

df = pd.DataFrame({
    "面积": area, "卧室数": bedrooms, "房龄": age,
    "学区评分": school, "价格": price,
})
corr = df.corr()

fig, ax = plt.subplots(figsize=(7, 5.6))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm",
            vmin=-1, vmax=1, linewidths=0.5, ax=ax,
            annot_kws={"fontsize": 10})
ax.set_title("房价相关特征相关系数热力图", fontsize=13, )
fig.tight_layout()
fig.savefig(f"{OUT}/07_heatmap.png", dpi=120)
plt.close(fig)
print("heatmap saved")
