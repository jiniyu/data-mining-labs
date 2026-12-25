import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# 设置中文字体
sns.set_style("whitegrid")
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

# 读取CSV文件
df = pd.read_csv('hotel_review_data_mini.csv')

print("="*60)
print("酒店评论数据分析报告")
print("="*60)

# 1. 基本信息
print("\n1. 数据基本信息：")
df.info()

# 2. 缺失值分析
print("\n2. 缺失值统计：")
missing_data = df.isnull().sum()
missing_percentage = (missing_data / len(df)) * 100
missing_df = pd.DataFrame({'缺失数量': missing_data, '缺失百分比': missing_percentage})
print(missing_df.sort_values(by='缺失百分比', ascending=False))

# 3. 重复值分析
print("\n3. 重复值统计：")
# 检查整个数据集的重复行
total_duplicates = df.duplicated().sum()
print(f"整个数据集的重复行数量: {total_duplicates}")
# 检查特定字段的重复值
user_duplicates = df['userid'].duplicated().sum()
hotel_duplicates = df['hotel_id'].duplicated().sum()
print(f"userid重复值数量: {user_duplicates}")
print(f"hotel_id重复值数量: {hotel_duplicates}")

# 4. 数值字段分布分析
print("\n4. 数值字段分布分析：")
numeric_columns = ['overall', 'value', 'rooms', 'location', 'cleanliness', 'service', 'sleep_quality', 'hotel_class']
print("\n描述性统计：")
print(df[numeric_columns].describe())

# 5. 分类字段分析
print("\n5. 分类字段分析：")
# 地区分布
hotel_region_counts = df['hotel_region'].value_counts()
print("\n各地区酒店数量：")
print(hotel_region_counts)

# 酒店等级分布
hotel_class_counts = df['hotel_class'].value_counts().sort_index()
print("\n各等级酒店数量：")
print(hotel_class_counts)

# 6. 异常值检测（使用箱线图）
print("\n6. 异常值检测：")
plt.figure(figsize=(15, 10))
for i, col in enumerate(numeric_columns, 1):
    plt.subplot(3, 3, i)
    sns.boxplot(data=df, y=col)
    plt.title(f'{col} 箱线图')
plt.tight_layout()
plt.savefig('numeric_fields_boxplot.png', dpi=300, bbox_inches='tight')
print("箱线图已保存为 numeric_fields_boxplot.png")

# 7. 各地区酒店数量可视化
plt.figure(figsize=(12, 6))
hotel_region_counts.plot(kind='bar')
plt.title('各地区酒店数量分布')
plt.xlabel('地区')
plt.ylabel('酒店数量')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('hotel_region_distribution.png', dpi=300, bbox_inches='tight')
print("地区分布柱状图已保存为 hotel_region_distribution.png")

# 8. 评分分布可视化
plt.figure(figsize=(15, 10))
for i, col in enumerate(['overall', 'value', 'rooms', 'location', 'cleanliness', 'service', 'sleep_quality'], 1):
    plt.subplot(3, 3, i)
    sns.histplot(df[col], bins=5, kde=True)
    plt.title(f'{col} 评分分布')
plt.tight_layout()
plt.savefig('rating_distributions.png', dpi=300, bbox_inches='tight')
print("评分分布直方图已保存为 rating_distributions.png")

print("\n" + "="*60)
print("数据分析完成！")
print("="*60)