import json,sys
sys.path.insert(0,'scripts')
import settlement_checker as sc
A='data/2026-12-09/_after'
c=json.load(open(A+'/chip_pool.json',encoding='utf-8'))
r={x['stock_code']:x for x in json.load(open(A+'/pool/reversal_alerts.json',encoding='utf-8'))}
t=json.load(open(A+'/institutional_top50_after.json',encoding='utf-8'))
top={s['code']:s for s in t['stocks'] if s['total']>0}
k=next(iter(c.values()))
print([x for x in k if x!='history'])
ok=[]
for code,v in c.items():
    h=v['history']
    f5=sum(x['foreign'] for x in h[:5]); cum=sum(x['total'] for x in h)
    prev=sum(x['total'] for x in h[5:10])/5; cur=sum(x['total'] for x in h[:5])/5
    mom=(cur-prev)/abs(prev)*100 if prev else 500
    streak=0
    for x in h:
        if x['total']>0: streak+=1
        else: break
    sells=sum(x['total']<0 for x in h)
    lv=r.get(code,{}).get('level')
    s=sc.get_close_series(code)
    ch5=(s[-1][1]/s[-6][1]-1)*100 if s and len(s)>6 else None
    reason=r.get(code,{}).get('alert_reason','')
    if lv==0 or (lv is None and code not in r):
        if f5>=0 and mom<=100 and ch5 is not None and ch5<=10 and cum>0 and code not in ('2313','5880'):
            ok.append(code)
            print(f"OK {code} {v['stock_name']} close={s[-1][1]} ({s[-1][0]}) ch5={ch5:.1f} f5={f5} cum={cum} mom={mom:.0f} streak={streak} sells={sells} today={h[0]['total']} top={'avg%.1f ratio%.1f'%(top[code]['avg_rank'],top[code]['buy_ratio']) if code in top else '-'} lv={lv} {reason[:30]}")
from collections import Counter
print(Counter(x.get('level') for x in r.values()), len(r), len(c))
print(ok); open(A+'/ok.txt','w').write(' '.join(ok))
