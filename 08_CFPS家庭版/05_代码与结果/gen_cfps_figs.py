# -*- coding: utf-8 -*-
"""生成 CFPS 论文配图（期刊风格：SimHei/SimSun，无花哨背景，清晰坐标轴）。"""
import json, numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path

BASE=Path(r'C:\Users\17487\WorkBuddy\2026-11-24-11-08-03')
OUT=BASE/'output'/'cfps_paper'/'figs'
OUT.mkdir(parents=True,exist_ok=True)
R=json.load(open(BASE/'cfps_paper_results.json',encoding='utf-8'))

plt.rcParams['font.sans-serif']=['SimHei']
plt.rcParams['axes.unicode_minus']=False
plt.rcParams['font.size']=11
plt.rcParams['axes.linewidth']=1.0
BLUE='#2E5C8A'; RED='#B0413E'; GREY='#808080'

def style(ax):
    ax.spines['top'].set_visible(False); ax.spines['right'].set_visible(False)
    ax.grid(axis='y',linestyle='--',alpha=0.35,linewidth=0.7)
    ax.set_axisbelow(True)

def star(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''

# ============ 图1 基准：分维度 DID 系数 ============
fig,ax=plt.subplots(figsize=(7.2,4.2))
labels=['家庭总消费','发展型消费','生存型消费']
keys=['base_expense','base_dev_cons','base_surv_cons']
b=[R[k]['b'][0] for k in keys]; se=[R[k]['se'][0] for k in keys]
p=[R[k]['p'][0] for k in keys]
x=np.arange(len(labels))
cols=[BLUE,GREY,RED]
bars=ax.bar(x,b,width=0.5,color=cols,alpha=0.9,edgecolor='none')
ax.errorbar(x,b,yerr=[1.96*s for s in se],fmt='none',ecolor='black',capsize=5,elinewidth=1.2)
for xi,bi,si,pp in zip(x,b,se,p):
    ax.text(xi,bi+1.96*si+max(b)*0.03,f'{bi:,.0f}{star(pp)}',ha='center',fontsize=10)
ax.set_xticks(x); ax.set_xticklabels(labels)
ax.set_ylabel('DID 估计系数（元/年）')
ax.axhline(0,color='black',linewidth=0.8)
ax.set_title('图1  跨境电商综试区政策对家庭消费的基准效应',fontsize=12,pad=12)
style(ax)
fig.tight_layout(); fig.savefig(OUT/'图1_基准回归分维度.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# ============ 图2 平行趋势：事件研究 ============
KS=[-5,-4,-3,-2,0,1,2,3,4]
ev=R['event']
b=ev['b'][:len(KS)]; se=ev['se'][:len(KS)]; p=ev['p'][:len(KS)]
fig,ax=plt.subplots(figsize=(8,4.6))
ax.errorbar(KS,b,yerr=[1.96*s for s in se],fmt='o',color=BLUE,ecolor=BLUE,
            capsize=4,elinewidth=1.3,markersize=6)
ax.axhline(0,color='black',linewidth=0.9)
ax.axvline(-0.5,color=RED,linestyle='--',linewidth=1.2,alpha=0.8)
ax.text(-0.35,max(b)*0.92,'政策实施',color=RED,fontsize=10)
for k,bi,pp in zip(KS,b,p):
    if pp<0.1:
        ax.text(k,bi+(1.96*se[KS.index(k)] if bi>0 else -1.96*se[KS.index(k)])+
                (max(b)*0.04 if bi>0 else -max(b)*0.06),star(pp),ha='center',fontsize=10,color=RED)
ax.set_xticks(KS); ax.set_xticklabels([f'{k}' for k in KS])
ax.set_xlabel('相对政策生效年份（k，-1期为基准）')
ax.set_ylabel('估计系数（元/年）')
ax.set_title('图2  平行趋势检验：事件研究法（Y=家庭总消费）',fontsize=12,pad=12)
style(ax); ax.grid(axis='x',visible=False)
fig.tight_layout(); fig.savefig(OUT/'图2_平行趋势检验.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# ============ 图3 异质性：交互项系数 ============
het=R['het']
items=[('收入','家庭收入'),('教育','户主教育'),('城镇','城镇户籍'),('金融资产','金融资产')]
names=[]; bs=[]; ses=[]; ps=[]
for key,disp in items:
    r=het[key]; names.append(disp); bs.append(r['b'][1]); ses.append(r['se'][1]); ps.append(r['p'][1])
fig,ax=plt.subplots(figsize=(7.6,4.2))
x=np.arange(len(names))
bars=ax.bar(x,bs,width=0.5,color=BLUE,alpha=0.9)
ax.errorbar(x,bs,yerr=[1.96*s for s in ses],fmt='none',ecolor='black',capsize=5,elinewidth=1.2)
for xi,bi,si,pp in zip(x,bs,ses,ps):
    ax.text(xi,bi+1.96*si+max(bs)*0.03,f'{bi:,.0f}{star(pp)}',ha='center',fontsize=10)
ax.set_xticks(x); ax.set_xticklabels(names)
ax.set_ylabel('DID×分组变量 交互项系数（元）')
ax.axhline(0,color='black',linewidth=0.8)
ax.set_title('图4  异质性检验：政策效应的家庭特征差异（交互项模型）',fontsize=12,pad=12)
style(ax)
fig.tight_layout(); fig.savefig(OUT/'图4_异质性交互项.png',dpi=220,bbox_inches='tight'); plt.close(fig)

# ============ 图4 机制：两步法路径系数（DID系数衰减） ============
fig,axes=plt.subplots(1,2,figsize=(9.6,4.4))
base=R['base_expense']['b'][0]
for ax,(m,mlab) in zip(axes,[('finance_asset','金融资产'),('savings','储蓄存款')]):
    r1=R['mech1_'+m]; r2=R['mech2_'+m]
    did1=r1['b'][0]; did2=r2['b'][0]; med=r2['b'][1]
    ax.bar([0,1],[base,did2],width=0.5,color=[GREY,RED],alpha=0.9)
    ax.set_ylim(0, max(base,did2)*1.28)
    ax.text(0,base*1.02,f'{base:,.0f}{star(R["base_expense"]["p"][0])}',ha='center',fontsize=10,fontweight='bold')
    ax.text(1,did2*1.02,f'{did2:,.0f}{star(r2["p"][0])}',ha='center',fontsize=10,fontweight='bold')
    ax.set_xticks([0,1]); ax.set_xticklabels(['基准模型\nDID系数','加入中介后\nDID系数'])
    ax.set_ylabel('DID 系数（元/年）')
    ax.set_title(f'（{mlab}作为中介）',fontsize=11,pad=10)
    # 图内文本框标注第一步/第二步系数
    txt=f'第一步 DID→中介: {did1:,.0f}{star(r1["p"][0])}\n第二步 中介→消费: {med:.3f}{star(r2["p"][1])}'
    ax.text(0.5,0.96,txt,transform=ax.transAxes,ha='center',va='top',fontsize=9,
            bbox=dict(boxstyle='round,pad=0.35',fc='#F4F6F8',ec='#B0B8C0',alpha=0.95))
    style(ax)
fig.suptitle('图3  机制检验：缓解家庭流动性约束（金融渠道）',fontsize=13,y=1.02)
fig.tight_layout(); fig.savefig(OUT/'图3_机制检验.png',dpi=220,bbox_inches='tight'); plt.close(fig)

print('已生成4张图:', [p.name for p in sorted(OUT.glob('*.png'))])
