# -*- coding: utf-8 -*-
import pandas as pd, json, re
from collections import Counter

FP = ".抖音年轻人情绪数据.xlsx"
xls = pd.ExcelFile(FP)
print("SHEETS:", xls.sheet_names)
for sh in xls.sheet_names:
    df = pd.read_excel(FP, sheet_name=sh)
    print("\n==== SHEET:", sh, "shape:", df.shape)
    print("COLUMNS:", list(df.columns))
    print(df.head(3).to_string())
    break
