# -*- coding: utf-8 -*-
"""CFPS 论文最终数据：跨境电商综试区政策 → 家庭消费
主口径 = 绝对消费额(expense, 元)；家庭FE + 年份FE；标准误聚类到家庭。
一次性产出论文所需全部结果 -> cfps_paper_results.json
"""
import pandas as pd, numpy as np, json
from scipy import stats

BASE = r'C:\Users\17487\WorkBuddy\2026-11-24-11-08-03'
d = pd.read_csv(BASE + r'\CFPS_跨境电商政策_DID面板.csv')

CTRL = ['age','age2','edu','health','gender','familysize','hukou','urban','lnincome']
CTRL = [c for c in CTRL if c in d.columns]

def demean2(df, cols, firm='fid10', year='year', tol=1e-9, maxiter=200):
    X = df[cols].astype(float).values.copy()
    f=df[firm].values; y=df[year].values
    _,fi=np.unique(f,return_inverse=True); _,yi=np.unique(y,return_inverse=True)
    nf=fi.max()+1; ny=yi.max()+1
    for it in range(maxiter):
        old=X.copy()
        cnt=np.bincount(fi,minlength=nf).astype(float)
        for j in range(X.shape[1]):
            sm=np.bincount(fi,weights=X[:,j],minlength=nf); X[:,j]-=(sm/cnt)[fi]
        cnty=np.bincount(yi,minlength=ny).astype(float)
        for j in range(X.shape[1]):
            smy=np.bincount(yi,weights=X[:,j],minlength=ny); X[:,j]-=(smy/cnty)[yi]
        if np.max(np.abs(X-old))<tol: break
    return X

def twfe(df, ycol, xvars, ctrls=CTRL, cluster='fid10'):
    cols=[ycol]+list(xvars)+list(ctrls); cols=list(dict.fromkeys(cols))
    s=df[cols+[cluster,'year']].dropna().copy()
    for c in cols: s[c]=pd.to_numeric(s[c],errors='coerce')
    s=s.dropna().reset_index(drop=True)
    N=len(s); G=s[cluster].nunique(); T=s['year'].nunique()
    D=demean2(s,cols,firm=cluster); yv=D[:,0]; Xd=D[:,1:]; k=len(xvars)
    XtX_inv=np.linalg.pinv(Xd.T@Xd); beta=XtX_inv@(Xd.T@yv)
    resid=yv-Xd@beta
    _,fi=np.unique(s[cluster].values,return_inverse=True)
    meat=np.zeros((Xd.shape[1],Xd.shape[1]))
    for g in range(fi.max()+1):
        idx=(fi==g); score=Xd[idx].T@resid[idx]; meat+=np.outer(score,score)
    corr=(G/(G-1))*((N-1)/(N-Xd.shape[1]))
    V=corr*(XtX_inv@meat@XtX_inv); se=np.sqrt(np.diag(V))
    b=beta; t=b/se; p=2*stats.t.sf(np.abs(t),df=G-1)
    return dict(b=[float(x) for x in b], se=[float(x) for x in se],
                t=[float(x) for x in t], p=[float(x) for x in p], N=int(N), G=int(G), T=int(T))

def s1(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def show(tag, r, names):
    print(f'\n[{tag}] N={r["N"]} 家庭={r["G"]}')
    for nm,b,se,p in zip(names,r['b'],r['se'],r['p']):
        print(f'   {nm:<18} {b:>12.3f}{s1(p):<3} ({se:>10.3f})  p={p:.4f}')

R={}
Y='expense'

# ========== 表1 基准回归 ==========
print('\n===== 表1 基准回归 =====')
for y,nm in [('expense','家庭总消费'),('dev_cons','发展型消费'),('surv_cons','生存型消费')]:
    r=twfe(d,y,['DID']); R['base_'+y]=r
    show('基准 '+nm,r,['DID'])

# ========== 表2 平行趋势(事件研究) ==========
print('\n===== 表2 平行趋势 =====')
d['effyear_num']=pd.to_numeric(d['effyear'],errors='coerce')
d['rel']=d['year']-d['effyear_num']
KS=[-5,-4,-3,-2,0,1,2,3,4]
for k in KS: d[f'D_rel_{k}']=((d['Treat']==1)&(d['rel']==k)).astype(int)
evt=[f'D_rel_{k}' for k in KS]
r=twfe(d,Y,evt); R['event']=r; show('事件研究(Y=expense)',r,evt)

# ========== 表3 机制分析：金融渠道 ==========
print('\n===== 表3 机制分析 =====')
for m,mlab in [('finance_asset','金融资产'),('savings','储蓄存款')]:
    d[m]=pd.to_numeric(d[m],errors='coerce')
    r1=twfe(d,m,['DID']); R['mech1_'+m]=r1
    show(f'第一步 DID→{mlab}',r1,['DID'])
    r2=twfe(d,Y,['DID',m]); R['mech2_'+m]=r2
    show(f'第二步 DID+{mlab}→消费',r2,['DID',m])

# ========== 表4 异质性：多维度探索（收入/金融资产/城乡/教育，交互项） ==========
print('\n===== 表4 异质性探索 =====')
het={}
# 连续交互：DID × 变量( standardize 便于解释)
for var,lab in [('lnincome','收入'),('edu','教育'),('urban','城镇'),('finance_asset','金融资产')]:
    dv=pd.to_numeric(d[var],errors='coerce')
    # 用是否高于中位数做分组(1=高)
    med=dv.median()
    g=(dv>med).astype(float); g[dv.isna()]=np.nan
    d['G_'+var]=g
    d['DIDx_'+var]=d['DID']*g
    r=twfe(d,Y,['DID','DIDx_'+var]); het[lab]=r
    show(f'交互 DID×{lab}(高中低)',r,['DID','DIDx_'+var])
    # 分组回归
    for gl,gname in [(1,'高'+lab),(0,'低'+lab)]:
        sub=d[g==gl]
        rg=twfe(sub,Y,['DID'])
        het[lab+'_'+gname]=rg
        show(f'  {gname}组',rg,['DID'])
R['het']=het

# ========== 表5 稳健性：对数口径 / 加城市宏观控制 / 缩尾 ==========
print('\n===== 表5 稳健性 =====')
rob={}
# 对数口径(缩尾后取对数)
def winsor(s,lo=.01,hi=.99):
    s=pd.to_numeric(s,errors='coerce'); return s.clip(s.quantile(lo),s.quantile(hi))
d['ln_exp']=np.log(winsor(d['expense'])+1)
rob['log']=twfe(d,'ln_exp',['DID']); show('对数消费口径',rob['log'],['DID'])
# 加城市宏观控制
macro=[c for c in ['人均GDP','城镇化水平','产业结构指数','金融发展水平'] if c in d.columns]
rob['macro']=twfe(d,Y,['DID'],ctrls=CTRL+macro); show('加城市宏观控制',rob['macro'],['DID'])
# 缩尾消费额
d['exp_w']=winsor(d['expense'])
rob['winsor']=twfe(d,'exp_w',['DID']); show('消费额1%缩尾',rob['winsor'],['DID'])
R['rob']=rob

with open(BASE+r'\cfps_paper_results.json','w',encoding='utf-8') as f:
    json.dump(R,f,ensure_ascii=False,indent=2)
print('\n===== 已保存 cfps_paper_results.json =====')
