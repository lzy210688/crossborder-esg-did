# -*- coding: utf-8 -*-
"""构建面板：以已清洗的政策+ESG面板为基础，合并融资约束指数(金融关键数据)"""
import pandas as pd

BASE = r"C:\Users\17487\WorkBuddy\2026-11-24-11-08-03"
FIN = r"C:\Users\17487\WorkBuddy\金融大数据"

# 基础面板：政策变量 + ESG + 控制变量，DID已是数值
base = pd.read_stata(rf"{BASE}\DID分析_完整面板.dta")
print("基础面板:", base.shape, "| DID nonnull:", int(base["DID"].notna().sum()))

# 融资约束指数(金融关键数据)
fc = pd.read_excel(rf"{FIN}\融资约束指数与控制变量_合并数据.xlsx")
fcc = ["stkcd", "year", "SA指数", "WW指数", "KZ指数", "FC指数", "SA指数_abs"]
fc = fc[fcc].copy()
for df in (base, fc):
    df["stkcd"] = pd.to_numeric(df["stkcd"], errors="coerce")
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df.dropna(subset=["stkcd", "year"], inplace=True)
    df["stkcd"] = df["stkcd"].astype("int64")
    df["year"] = df["year"].astype("int64")
fc = fc.drop_duplicates(["stkcd", "year"])

m = base.merge(fc, on=["stkcd", "year"], how="left")
m = m.rename(columns={"SA指数": "SA", "WW指数": "WW", "KZ指数": "KZ",
                      "FC指数": "FC", "SA指数_abs": "SA_abs"})
print("合并后:", m.shape)
print("融资约束匹配率:", round(m["SA"].notna().mean()*100, 1), "%")

core = ["DID", "esg_score", "e_score", "SA"]
mm = m.dropna(subset=core).copy()
print("核心样本:", mm.shape, "| 企业:", mm["stkcd"].nunique(),
      "| 年份:", int(mm["year"].min()), "-", int(mm["year"].max()))
print("DID均值:", round(mm["DID"].mean(), 4), "| SA均值:", round(mm["SA"].mean(), 4))

OUT = rf"{BASE}\分析面板_政策_融资约束_ESG.dta"
mm.to_stata(OUT, write_index=False, version=117)
print("已保存:", OUT)
