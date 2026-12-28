import json
D='data/2026-12-28/'
p=json.load(open(D+'_intraday/px_top50.json',encoding='utf-8'));S=json.load(open(D+'_pool_summary.json',encoding='utf-8'))
T=[x for x in json.load(open(D+'institutional_top50.json',encoding='utf-8'))['stocks'] if x['total']>0]
print('code name avgrank tot | price chg 5dprev 2d | cum t5 f5 cons mom lvl')
for x in T:
    c=x['code'];q=p[c] or {};s=S.get(c,{})
    print(c,x['name'],x['avg_rank'],round(x['total']),'|',q.get('price'),q.get('chg_pct'),q.get('d5_prev'),q.get('two_day_pct'),'|',s.get('cum'),s.get('t5'),s.get('f5'),s.get('cons'),s.get('mom'),'L',s.get('lvl'),(s.get('why') or '')[:22])
