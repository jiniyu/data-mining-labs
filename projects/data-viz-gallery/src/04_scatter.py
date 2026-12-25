import os
# -*- coding: utf-8 -*-
"""实验4：散点图（plt.scatter）
提示词：绘制学习时长与考试成绩的散点图，点的颜色映射成绩高低，观察相关性。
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

rng = np.random.default_rng(42)
study_hours = rng.uniform(1, 10, 60)
# 成绩与学习时长正相关，叠加随机噪声
scores = 50 + 5 * study_hours + rng.normal(0, 8, 60)
scores = np.clip(scores, 0, 100)

fig, ax = plt.subplots(figsize=(7, 4.6))
sc = ax.scatter(study_hours, scores, c=scores, cmap="viridis",
                s=55, alpha=0.8, edgecolors="white", linewidths=0.6)
ax.set_xlabel("每日学习时长（小时）")
ax.set_ylabel("考试成绩（分）")
ax.set_title("学习时长与考试成绩的关系（散点图）", fontsize=13, )
ax.grid(True, linestyle="--", alpha=0.4)
cb = fig.colorbar(sc, ax=ax)
cb.set_label("成绩")
# 趋势线
z = np.polyfit(study_hours, scores, 1)
p = np.poly1d(z)
xs = np.linspace(study_hours.min(), study_hours.max(), 100)
ax.plot(xs, p(xs), color="#E63946", linestyle="--", linewidth=2, label="趋势线")
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(f"{OUT}/04_scatter.png", dpi=120)
plt.close(fig)
print("scatter chart saved")
