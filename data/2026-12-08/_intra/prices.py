import sys, json, urllib.request, time, datetime as dt
sys.path.insert(0,'scripts')
import settlement_checker as sc
top=json.load(open('data/2026-12-07/institutional_top50.json',encoding='utf-8'))
def live(sym):
    for suf in ('.TW','.TWO'):
        try:
            u=f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}{suf}?range=1d&interval=1d'
            r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=10))
            m=r['chart']['result'][0]['meta']
            t=dt.datetime.fromtimestamp(m['regularMarketTime'])
            return m.get('regularMarketPrice'), t.strftime('%m-%d %H:%M')
        except Exception: pass
    return None,None
def row(sym):
    p,t=live(sym)
    s=sc.get_close_series(sym) or []
    prior=[x for x in s if str(x[0])[:10]<'2026-12-08']
    prev=prior[-1] if prior else None
    p2=prior[-2] if len(prior)>1 else None
    chg=(p/prev[1]-1)*100 if p and prev else None
    two=(p/p2[1]-1)*100 if p and p2 else None
    return dict(price=p,time=t,prev_date=str(prev[0])[:10] if prev else None,prev=prev[1] if prev else None,chg=chg,two=two)
out={}
base=['5880','1229','2501','2412','6770','2337','2313','3090','1301','4938','2330','8466']
print(type(top), list(top.keys()) if isinstance(top,dict) else top[0])
for k in base:
    out[k]=row(k); print(k,out[k])
t=row('^TWII') if False else None
u='https://query1.finance.yahoo.com/v8/finance/chart/%5ETWII?range=5d&interval=1d'
m=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=10))['chart']['result'][0]['meta']
print('TWII',m['regularMarketPrice'],dt.datetime.fromtimestamp(m['regularMarketTime']))
json.dump(out,open('data/2026-12-08/_intra/prices_base.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
