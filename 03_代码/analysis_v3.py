# -*- coding: utf-8 -*-
"""双向固定效应分析（FWL迭代去均值，等价 Stata xtreg fe i.year）
跨境电商政策(DID) × 融资约束(金融关键数据) → ESG"""
import pandas as pd
import numpy as np
from scipy import stats
import json

BASE = r"C:\Users\17487\WorkBuddy\2026-11-24-11-08-03"
d = pd.read_stata(rf"{BASE}\分析面板_政策_融资约束_ESG.dta")

CTRL = ["Size", "Lev", "TobinQ", "ROA", "Growth", "Board", "Indep", "Dual",
        "Top1", "SOE", "FirmAge", "INST", "Big4", "Cashflow"]
CTRL = [c for c in CTRL if c in d.columns]

def demean2(df, cols, firm="stkcd", year="year", tol=1e-9, maxiter=200):
    """双向固定效应去均值：交替投影，收敛到与哑变量OLS一致的解"""
    X = df[cols].astype(float).values.copy()
    f = df[firm].values; y = df[year].values
    # 用编码加速
    _, fi = np.unique(f, return_inverse=True)
    _, yi = np.unique(y, return_inverse=True)
    nf = fi.max() + 1; ny = yi.max() + 1
    for it in range(maxiter):
        old = X.copy()
        # 企业去均值
        cnt = np.bincount(fi, minlength=nf).astype(float)
        for j in range(X.shape[1]):
            sm = np.bincount(fi, weights=X[:, j], minlength=nf)
            X[:, j] -= (sm / cnt)[fi]
        # 年份去均值
        cnty = np.bincount(yi, minlength=ny).astype(float)
        for j in range(X.shape[1]):
            smy = np.bincount(yi, weights=X[:, j], minlength=ny)
            X[:, j] -= (smy / cnty)[yi]
        if np.max(np.abs(X - old)) < tol:
            break
    return X

def twfe(df, ycol, xvars, ctrls=CTRL):
    cols = [ycol] + list(xvars) + list(ctrls)
    cols = list(dict.fromkeys(cols))
    s = df[cols + ["stkcd", "year"]].dropna().copy()
    for c in cols:
        s[c] = pd.to_numeric(s[c], errors="coerce")
    s = s.dropna().reset_index(drop=True)
    N = len(s); G = s["stkcd"].nunique(); T = s["year"].nunique()
    D = demean2(s, cols)
    yv = D[:, 0]
    Xd = D[:, 1:]
    k = len(xvars)
    XtX_inv = np.linalg.pinv(Xd.T @ Xd)
    beta = XtX_inv @ (Xd.T @ yv)
    resid = yv - Xd @ beta
    # 聚类稳健标准误（企业层面）
    _, fi = np.unique(s["stkcd"].values, return_inverse=True)
    meat = np.zeros((Xd.shape[1], Xd.shape[1]))
    for g in range(fi.max() + 1):
        idx = (fi == g)
        score = Xd[idx].T @ resid[idx]
        meat += np.outer(score, score)
    corr = (G / (G - 1)) * ((N - 1) / (N - Xd.shape[1]))
    V = corr * (XtX_inv @ meat @ XtX_inv)
    se = np.sqrt(np.diag(V))[:k]
    b = beta[:k]
    t = b / se
    p = 2 * stats.t.sf(np.abs(t), df=G - 1)
    return b, se, t, p, N, G, T

def star(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""

def report(name, b, se, t, p, N, G, T, xnames):
    print(f"\n=== {name} ===  N={N} 企业={G} 年份={T}")
    for xm, bb, ss, tt, pp in zip(xnames, b, se, t, p):
        print(f"  {xm:<12} beta={bb:>9.4f}{star(pp):<3} se=({ss:.4f}) t={tt:>6.2f} p={pp:.4f}")

results = {}
print("########## 1. 基准回归 ##########")
for y in ["esg_score", "e_score", "s_score", "g_score"]:
    b, se, t, p, N, G, T = twfe(d, y, ["DID"])
    report(f"基准 Y={y}", b, se, t, p, N, G, T, ["DID"])
    results[f"base_{y}"] = dict(b=float(b[0]), se=float(se[0]), p=float(p[0]), N=N, G=G)

print("\n########## 2. 机制分析：融资约束（SA指数） ##########")
b1, se1, t1, p1, N1, G1, T1 = twfe(d, "SA", ["DID"])
report("第一步 DID→SA", b1, se1, t1, p1, N1, G1, T1, ["DID"])
b2, se2, t2, p2, N2, G2, T2 = twfe(d, "e_score", ["DID", "SA"])
report("第二步 DID+SA→e_score", b2, se2, t2, p2, N2, G2, T2, ["DID", "SA"])
results["mech1"] = dict(b=float(b1[0]), se=float(se1[0]), p=float(p1[0]))
results["mech2_DID"] = dict(b=float(b2[0]), se=float(se2[0]), p=float(p2[0]))
results["mech2_SA"] = dict(b=float(b2[1]), se=float(se2[1]), p=float(p2[1]))
for mc in ["KZ", "WW", "FC"]:
    bb, ss, tt, pp, NN, GG, TT = twfe(d, "e_score", ["DID", mc])
    report(f"机制稳健 +{mc}", bb, ss, tt, pp, NN, GG, TT, ["DID", mc])
    results[f"mech2_{mc}"] = dict(b=float(bb[1]), se=float(ss[1]), p=float(pp[1]))

print("\n########## 3. 异质性：按SA融资约束分组 ##########")
d = d.copy()
d["SA_abs"] = pd.to_numeric(d["SA_abs"], errors="coerce")
med = d["SA_abs"].median()
d["HighFC"] = (d["SA_abs"] > med).astype(int)
for grp, name in [(1, "高融资约束组"), (0, "低融资约束组")]:
    sub = d[d["HighFC"] == grp]
    bb, ss, tt, pp, NN, GG, TT = twfe(sub, "e_score", ["DID"])
    report(f"异质性 {name}", bb, ss, tt, pp, NN, GG, TT, ["DID"])
    results[f"het_{grp}"] = dict(b=float(bb[0]), se=float(ss[0]), p=float(pp[0]), N=NN)
d["DIDxHighFC"] = d["DID"] * d["HighFC"]
bb, ss, tt, pp, NN, GG, TT = twfe(d, "e_score", ["DID", "DIDxHighFC"])
report("异质性 交互项", bb, ss, tt, pp, NN, GG, TT, ["DID", "DIDxHighFC"])
results["het_inter"] = dict(b=float(bb[1]), se=float(ss[1]), p=float(pp[1]))

print("\n########## 4. 拓展：经济绩效 ##########")
for y in ["ROA", "Growth"]:
    bb, ss, tt, pp, NN, GG, TT = twfe(d, y, ["DID"])
    report(f"拓展 Y={y}", bb, ss, tt, pp, NN, GG, TT, ["DID"])
    results[f"ext_{y}"] = dict(b=float(bb[0]), se=float(ss[0]), p=float(pp[0]), N=NN)

with open(rf"{BASE}\analysis_v3_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("\n结果已保存 analysis_v3_results.json")
