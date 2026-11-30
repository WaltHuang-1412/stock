import sys, yaml, json; sys.path.insert(0,'scripts')
import settlement_checker as sc
d=yaml.safe_load(open('portfolio/my_holdings.yaml',encoding='utf-8'))
print(d.get('strategy'))
for h in d.get('holdings',[]):
    if not h.get('quantity'): continue
    s=sc.get_close_series(h['symbol'])
    day,close=s[-1]
    sl=h.get('stop_loss'); cost=h.get('cost') or h.get('cost_price') or h.get('avg_cost')
    two=(close/s[-3][1]-1)*100; one=(close/s[-2][1]-1)*100
    print(h['symbol'],h['name'],h.get('quantity'),'cost',cost,str(day)[:10],close,'SL',sl,('HIT' if sl and close<sl else 'ok' if sl else '-'),
      'vsSL %.1f'%((close/sl-1)*100) if sl else '', 'pnl %.1f'%((close/cost-1)*100) if cost else '', '1d %.2f 2d %.2f'%(one,two))
for c,p in [('2610',21.6),('2412',166.0),('2880',44.2),('2603',254.0)]:
    s=sc.get_close_series(c); close=s[-1][1]
    print(c, close, 'ret %.2f 1d %.2f 2d %.2f'%((close/p-1)*100,(close/s[-2][1]-1)*100,(close/s[-3][1]-1)*100), 'basis',str(s[-3][0])[:10])
