import json
exec(open('data/2026-12-08/_intra/prices.py',encoding='utf-8').read().split("out={}")[0])
buys=[s for s in top['stocks'] if s.get('total',0)>0]
print(top['date'], top.get('query_date'), len(buys), buys[0])
buys.sort(key=lambda s:s.get('avg_rank',999))
track={'5880','1229','2501','2412'}
res=[]
for i,s in enumerate(buys):
    code=s.get('code') or s.get('stock_code') or s.get('symbol')
    if code in track: continue
    if not (i<30 or s.get('total',0)>5000): continue
    r=row(code); r.update(code=code,name=s.get('name'),avg_rank=s.get('avg_rank'),total=s.get('total'))
    res.append(r)
    print(code,s.get('name'),s.get('avg_rank'),s.get('total'),r['price'],None if r['chg'] is None else round(r['chg'],2))
json.dump(res,open('data/2026-12-08/_intra/prices_top.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
