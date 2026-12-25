from wordcloud import WordCloud
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image
import matplotlib.font_manager as fm

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'STHeiti', 'PingFang SC', 'Hiragino Sans GB']
plt.rcParams['axes.unicode_minus'] = False

# 消极词及其权重
negative_words = {
    "差评": 373,
    "闪退": 373,
    "还贵": 342,
    "极差": 314,
    "太差": 386,
    "破损": 289,
    "噪音": 277,
    "客服": 279,
    "千万别": 263,
    "不推荐": 250,
    "失望": 245,
    "糟糕": 230,
    "坑人": 220,
    "难用": 210,
    "卡顿": 200,
    "垃圾": 195,
    "后悔": 190,
    "体验差": 185,
    "态度差": 180,
    "服务差": 175,
    "环境差": 170,
    "卫生差": 165,
    "设施差": 160,
    "性价比低": 155,
    "不值得": 150,
    "浪费钱": 145,
    "再也不来": 140,
    "避雷": 135,
    "踩坑": 130,
    "不卫生": 125,
    "脏乱": 120,
    "吵闹": 115,
    "态度恶劣": 110,
    "不专业": 105,
    "敷衍": 100,
    "推诿": 95,
    "无响应": 90,
    "处理慢": 85,
    "问题多": 80,
    "bug多": 75,
    "不稳定": 70,
    "经常出错": 65,
    "无法使用": 60,
    "体验极差": 55,
    "强烈不推荐": 50,
    "千万别买": 45,
    "千万别去": 40
}

# 创建词云
wordcloud = WordCloud(
    width=1600,
    height=900,
    background_color='white',
    colormap='Reds',
    max_words=100,
    relative_scaling=0.5,
    min_font_size=10,
    max_font_size=150,
    prefer_horizontal=0.9,
    scale=2,
    font_path='/System/Library/Fonts/STHeiti Medium.ttc'
).generate_from_frequencies(negative_words)

# 创建图形
plt.figure(figsize=(20, 10))
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis('off')
plt.title('消极词云图', fontsize=24, pad=20, fontweight='bold')
plt.tight_layout(pad=0)

# 保存图片
plt.savefig('negative_wordcloud.png', dpi=300, bbox_inches='tight', facecolor='white')
print("词云图已保存为 'negative_wordcloud.png'")

# 显示图片
plt.show()
