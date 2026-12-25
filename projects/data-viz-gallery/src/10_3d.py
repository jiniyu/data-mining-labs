import os
# -*- coding: utf-8 -*-
"""实验10：3D 图形（mplot3d 曲面图）
提示词：用 mplot3d 绘制一个三维曲面图，展示二元函数 z=sin(sqrt(x^2+y^2)) 的波形。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
import numpy as np

FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
os.makedirs(OUT, exist_ok=True)

x = np.linspace(-6, 6, 120)
y = np.linspace(-6, 6, 120)
X, Y = np.meshgrid(x, y)
R = np.sqrt(X**2 + Y**2)
Z = np.sin(R)

fig = plt.figure(figsize=(8, 6))
ax = fig.add_subplot(111, projection="3d")
surf = ax.plot_surface(X, Y, Z, cmap="coolwarm",
                       rstride=2, cstride=2, linewidth=0, antialiased=True)
ax.set_xlabel("X")
ax.set_ylabel("Y")
ax.set_zlabel("Z = sin(√(x²+y²))")
ax.set_title("三维曲面图示例", fontsize=13, )
fig.colorbar(surf, ax=ax, shrink=0.6, pad=0.1)
fig.tight_layout()
fig.savefig(f"{OUT}/10_3d.png", dpi=120)
plt.close(fig)
print("3d surface saved")
