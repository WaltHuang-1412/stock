import json,re,glob,os
D='data/2026-12-31'
txt=open(f'{D}/_chip_pool.txt',encoding='utf-8').read()
def num(s):
    m=re.match(r'([+-]?[\d.]+)(K?)',(s or '').replace(',',''))
    return None if not m else float(m[1])*(1000 if m[2] else 1)
top={}
open_top=''
for l in open(f'{D}/_top.log',encoding='utf-8').read().split('法人賣超')[0].splitlines():
    c=[x.strip() for x in l.strip('|').split('|')]
    if len(c)>=10 and re.match(r'^[\d.]+$',c[0]) and re.match(r'^\d{4}$',c[3]) and '.' in c[2]:
        top.setdefault(c[3],dict(ar=float(c[2]),br=float(c[7].strip('%')),d5=float(c[9].strip('%+'))))
if os.path.exists('data/2026-12-30/institutional_top50.json'):
    top={s['code']:dict(ar=s['avg_rank'],br=round(s['buy_ratio'],1),d5=round(s['5day_change'],1)) for s in json.load(open('data/2026-12-30/institutional_top50.json',encoding='utf-8'))['stocks'] if s['total']>0}
rev={}
for f in glob.glob(f'{D}/_rv*/reversal_alerts.json'):
    for r in json.load(open(f,encoding='utf-8')): rev[r['stock_code']]=r
out={}
B=re.split(r'={10,}\n📊 (.+?)\((\w+)\) 籌碼分析',txt)
for i in range(1,len(B),3):
    n,c,b=B[i:i+3]
    def g(p):
        m=re.search(p,b); return m[1] if m else None
    rows=re.findall(r'(\d{4}/\d\d/\d\d)\s+(\S+)\s+(\S+)\s+(\S+)',b)
    o=dict(name=n,cum=num(g(r'累計淨買超（三大法人）:\s*(\S+)')),fcum=num(g(r'累計淨買超（外資）\s*:\s*(\S+)')),tcum=num(g(r'累計淨買超（投信）\s*:\s*(\S+)')),
     t5=num(g(r'近5天淨買超（三大法人）:\s*(\S+)')),f5=num(g(r'近5天淨買超（外資）\s*:\s*(\S+)')),tr5=num(g(r'近5天淨買超（投信）\s*:\s*(\S+)')),
     bs=f"{g(r'買超天數:\s*(\d+)')}/{g(r'賣超天數:\s*(\d+)')}",cons=g(r'真連續買超:\s*(\d+)'),mom=g(r'動能變化:\s*(\S+?)%'),last=rows[0][0] if rows else None,today=[num(x) for x in rows[0][1:]] if rows else None)
    o.update(top.get(c,{})); r=rev.get(c)
    if r: o['lvl']=r['level']; o['why']=r.get('alert_reason','')[:46]
    out[c]=o
json.dump(out,open(f'{D}/_pool_summary.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
print('top',len(top),'rev',len(rev))
f=lambda x: '-' if x is None else f'{x:.0f}'
for c,o in out.items(): print(c,o['name'],'|',o.get('ar','-'),o.get('br','-'),o.get('d5','-'),'|',*(map(f,o['today'] or [])),'|cum',f(o['cum']),f(o['fcum']),f(o['tcum']),'|5d',f(o['t5']),f(o['f5']),f(o['tr5']),'|',o['bs'],o['cons'],o['mom'],'|L',o.get('lvl'),o.get('why',''),'' if o['last']=='2026/12/29' else o['last'])
