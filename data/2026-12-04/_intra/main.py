import sys,json,yaml
sys.path.insert(0,'data/2026-12-04/_intra')
from px import run
h=yaml.safe_load(open('portfolio/my_holdings.yaml',encoding='utf-8'))['holdings']
codes=['2409','2412','5880']+[x['symbol'] for x in h if x.get('quantity')]
for k,v in run(codes).items():
    print(k,v,[x.get('stop_loss') for x in h if x['symbol']==k and x.get('quantity')])
d=json.load(open('data/2026-12-04/institutional_top50.json',encoding='utf-8'))
t=json.load(open('data/tracking/tracking_2026-12-04.json',encoding='utf-8'))
nr=t['not_recommended_reasons']
r=run([s['code'] for s in d['stocks'] if s['total']>0]+['^'] if False else [s['code'] for s in d['stocks'] if s['total']>0])
for s in sorted([s for s in d['stocks'] if s['total']>0],key=lambda x:x['avg_rank']):
    c=s['code'];v=r[c]
    print(c,s['name'],round(s['total']/1000),s['avg_rank'],v['price'],v['chg'],'5d',v['chg5'],'|',nr.get(c,''))
