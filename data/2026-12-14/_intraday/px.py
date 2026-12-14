import sys,json,datetime
sys.path.insert(0,'scripts')
import settlement_checker as sc
from yahoo_finance_api import _fetch_chart
out={}
for c in sys.argv[1:]:
    try:
        d=_fetch_chart(c,'1d','1d')
        if isinstance(d,dict) and 'chart' in d: d=d['chart']['result'][0]
        m=d['meta']
        s=sc.get_close_series(c) or []
        prev=[x for x in s if str(x[0])[:10]<'2026-12-14']
        p=m.get('regularMarketPrice'); t=datetime.datetime.fromtimestamp(m.get('regularMarketTime',0)).strftime('%m-%d %H:%M')
        pc=prev[-1][1] if prev else None
        out[c]=dict(price=p,time=t,prev=pc,prev_date=str(prev[-1][0])[:10] if prev else None,prev2=prev[-2][1] if len(prev)>1 else None,
            high=m.get('regularMarketDayHigh'),low=m.get('regularMarketDayLow'),vol=m.get('regularMarketVolume'))
        o=out[c]
        print(c,p,t,'前收',pc,o['prev_date'],'日%+.2f%%'%((p/pc-1)*100),'2日%+.2f%%'%((p/o['prev2']-1)*100),'高低',o['high'],o['low'],'量',o['vol'])
    except Exception as e: print(c,'ERR',repr(e))
json.dump(out,open('data/2026-12-14/_intraday/px.json','a' if False else 'w',encoding='utf-8'),ensure_ascii=False,indent=1)
