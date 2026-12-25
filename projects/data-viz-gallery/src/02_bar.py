import os
# -*- coding: utf-8 -*-
"""实验2：柱状图（plt.bar 垂直 + plt.barh 水平）
提示词：绘制六个城市某月平均降水量的对比柱状图，垂直与水平各一，配色清晰。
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

cities = ["北京", "上海", "广州", "成都", "西安", "哈尔滨"]
rainfall = [62, 112, 198, 95, 58, 41]  # 某月平均降水量 mm

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2))
colors = ["#457B9D", "#1D3557", "#E63946", "#F4A261", "#2A9D8F", "#8E44AD"]

# 垂直柱状图
bars = ax1.bar(cities, rainfall, color=colors, edgecolor="white")
ax1.set_title("六城市某月平均降水量（垂直柱状图）", fontsize=12, )
ax1.set_ylabel("降水量（mm）")
ax1.tick_params(axis="x", rotation=20)
for b, v in zip(bars, rainfall):
    ax1.text(b.get_x() + b.get_width() / 2, v + 3, str(v), ha="center", fontsize=9)

# 水平柱状图
bars2 = ax2.barh(cities, rainfall, color=colors, edgecolor="white")
ax2.set_title("六城市某月平均降水量（水平柱状图）", fontsize=12, )
ax2.set_xlabel("降水量（mm）")
ax2.invert_yaxis()
for b, v in zip(bars2, rainfall):
    ax2.text(v + 3, b.get_y() + b.get_height() / 2, str(v), va="center", fontsize=9)

fig.tight_layout()
fig.savefig(f"{OUT}/02_bar.png", dpi=120)
plt.close(fig)
print("bar chart saved")
