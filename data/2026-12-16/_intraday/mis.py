import json,sys,requests,datetime
sys.path.insert(0,'scripts')
import settlement_checker as sc
codes='2501 2412 3045 2382 3044 3023 3661 9933 4904 6770 2337 2313 3090 1301 4938 2330 2630'.split()
ch='|'.join(f'{m}_{c}.tw' for c in codes for m in ('tse','otc'))+'|tse_t00.tw'
js=requests.get('https://mis.twse.com.tw/stock/api/getStockInfo.jsp',params={'ex_ch':ch,'json':1,'delay':0},headers={'User-Agent':'Mozilla/5.0','Referer':'https://mis.twse.com.tw/'},timeout=20).json()
out={}
lv=lambda m,k:next((float(x) for x in (m.get(k) or '').split('_') if x not in ('','-') and float(x)>0),None)
for m in [x for x in js['msgArray'] if x.get('y') not in (None,'','-')]:
    p=lv(m,'z') or lv(m,'b') or lv(m,'a')
    s=sc.get_close_series(m['c']) if m['c']!='t00' else None
    prev=[x for x in (s or []) if str(x[0])[:10]<'2026-12-16']
    out[m['c']]=dict(price=p,y=float(m.get('y') or 0),open=lv(m,'o'),high=lv(m,'h'),low=lv(m,'l'),vol=m.get('v'),time=m.get('t'),prev=[(str(a)[:10],b) for a,b in prev[-3:]])
    o=out[m['c']]
    print(m['c'],m.get('n'),p,m.get('t'),'昨收',o['y'],'日%+.2f%%'%((p/(o['y'] or p)-1)*100),'開高低',o['open'],o['high'],o['low'],'前3收',o['prev'],('2日%+.2f%%'%((p/o['prev'][-2][1]-1)*100)) if len(o['prev'])>1 else '')
json.dump(out,open('data/2026-12-16/_intraday/mis.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
