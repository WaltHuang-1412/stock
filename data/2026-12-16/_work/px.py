import sys,json,urllib.request,time,datetime
sys.path.insert(0,'scripts')
import settlement_checker as sc
codes=sys.argv[1:]
for c in codes:
    q=None
    for suf in ('.TW','.TWO'):
        try:
            u=f'https://query1.finance.yahoo.com/v8/finance/chart/{c}{suf}?interval=1d&range=5d'
            d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=10))
            m=d['chart']['result'][0]['meta'];q=m;break
        except Exception: pass
    s=sc.get_close_series(c) or []
    prior=[x for x in s if str(x[0])<'2026-12-16']
    if not q: print(c,'NOQUOTE');continue
    p=q['regularMarketPrice']; t=datetime.datetime.fromtimestamp(q['regularMarketTime']).strftime('%m-%d %H:%M')
    pc=prior[-1][1]; p2=prior[-2][1]
    print(c,p,t,'vol',q.get('regularMarketVolume'),'hi',q.get('regularMarketDayHigh'),'lo',q.get('regularMarketDayLow'),'prev',prior[-1][0],pc,'chg %.2f%%'%((p/pc-1)*100),'2d %.2f%%'%((p/p2-1)*100))
