import os
# -*- coding: utf-8 -*-
"""实验5：箱线图（plt.boxplot）
提示词：对比三个班级数学期末成绩的分布，填充箱体颜色并标出离群值。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
os.makedirs(OUT, exist_ok=True)

rng = np.random.default_rng(7)
c1 = rng.normal(78, 8, 35)
c2 = rng.normal(85, 6, 35)
c3 = rng.normal(72, 10, 35)
# 人为制造一个离群值
c3 = np.append(c3, [45])
data = [c1, c2, c3]

fig, ax = plt.subplots(figsize=(7, 4.6))
box = ax.boxplot(data, patch_artist=True, tick_labels=["一班", "二班", "三班"],
                 showmeans=True, meanprops={"marker": "D", "markerfacecolor": "orange",
                                            "markeredgecolor": "black", "markersize": 7})
fill_colors = ["#A8DADC", "#457B9D", "#E63946"]
for patch, fc in zip(box["boxes"], fill_colors):
    patch.set_facecolor(fc)
    patch.set_alpha(0.75)
for median in box["medians"]:
    median.set_color("black")
    median.set_linewidth(2)
ax.set_ylabel("数学期末成绩（分）")
ax.set_title("三个班级数学期末成绩分布对比（箱线图）", fontsize=13, )
ax.grid(True, axis="y", linestyle="--", alpha=0.4)
fig.tight_layout()
fig.savefig(f"{OUT}/05_boxplot.png", dpi=120)
plt.close(fig)
print("boxplot saved")
