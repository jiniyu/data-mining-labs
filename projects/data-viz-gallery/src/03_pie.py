import os
# -*- coding: utf-8 -*-
"""实验3：饼图（plt.pie）
提示词：绘制某网站一周流量来源占比饼图，显示百分比，突出最大来源。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
os.makedirs(OUT, exist_ok=True)

labels = ["搜索引擎", "直接访问", "社交媒体", "推荐链接", "其他"]
sizes = [38, 27, 18, 12, 5]
colors = ["#1D3557", "#457B9D", "#2A9D8F", "#E9C46A", "#E63946"]
explode = [0.08, 0, 0, 0, 0]  # 突出最大占比

fig, ax = plt.subplots(figsize=(7, 5.2))
wedges, texts, autotexts = ax.pie(
    sizes, labels=labels, colors=colors, explode=explode,
    autopct="%1.1f%%", startangle=140,
    textprops={"fontsize": 11},
    wedgeprops={"edgecolor": "white", "linewidth": 1.5})
for at in autotexts:
    at.set_color("white")
ax.set_title("某网站一周流量来源占比", fontsize=13, )
ax.axis("equal")
fig.tight_layout()
fig.savefig(f"{OUT}/03_pie.png", dpi=120)
plt.close(fig)
print("pie chart saved")
