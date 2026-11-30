import json
p=json.load(open('data/predictions/predictions.json',encoding='utf-8'))
print({k:v for k,v in p.items() if not isinstance(v,(dict,list))})
for k in sorted(x for x in p if isinstance(p[x],dict) and 'predictions' in p[x])[-8:]:
    for r in p[k]['predictions']:
        print(k, r['symbol'], r.get('name'), r.get('recommend_price'), r.get('result'), r.get('settled_date'), r.get('settled_price'), r.get('return_pct'))
for s in ['2880','2603','2610','2412']:
    for k,v in p.items():
        if isinstance(v,dict) and 'predictions' in v:
            for r in v['predictions']:
                if r['symbol']==s and r.get('result')=='holding': print('HOLD',k,s,r.get('recommend_price'))
import glob
c=[]
for f in sorted(glob.glob('data/tracking/tracking_2026-*.json')):
    t=json.load(open(f,encoding='utf-8'))
    for r in t.get('removed_stocks',[]) or []:
        why=str(r.get('removal_reason','')); ret=r.get('return_pct')
        if ret is not None and isinstance(ret,(int,float)) and ret>0 and ('鐵律' in why or '出貨' in why or 'L4' in why):
            c.append((f[-15:-5], r.get('stock_code'), ret, r.get('result'), why[:50]))
for x in c[-12:]: print(x)
