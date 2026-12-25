import pandas as pd
import numpy as np
import ast, json

SRC = ".京东数码产品销售数据.xlsx"

print("=== READ ===")
df = pd.read_excel(SRC)
print("shape:", df.shape)
print("columns:", list(df.columns))
print()
print("=== DTYPES ===")
print(df.dtypes)
print()
print("=== HEAD (first 3 rows, all cols) ===")
with pd.option_context('display.max_colwidth', 120, 'display.width', 300):
    print(df.head(3).to_string())
print()
print("=== NULLS ===")
print(df.isnull().sum())

print()
print("=== 卖点 sample (raw) ===")
for v in df['卖点'].head(8).tolist():
    print(repr(v))
print()
print("=== 关键词 sample (raw) ===")
for v in df['关键词'].head(8).tolist():
    print(repr(v))

print()
print("=== price ranges ===")
for col in ['原始价格','销售价格']:
    s = pd.to_numeric(df[col], errors='coerce')
    print(col, "min", s.min(), "max", s.max(), "median", s.median(), "nulls", s.isnull().sum())
print()
print("=== 销量 / 评论数 ===")
for col in ['销量','评论数']:
    s = pd.to_numeric(df[col], errors='coerce')
    print(col, "min", s.min(), "max", s.max(), "sum", s.sum(), "median", s.median())
print()
print("=== 店铺名称 nunique ===")
print("shop nunique:", df['店铺名称'].nunique())
print(df['店铺名称'].value_counts().head(10))
