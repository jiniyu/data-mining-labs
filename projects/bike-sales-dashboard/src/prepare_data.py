# -*- coding: utf-8 -*-
"""聚合 Sales.csv，生成数据大屏所需的全部指标 JSON"""
import pandas as pd
import json
import os

import argparse

parser = argparse.ArgumentParser(description="聚合 Sales.csv，生成数据大屏所需的指标 JSON")
parser.add_argument("--data", default="data/Sales.csv", help="原始订单 CSV 路径（需自行获取）")
parser.add_argument("--out", default="examples/data.json", help="输出指标 JSON 路径")
args = parser.parse_args()
SRC, OUT = args.data, args.out
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)

df = pd.read_csv(SRC, encoding="gbk")

# ---------- 核心 KPI ----------
total_revenue = int(df["Revenue"].sum())
total_profit = int(df["Profit"].sum())
total_cost = int(df["Cost"].sum())
total_qty = int(df["Order_Quantity"].sum())
order_count = len(df)
profit_margin = round(total_profit / total_revenue * 100, 2) if total_revenue else 0
avg_order_value = round(total_revenue / order_count, 2)
years = sorted(df["Year"].unique().tolist())

kpi = {
    "totalRevenue": total_revenue,
    "totalProfit": total_profit,
    "totalCost": total_cost,
    "totalQty": total_qty,
    "orderCount": order_count,
    "profitMargin": profit_margin,
    "avgOrderValue": avg_order_value,
    "yearRange": f"{min(years)}-{max(years)}",
    "countryCount": int(df["Country"].nunique()),
    "productCount": int(df["Product"].nunique()),
}

# ---------- 年度趋势 ----------
yearly = df.groupby("Year").agg(
    revenue=("Revenue", "sum"), profit=("Profit", "sum"), qty=("Order_Quantity", "sum")
).reset_index().sort_values("Year")
yearly_data = {
    "years": [int(y) for y in yearly["Year"]],
    "revenue": [int(v) for v in yearly["revenue"]],
    "profit": [int(v) for v in yearly["profit"]],
    "qty": [int(v) for v in yearly["qty"]],
}

# ---------- 月度趋势（按月份聚合，跨年合并）----------
month_order = ["January", "February", "March", "April", "May", "June",
               "July", "August", "September", "October", "November", "December"]
month_cn = ["1月", "2月", "3月", "4月", "5月", "6月", "7月", "8月", "9月", "10月", "11月", "12月"]
monthly = df.groupby("Month").agg(revenue=("Revenue", "sum"), profit=("Profit", "sum")).reindex(month_order)
monthly_data = {
    "months": month_cn,
    "revenue": [int(v) for v in monthly["revenue"]],
    "profit": [int(v) for v in monthly["profit"]],
}

# ---------- 产品类别占比 ----------
cat = df.groupby("Product_Category").agg(revenue=("Revenue", "sum"), profit=("Profit", "sum")).sort_values("revenue", ascending=False)
cat_data = [{"name": str(k), "value": int(r["revenue"]), "profit": int(r["profit"])} for k, r in cat.iterrows()]

# ---------- 子类别营收 Top ----------
sub = df.groupby("Sub_Category").agg(revenue=("Revenue", "sum"), profit=("Profit", "sum")).sort_values("revenue", ascending=False)
sub_data = [{"name": str(k), "value": int(r["revenue"])} for k, r in sub.iterrows()]

# ---------- 国家营收排行 ----------
country = df.groupby("Country").agg(revenue=("Revenue", "sum"), profit=("Profit", "sum"), qty=("Order_Quantity", "sum")).sort_values("revenue", ascending=False)
country_data = [{"name": str(k), "value": int(r["revenue"]), "profit": int(r["profit"])} for k, r in country.iterrows()]

# ---------- 年龄段分布 ----------
age = df.groupby("Age_Group").agg(revenue=("Revenue", "sum"), qty=("Order_Quantity", "sum")).sort_values("revenue", ascending=False)
age_data = [{"name": str(k), "value": int(r["revenue"])} for k, r in age.iterrows()]

# ---------- 性别分布 ----------
gender = df.groupby("Customer_Gender").agg(revenue=("Revenue", "sum"), qty=("Order_Quantity", "sum")).sort_values("revenue", ascending=False)
gender_data = [{"name": ("男" if str(k) == "M" else "女"), "value": int(r["revenue"])} for k, r in gender.iterrows()]

# ---------- 产品 Top10 ----------
prod = df.groupby("Product").agg(revenue=("Revenue", "sum"), qty=("Order_Quantity", "sum")).sort_values("revenue", ascending=False).head(10)
prod_data = [{"name": str(k), "value": int(r["revenue"])} for k, r in prod.iterrows()]

# ---------- 国家-类别 交叉（堆叠）----------
pivot = df.pivot_table(index="Country", columns="Product_Category", values="Revenue", aggfunc="sum", fill_value=0)
pivot = pivot.sort_values(by=pivot.sum(axis=1).name if False else pivot.columns[0], ascending=False)
# 按总营收排序
pivot["_total"] = pivot.sum(axis=1)
pivot = pivot.sort_values("_total", ascending=False).drop(columns="_total")
stack_countries = [str(x) for x in pivot.index]
stack_series = [{"name": str(c), "data": [int(v) for v in pivot[c]]} for c in pivot.columns]

# ---------- 各年各季度趋势 ----------
df["_q"] = df["Month"].map({m: i // 3 + 1 for i, m in enumerate(month_order)})
quarter = df.groupby(["Year", "_q"])["Revenue"].sum().reset_index().sort_values(["Year", "_q"])
quarter_labels = [f"{int(y)}Q{int(q)}" for y, q in zip(quarter["Year"], quarter["_q"])]
quarter_data = {"labels": quarter_labels, "revenue": [int(v) for v in quarter["Revenue"]]}

result = {
    "kpi": kpi,
    "yearly": yearly_data,
    "monthly": monthly_data,
    "quarter": quarter_data,
    "category": cat_data,
    "subCategory": sub_data,
    "country": country_data,
    "ageGroup": age_data,
    "gender": gender_data,
    "productTop": prod_data,
    "stack": {"countries": stack_countries, "series": stack_series},
}

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, separators=(",", ":"))

print("KPI:", json.dumps(kpi, ensure_ascii=False))
print("年度:", yearly_data)
print("类别:", cat_data)
print("国家:", country_data)
print("年龄:", age_data)
print("性别:", gender_data)
print("子类别Top5:", sub_data[:5])
print("产品Top5:", prod_data[:5])
print("堆叠国家:", stack_countries)
print("JSON大小:", os.path.getsize(OUT), "bytes ->", OUT)
