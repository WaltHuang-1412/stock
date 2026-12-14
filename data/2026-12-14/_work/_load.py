import sys,re,json,os
sys.path.insert(0,'scripts')
import settlement_checker as sc
D='data/2026-12-14'
txt=open(D+'/_chip.txt',encoding='utf-8').read()
blocks=re.split(r'📊 (\S+)\((\d{4})\) 籌碼分析',txt)
chip={}
for i in range(1,len(blocks),3):
    n,c,b=blocks[i],blocks[i+1],blocks[i+2]
    g=lambda p:(re.search(p,b) or [None,'?'])[1]
    chip[c]=dict(n=n,t10=g(r'累計淨買超（三大法人）: (\S+)'),f10=g(r'累計淨買超（外資）\s*: (\S+)'),bd=g(r'買超天數: (\d+)'),sd=g(r'賣超天數: (\d+)'),cons=g(r'真連續買超: (\d+)'),t5=g(r'近5天淨買超（三大法人）: (\S+)'),f5=g(r'近5天淨買超（外資）\s*: (\S+)'),mom=g(r'動能變化: (\S+)%'),d1=g(r'2026/12/11\s+(\S+)'),f1=g(r'2026/12/11\s+\S+\s+(\S+)'))
def m(f):
    p=f'{D}/{f}.json'
    if not os.path.exists(p): return {}
    j=json.load(open(p,encoding='utf-8'))
    if isinstance(j,dict): j=j.get('stocks') or j.get('results') or [dict(v,code=k) for k,v in j.items() if isinstance(v,dict)]
    return {x.get('code') or x.get('stock_code'):x for x in j}
top=json.load(open('data/2026-12-11/institutional_top50.json',encoding='utf-8'))['stocks']
tm={r['code']:r for r in top if r['total']>0}
prep=json.load(open(D+'/catalyst_preposition_scan.json',encoding='utf-8'))
A={}
for k,l in [('l3_stocks',3),('l2_stocks',2),('l1_stocks',1)]:
    for x in prep[k]: A[x.get('code') or x.get('stock_code') or x.get('symbol')]=l
pool=open(D+'/_cands.txt').read().split()
CACHE=D+'/_work/_px.json'
px=json.load(open(CACHE)) if os.path.exists(CACHE) else {}
for c in pool:
    if c not in px:
        s=sc.get_close_series(c)
        if s: px[c]=[[str(d),v] for d,v in s[-8:]]
json.dump(px,open(CACHE,'w'))
