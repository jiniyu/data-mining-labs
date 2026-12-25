import pandas as pd
import numpy as np
import ast, json
from collections import Counter

SRC = ".京东数码产品销售数据.xlsx"
df = pd.read_excel(SRC)
df.columns = [c.replace('（元）','').replace('（件）','').replace('（条）','') for c in df.columns]

print("total rows:", len(df))
print("unique 商品ID:", df['商品ID'].nunique())
print("unique 商品标题:", df['商品标题'].nunique())
print("unique 店铺名称:", df['店铺名称'].nunique())

# usable subset: has price AND sales
has_price = df['销售价格'].notna()
has_sp = df['卖点'].notna()
has_sales = df['销量'].notna()
print("\nhas 销售价格:", has_price.sum())
print("has 卖点:", has_sp.sum())
print("has 销量:", has_sales.sum())
print("has price & 卖点:", (has_price & has_sp).sum())
print("has price & 卖点 & 销量:", (has_price & has_sp & has_sales).sum())

# Show a row that has price
print("\n=== Sample rows WITH price & 卖点 ===")
sub = df[has_price & has_sp].head(5)
with pd.option_context('display.max_colwidth', 100, 'display.width', 250):
    print(sub[['商品标题','原始价格','销售价格','销量','评论数量','卖点']].to_string())

# Price distribution on usable subset
us = df[has_price & has_sp & has_sales].copy()
print("\n=== Usable subset size:", len(us))
print("price describe:")
print(us['销售价格'].describe())
print("sales describe:")
print(us['销量'].describe())

# Parse 卖点 tags and count frequencies
def parse_sp(x):
    if not isinstance(x, str): return []
    try:
        v = ast.literal_eval(x)
        if isinstance(v, list): return [str(t).strip() for t in v]
    except Exception:
        return [t.strip() for t in x.strip('[]').replace("'","").replace('"','').split(',')]
    return []

all_tags = []
for x in df.loc[has_sp,'卖点']:
    all_tags.extend(parse_sp(x))
print("\n=== Total tag occurrences:", len(all_tags))
print("Distinct tags:", len(set(all_tags)))
print("\n=== Top 80 most frequent tags ===")
for tag, cnt in Counter(all_tags).most_common(80):
    print(f"{cnt:5d}  {tag}")
