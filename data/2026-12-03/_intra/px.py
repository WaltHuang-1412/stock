import sys,json,time,urllib.request
sys.path.insert(0,'scripts')
import settlement_checker as sc
def q(sym):
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=5d'
    m=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=15))['chart']['result'][0]['meta']
    return m
def one(c):
    for s in ('.TW','.TWO'):
        try:
            m=q(c+s); return m
        except Exception: pass
def run(codes):
    out={}
    for c in codes:
        m=one(c); s=sc.get_close_series(c) or []
        s=[(str(d),v) for d,v in s if str(d).replace('-','')<'20261203']
        p=m and m.get('regularMarketPrice'); prev=s[-1][1] if s else None
        out[c]=dict(price=p,high=m and m.get('regularMarketDayHigh'),low=m and m.get('regularMarketDayLow'),
          t=m and time.strftime('%m-%d %H:%M',time.localtime(m.get('regularMarketTime',0))),
          prev=prev,prev_day=s[-1][0] if s else None,chg=round((p/prev-1)*100,2) if p and prev else None,
          chg5=round((p/s[-5][1]-1)*100,2) if p and len(s)>=5 else None,c2=s[-2][1] if len(s)>1 else None)
    return out
if __name__=='__main__':
    for k,v in run(sys.argv[1:]).items(): print(k,v)
