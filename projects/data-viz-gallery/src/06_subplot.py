import os
# -*- coding: utf-8 -*-
"""实验6：subplot 子图（2x2 布局）
提示词：用 add_subplot 在 2x2 画布上分别绘制 sin、cos、tan 与随机散点，并加中文标题。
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

fig = plt.figure(figsize=(9, 6.5))
fig.subplots_adjust(hspace=0.35, wspace=0.25)

x = np.linspace(0, 2 * np.pi, 200)

ax1 = fig.add_subplot(2, 2, 1)
ax1.plot(x, np.sin(x), color="#E63946")
ax1.set_title("正弦函数 sin(x)")
ax1.grid(True, alpha=0.3)

ax2 = fig.add_subplot(2, 2, 2)
ax2.plot(x, np.cos(x), color="#1D3557")
ax2.set_title("余弦函数 cos(x)")
ax2.grid(True, alpha=0.3)

ax3 = fig.add_subplot(2, 2, 3)
ax3.plot(x, np.tan(x), color="#2A9D8F")
ax3.set_ylim(-5, 5)
ax3.set_title("正切函数 tan(x)")
ax3.grid(True, alpha=0.3)

ax4 = fig.add_subplot(2, 2, 4)
xs = np.linspace(0, 2, 100)
ax4.scatter(xs, np.random.rand(100), color="#F4A261", s=25, alpha=0.8)
ax4.set_title("随机散点")
ax4.grid(True, alpha=0.3)

fig.suptitle("Matplotlib 子图（subplot）综合示例", fontsize=14, )
fig.savefig(f"{OUT}/06_subplot.png", dpi=120)
plt.close(fig)
print("subplot saved")
