import re,json
t=open('data/2026-12-08/_intra/chip_B.txt',encoding='utf-8').read()
lv={}
r=json.load(open('data/2026-12-08/_intra/b/reversal_alerts.json',encoding='utf-8'))
items=r if isinstance(r,list) else r.get('alerts',r)
if isinstance(items,dict): items=[dict(v,code=k) for k,v in items.items() if isinstance(v,dict)]
for x in items:
    if isinstance(x,dict): lv[str(x.get('code') or x.get('stock_code') or x.get('symbol'))]=(x.get('level'),x.get('warning_level'))
P={x['code']:x for x in json.load(open('data/2026-12-08/_intra/prices_top.json',encoding='utf-8'))}
for b in re.split(r'🔍 查詢 ',t)[1:]:
    c=b.split()[0]
    def g(p):
        m=re.search(p,b); return m.group(1) if m else None
    tot=g(r'累計淨買超（三大法人）: ([+\-\d,]+)')
    f5=g(r'近5天淨買超（外資）\s*: ([+\-\d,]+)')
    p=P.get(c,{})
    print(c,p.get('name'),'chg',None if p.get('chg') is None else round(p['chg'],1),'10d',tot,'f5',f5,'連',g(r'真連續買超: (\d+)'),'賣天',g(r'賣超天數: (\d+)'),'動能',g(r'動能變化: ([+\-\d.]+)'),'rank',p.get('avg_rank'),'lv',lv.get(c))
