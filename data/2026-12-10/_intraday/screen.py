import sys,json,yaml,datetime,urllib.request
sys.path.insert(0,'scripts')
import settlement_checker as sc
from concurrent.futures import ThreadPoolExecutor
def q(code):
    for suf in ('.TW','.TWO'):
        try:
            u=f'https://query1.finance.yahoo.com/v8/finance/chart/{code}{suf}?range=5d&interval=1d' if code!='^TWII' else 'https://query1.finance.yahoo.com/v8/finance/chart/%5ETWII?range=5d&interval=1d'
            m=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=15))['chart']['result'][0]['meta']
            return m['regularMarketPrice'], datetime.datetime.fromtimestamp(m['regularMarketTime']).strftime('%m-%d %H:%M')
        except Exception: pass
    return None,None
def prev(code):
    s=sc.get_close_series(code) or []
    return [(str(d),c) for d,c in s if str(d)<'2026-12-10'][-3:]
d=json.load(open('data/2026-12-09/institutional_top50.json',encoding='utf-8'))
print(d.keys() if isinstance(d,dict) else type(d), d.get('date'))
lst=next(v for k,v in d.items() if isinstance(v,list) and v)
print(list(lst[0].keys()))
print('TAIEX',q('^TWII'))
h=yaml.safe_load(open('portfolio/my_holdings.yaml',encoding='utf-8'))['holdings']
print('== 追蹤/持倉')
stops={str(x['symbol']):x.get('stop_loss') for x in h if x.get('quantity')}
for c in ['5880','1229','2501','2412','9933','1808','3045','2382']+list(stops):
    p,t=q(c); s=prev(c)
    two=(p/s[-2][1]-1)*100 if p and len(s)>1 else None
    print(c,p,t,'prev',s[-2:],'1d %.2f'%((p/s[-1][1]-1)*100),'2d %.2f'%two,'stop',stops.get(c))
print('== TOP50 買超')
track={'5880','1229','2501','2412','9933','1808','3045','2382'}
buy=[x for x in lst if x.get('total',0)>0]
def run(x):
    c=str(x.get('code') or x.get('stock_code'))
    p,t=q(c); s=prev(c)
    return c,x,p,t,((p/s[-1][1]-1)*100 if p and s else None)
with ThreadPoolExecutor(4) as ex:
    for c,x,p,t,chg in ex.map(run,buy):
        ok=(x['total']>5000 or x.get('avg_rank',99)<=30) and chg is not None and chg<3 and c not in track
        print(c,x.get('name'),x['total'],x.get('avg_rank'),p,None if chg is None else round(chg,2),'CAND' if ok else '')
