import sys,json
sys.path.insert(0,'data/2026-12-03/_intra')
from px import run
d=json.load(open('data/2026-12-03/institutional_top50.json',encoding='utf-8'))
t=json.load(open('data/tracking/tracking_2026-12-03.json',encoding='utf-8'))
nr=t['not_recommended_reasons']
buy=[s for s in d['stocks'] if s['total']>0]
r=run([s['code'] for s in buy]+['5880'])
print('5880',r['5880'])
for s in sorted(buy,key=lambda x:x['avg_rank']):
    c=s['code'];v=r[c]
    flag='CAND' if v['chg'] is not None and v['chg']<3 and (s['total']>5e6 or s['avg_rank']<=30) else ''
    print(c,s['name'],round(s['total']/1000),s['avg_rank'],v['price'],v['chg'],'5d',v['chg5'],flag,'|',nr.get(c,''))
