import os
# -*- coding: utf-8 -*-
"""实验1：折线图 —— 提示词迭代对比演示
v1（朴素提示词）："用 matplotlib 画一个折线图"
v2（改进提示词）：明确数据含义、中文标题/坐标轴、颜色标记、网格、图例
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

# ---------- v1：朴素提示词得到的"最小可用"图表 ----------
fig, ax = plt.subplots(figsize=(6, 3.6))
x = np.arange(-2 * np.pi, 2 * np.pi, 0.1)
ax.plot(x, np.cos(x))
fig.savefig(f"{OUT}/01a_line_basic.png", dpi=120)
plt.close(fig)

# ---------- v2：改进提示词后得到的"信息丰富"图表 ----------
fig, ax = plt.subplots(figsize=(7, 4.2))
days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
temp = [22, 24, 21, 26, 28, 30, 27]
x = np.arange(len(days))
ax.plot(x, temp, color="#E63946", marker="o", linewidth=2, markersize=7,
        linestyle="-", label="最高气温")
for xi, yi in zip(x, temp):
    ax.annotate(f"{yi}℃", (xi, yi), textcoords="offset points",
                xytext=(0, 8), ha="center", fontsize=9, color="#444")
ax.set_xticks(x)
ax.set_xticklabels(days)
ax.set_xlabel("星期")
ax.set_ylabel("温度（℃）")
ax.set_title("某城市一周最高气温走势", fontsize=13, )
ax.grid(True, linestyle="--", alpha=0.4)
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig(f"{OUT}/01b_line_improved.png", dpi=120)
plt.close(fig)
print("line charts saved")
