import pandas as pd

# 读取CSV文件
df = pd.read_csv('hotel_review_data_mini.csv')

# 显示数据基本信息
print("数据基本信息：")
df.info()

# 显示数据前10行
print("\n数据前10行：")
print(df.head(10))

# 显示数据统计信息
print("\n数据统计信息：")
print(df.describe())