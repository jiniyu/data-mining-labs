import os
# -*- coding: utf-8 -*-
"""实验9：词云图（wordcloud + jieba 中文分词）
提示词：用一段关于"数据可视化"的中文文本生成词云，按词频高矮显示，使用中文字体。
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import jieba
from wordcloud import WordCloud

FONT_PATH = "/System/Library/Fonts/STHeiti Medium.ttc"
font_manager.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs")
os.makedirs(OUT, exist_ok=True)

text = (
    "数据可视化 是 将 大量 数据 转化 为 图表 图像 的 技术 "
    "数据可视化 帮助 人们 直观 理解 数据 趋势 关联 模式 "
    "matplotlib 是 基础 绘图 库 折线图 柱状图 散点图 饼图 箱线图 "
    "seaborn 提供 高级 统计 图形 热力图 散点图 矩阵 美化 样式 "
    "python 数据 科学 分析 决策 支持 交互 探索 维度 细节 "
    "颜色 标记 线型 透明度 坐标 标题 图例 属性 设置 "
    "可视化 流程 采集 处理 映射 交互 感知 信息 传达 清晰 效率 "
)

# jieba 分词，去除单字与标点
words = [w for w in jieba.cut(text) if len(w) > 1 and not w.strip().isspace()]
seg_text = " ".join(words)

wc = WordCloud(
    font_path=FONT_PATH,
    width=900, height=500,
    background_color="white",
    max_words=80,
    colormap="viridis",
    prefer_horizontal=0.9,
).generate(seg_text)

fig, ax = plt.subplots(figsize=(9, 5))
ax.imshow(wc, interpolation="bilinear")
ax.axis("off")
ax.set_title("数据可视化 关键词词云", fontsize=14, )
fig.tight_layout()
fig.savefig(f"{OUT}/09_wordcloud.png", dpi=120)
plt.close(fig)
print("wordcloud saved")
