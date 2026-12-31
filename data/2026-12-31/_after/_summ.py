import json,re,sys
O='data/2026-12-31/_after'
txt=''.join(open(f'{O}/_chip_{x}.txt',encoding='utf-8').read() for x in('hold','p0','p1','p2','p3'))
def num(s):
    m=re.match(r'([+-]?[\d.]+)(K?)',(s or '').replace(',',''))
    return None if not m else float(m[1])*(1000 if m[2] else 1)
top={s['code']:s for s in json.load(open('data/2026-12-31/institutional_top50.json',encoding='utf-8'))['stocks'] if s['total']>0}
rev={}
for d in('rev_hold','rev_p0','rev_p1','rev_p2','rev_p3'):
    for r in json.load(open(f'{O}/{d}/reversal_alerts.json',encoding='utf-8')): rev[r['stock_code']]=r
t86=json.load(open('data/cache/twse_t86_20261231.json',encoding='utf-8'))
out={}
B=re.split(r'={10,}\n📊 (.+?)\((\w+)\) 籌碼分析',txt)
for i in range(1,len(B),3):
    n,c,b=B[i:i+3]
    def g(p):
        m=re.search(p,b); return m[1] if m else None
    rows=re.findall(r'(\d{4}/\d\d/\d\d)\s+(\S+)\s+(\S+)\s+(\S+)',b)
    o=dict(name=n,cum=num(g(r'累計淨買超（三大法人）:\s*(\S+)')),t5=num(g(r'近5天淨買超（三大法人）:\s*(\S+)')),f5=num(g(r'近5天淨買超（外資）\s*:\s*(\S+)')),tr5=num(g(r'近5天淨買超（投信）\s*:\s*(\S+)')),bs=f"{g(r'買超天數:\s*(\d+)')}/{g(r'賣超天數:\s*(\d+)')}",cons=g(r'真連續買超:\s*(\d+)'),mom=g(r'動能變化:\s*(\S+?)%'),last=rows[0][0])
    s=top.get(c)
    if s: o.update(ar=s['avg_rank'],br=round(s['buy_ratio'],1),d5=round(s['5day_change'],1))
    r=rev.get(c,{}); o.update(lvl=r.get('level'),why=r.get('alert_reason','')[:60]); out[c]=o
    x=t86.get(c) or t86.get('data',{}).get(c); o['t']=[x[k] for k in('foreign','trust','total')] if x else None
    print(c,n,'|',o.get('ar'),o.get('br'),o.get('d5'),'|',o['t'],'|cum',o['cum'],'|5d',o['t5'],o['f5'],o['tr5'],'|',o['bs'],o['cons'],o['mom'],'|L',o['lvl'],o['why'],'' if o['last']=='2026/12/31' else o['last'])
json.dump(out,open(f'{O}/_pool_summary.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
