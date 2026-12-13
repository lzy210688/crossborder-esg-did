# -*- coding: utf-8 -*-
"""生成 CFPS 论文期刊级三线表（Word + HTML），数据来自 cfps_paper_results.json。"""
import json
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE=Path(r'C:\Users\17487\WorkBuddy\2026-11-24-11-08-03')
OUT=BASE/'output'/'cfps_paper'
OUT.mkdir(parents=True,exist_ok=True)
R=json.load(open(BASE/'cfps_paper_results.json',encoding='utf-8'))

def star(p): return '***' if p<0.01 else '**' if p<0.05 else '*' if p<0.1 else ''
def fmt(b,se,p,dec=0):
    """系数+标准误两行。dec=0按元整数, dec=3按小数"""
    if dec==0: bs=f'{b:,.0f}'; ss=f'({se:,.0f})'
    else: bs=f'{b:.3f}'; ss=f'({se:.3f})'
    return bs+star(p), ss

# ============ Word ============
doc=Document()
sec=doc.sections[0]
sec.page_width=Cm(21.0); sec.page_height=Cm(29.7)
sec.top_margin=Cm(2.54); sec.bottom_margin=Cm(2.54)
sec.left_margin=Cm(2.8); sec.right_margin=Cm(2.8)

def set_font(run,name='宋体',size=10.5,bold=False):
    run.font.name=name; run.font.size=Pt(size); run.font.bold=bold
    run._element.rPr.rFonts.set(qn('w:eastAsia'),name)

def set_cell_border(cell,top=None,bottom=None):
    tcPr=cell._tc.get_or_add_tcPr()
    tcBorders=tcPr.find(qn('w:tcBorders'))
    if tcBorders is None:
        tcBorders=OxmlElement('w:tcBorders'); tcPr.append(tcBorders)
    for edge,val in (('top',top),('bottom',bottom)):
        if val is None: continue
        el=tcBorders.find(qn(f'w:{edge}'))
        if el is None: el=OxmlElement(f'w:{edge}'); tcBorders.append(el)
        el.set(qn('w:val'),'single'); el.set(qn('w:sz'),str(int(val*8)))
        el.set(qn('w:color'),'000000'); el.set(qn('w:space'),'0')

TABLES=[]  # (caption, headers, rows, note)  rows中每个cell是 str 或 (b,se,p,dec) 元组

# ---- 表1 基准回归 ----
h1=['变量','(1) 家庭总消费','(2) 发展型消费','(3) 生存型消费']
r1=[]
ks=['base_expense','base_dev_cons','base_surv_cons']
brow=['DID']; srow=['']
for k in ks:
    r=R[k]; a,s=fmt(r['b'][0],r['se'][0],r['p'][0]); brow.append(a); srow.append(s)
r1.append(brow); r1.append(srow)
r1.append(['控制变量','已控制','已控制','已控制'])
r1.append(['家庭固定效应','是','是','是'])
r1.append(['年份固定效应','是','是','是'])
r1.append(['观测值',f"{R['base_expense']['N']:,}",f"{R['base_dev_cons']['N']:,}",f"{R['base_surv_cons']['N']:,}"])
r1.append(['家庭数',f"{R['base_expense']['G']:,}",f"{R['base_dev_cons']['G']:,}",f"{R['base_surv_cons']['G']:,}"])
TABLES.append(('表1  基准回归结果',h1,r1,
    '注：DID 为家庭所在地级市获批跨境电商综合试验区的双重差分项。被解释变量均为金额（元/年）。括号内为家庭层面聚类稳健标准误。***、**、* 分别表示在 1%、5%、10% 水平上显著。'))

# ---- 表2 平行趋势（事件研究） ----
KS=[-5,-4,-3,-2,0,1,2,3,4]
ev=R['event']
h2=['变量','估计系数','聚类稳健标准误','p 值']
r2=[]
for i,k in enumerate(KS):
    lbl=('政策前 '+str(abs(k))+' 期' if k<0 else '政策当期' if k==0 else '政策后 '+str(k)+' 期')
    b=ev['b'][i]; se=ev['se'][i]; p=ev['p'][i]
    r2.append([f'k = {k}（{lbl}）',f'{b:,.0f}{star(p)}',f'({se:,.0f})',f'{p:.3f}'])
TABLES.append(('表2  平行趋势检验：事件研究结果（被解释变量=家庭总消费）',h2,r2,
    '注：以政策生效前 1 期（k = -1）为基准期，报告相对政策生效年份各期的估计系数。政策前各期系数绝对值较小，表明处理组与控制组在政策前具有相似趋势，平行趋势假设基本成立。括号内为家庭层面聚类稳健标准误。'))

# ---- 表3 机制：金融渠道 ----
h3=['变量','(1) 第一步：金融资产','(2) 第二步：家庭总消费','(3) 第一步：储蓄存款','(4) 第二步：家庭总消费']
r3=[]
r1a=R['mech1_finance_asset']; r2a=R['mech2_finance_asset']
r1b=R['mech1_savings']; r2b=R['mech2_savings']
d1a,s1a=fmt(r1a['b'][0],r1a['se'][0],r1a['p'][0]); d2a,s2a=fmt(r2a['b'][0],r2a['se'][0],r2a['p'][0]); ma,msa=fmt(r2a['b'][1],r2a['se'][1],r2a['p'][1],3)
d1b,s1b=fmt(r1b['b'][0],r1b['se'][0],r1b['p'][0]); d2b,s2b=fmt(r2b['b'][0],r2b['se'][0],r2b['p'][0]); mb,msb=fmt(r2b['b'][1],r2b['se'][1],r2b['p'][1],3)
r3.append(['DID',d1a,d2a,d1b,d2b]); r3.append(['',s1a,s2a,s1b,s2b])
r3.append(['机制变量','—',ma,'—',mb]); r3.append(['','—',msa,'—',msb])
r3.append(['控制变量','已控制','已控制','已控制','已控制'])
r3.append(['家庭/年份固定效应','是','是','是','是'])
r3.append(['观测值',f"{r1a['N']:,}",f"{r2a['N']:,}",f"{r1b['N']:,}",f"{r2b['N']:,}"])
TABLES.append(('表3  机制检验：缓解家庭流动性约束（金融渠道）',h3,r3,
    '注：采用两步法检验机制。第一步考察政策对中介变量（金融资产、储蓄存款）的影响；第二步将中介变量加入基准模型。第一步 DID 系数显著为正，表明政策增加了家庭金融资产与储蓄；第二步中介变量系数显著为正、DID 系数较基准下降，表明流动性约束缓解是政策促进消费的重要渠道。括号内为家庭层面聚类稳健标准误。'))

# ---- 表4 异质性：交互项 ----
het=R['het']
h4=['变量','(1) 家庭收入','(2) 户主教育','(3) 城镇户籍','(4) 金融资产']
r4=[]
keys=['收入','教育','城镇','金融资产']
baseb=['DID']+[fmt(het[k]['b'][0],het[k]['se'][0],het[k]['p'][0])[0] for k in keys]
bases=['']+[fmt(het[k]['b'][0],het[k]['se'][0],het[k]['p'][0])[1] for k in keys]
r4.append(baseb); r4.append(bases)
intb=['DID×分组变量']+[fmt(het[k]['b'][1],het[k]['se'][1],het[k]['p'][1])[0] for k in keys]
ints=['']+[fmt(het[k]['b'][1],het[k]['se'][1],het[k]['p'][1])[1] for k in keys]
r4.append(intb); r4.append(ints)
r4.append(['分组方式','中位数','中位数','二分变量','中位数'])
r4.append(['控制变量','已控制','已控制','已控制','已控制'])
r4.append(['家庭/年份固定效应','是','是','是','是'])
r4.append(['观测值']+[f"{het[k]['N']:,}" for k in keys])
TABLES.append(('表4  异质性检验：家庭特征差异（交互项模型）',h4,r4,
    '注：采用交互项模型检验异质性，DID×分组变量系数反映相对基准组（低收入、低教育、农村、低金融资产）的额外政策效应。四个交互项均显著为正，表明政策红利更多惠及收入较高、教育程度较高、城镇户籍及金融资产较多的家庭。括号内为家庭层面聚类稳健标准误。'))

# ---- 表5 稳健性 ----
h5=['变量','(1) 对数消费口径','(2) 加城市宏观控制','(3) 消费额1%缩尾']
r5=[]
rob=R['rob']
for lab,key,dec in [('DID','log',3),('DID','macro',0),('DID','winsor',0)]:
    pass
brow=['DID']; srow=['']; prow=['']
for key,dec in [('log',3),('macro',0),('winsor',0)]:
    r=rob[key]; a,s=fmt(r['b'][0],r['se'][0],r['p'][0],dec)
    brow.append(a); srow.append(s); prow.append(f"p={r['p'][0]:.3f}")
r5.append(brow); r5.append(srow); r5.append(prow)
r5.append(['控制变量','已控制','已控制+城市宏观','已控制'])
r5.append(['家庭/年份固定效应','是','是','是'])
r5.append(['观测值']+[f"{rob[k]['N']:,}" for k in ['log','macro','winsor']])
TABLES.append(('表5  稳健性检验',h5,r5,
    '注：列（1）以缩尾后消费额的对数为被解释变量，DID 系数为负且不显著，表明政策效应主要体现在消费的绝对金额而非增长率；列（2）进一步控制城市层面宏观经济变量（人均GDP、城镇化率、产业结构、金融发展水平），DID 系数不再显著，提示结果对城市层面宏观控制较敏感；列（3）对消费额做 1%/99% 缩尾后，DID 系数仍在 1% 水平显著为正。括号内为家庭层面聚类稳健标准误。'))

# ============ 写入 Word ============
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
set_font(p.add_run('跨境电商综合试验区政策与家庭消费'),'黑体',14,True)
p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
set_font(p.add_run('——基于 CFPS 家庭面板的双向固定效应分析（期刊三线表）'),'黑体',12,True)

def make_table(caption,headers,rows,note):
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before=Pt(10); p.paragraph_format.space_after=Pt(6)
    set_font(p.add_run(caption),'黑体',10.5,True)
    nc=len(headers); table=doc.add_table(rows=len(rows)+1,cols=nc)
    table.alignment=WD_TABLE_ALIGNMENT.CENTER
    borders=OxmlElement('w:tblBorders')
    for e in ('top','left','bottom','right','insideH','insideV'):
        el=OxmlElement(f'w:{e}'); el.set(qn('w:val'),'none'); el.set(qn('w:sz'),'0'); el.set(qn('w:color'),'000000'); borders.append(el)
    table._tbl.tblPr.append(borders)
    for j,hd in enumerate(headers):
        c=table.cell(0,j); c.text=''; pp=c.paragraphs[0]; pp.alignment=WD_ALIGN_PARAGRAPH.CENTER
        set_font(pp.add_run(hd),'黑体',9.5,True); set_cell_border(c,top=1.5,bottom=0.75)
    for i,row in enumerate(rows):
        last=(i==len(rows)-1)
        for j,val in enumerate(row):
            c=table.cell(i+1,j); c.text=''; pp=c.paragraphs[0]
            pp.alignment=WD_ALIGN_PARAGRAPH.LEFT if j==0 else WD_ALIGN_PARAGRAPH.CENTER
            set_font(pp.add_run(str(val)),'宋体',9.5,False)
            set_cell_border(c,bottom=1.5 if last else None)
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(3); p.paragraph_format.space_after=Pt(12)
    p.paragraph_format.line_spacing=1.3
    set_font(p.add_run(note),'宋体',9,False)

for cap,h,r,n in TABLES: make_table(cap,h,r,n)
docx_path=OUT/'跨境电商政策与家庭消费_CFPS_期刊三线表.docx'
doc.save(str(docx_path))
print('已生成:',docx_path.name)

# ============ 生成 HTML ============
def esc(s): return str(s).replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
html=['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
      '<title>CFPS 论文期刊三线表</title><style>',
      'body{font-family:"SimSun",serif;max-width:900px;margin:30px auto;padding:0 20px;color:#222;}',
      'h1{text-align:center;font-family:"SimHei";font-size:20px;} h2.sub{text-align:center;font-family:"SimHei";font-size:15px;color:#555;}',
      'table.caption{margin:26px 0 6px;text-align:center;font-family:"SimHei";font-size:14px;font-weight:bold;}',
      'table{border-collapse:collapse;width:100%;font-size:13px;margin-bottom:6px;}',
      'th{border-top:2px solid #000;border-bottom:1px solid #000;font-family:"SimHei";padding:6px 4px;text-align:center;}',
      'td{padding:4px;text-align:center;} td:first-child{text-align:left;}',
      'tr:last-child td{border-bottom:2px solid #000;}',
      '.note{font-size:12px;line-height:1.6;color:#444;margin-bottom:18px;}',
      '</style></head><body>',
      '<h1>跨境电商综合试验区政策与家庭消费</h1>',
      '<h2 class="sub">基于 CFPS 家庭面板的双向固定效应分析（期刊三线表）</h2>']
for cap,h,r,n in TABLES:
    html.append(f'<div class="caption">{esc(cap)}</div>')
    html.append('<table><thead><tr>'+''.join(f'<th>{esc(x)}</th>' for x in h)+'</tr></thead><tbody>')
    for row in r:
        html.append('<tr>'+''.join(f'<td>{esc(x)}</td>' for x in row)+'</tr>')
    html.append('</tbody></table>')
    html.append(f'<div class="note">{esc(n)}</div>')
html.append('</body></html>')
html_path=OUT/'CFPS三线表_期刊规范版.html'
html_path.write_text('\n'.join(html),encoding='utf-8')
print('已生成:',html_path.name)
print('表格数:',len(TABLES))
