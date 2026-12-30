# 日K 開高低收量（只留 09:00 的列，避免 Yahoo 盤中附加列）
import sys,datetime; sys.path.insert(0,'scripts')
from yahoo_finance_api import _fetch_chart
for c in sys.argv[1:]:
    r=_fetch_chart(c,range_str='1mo')
    if not r: print(c,'查無'); continue
    q=r['indicators']['quote'][0]
    rows=[(datetime.datetime.fromtimestamp(t),q['open'][i],q['high'][i],q['low'][i],q['close'][i],q['volume'][i]) for i,t in enumerate(r['timestamp'])]
    rows=[x for x in rows if x[0].strftime('%H%M%S')=='090000' and x[4]]
    a,b,p=rows[-1],rows[-2],rows[-3]
    print(c,a[0].date(),'O%.2f H%.2f L%.2f C%.2f'%a[1:5],'1d %+.2f%%'%((a[4]/b[4]-1)*100),'2d %+.2f%%'%((a[4]/p[4]-1)*100),'vol',[int(x[5]/1000) for x in rows[-6:]],'px',[round(x[4],2) for x in rows[-7:]])
