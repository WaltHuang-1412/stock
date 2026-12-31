# 執行期包裝：MIS 每批只試一次(2 執行緒)，缺的用 Yahoo regularMarketPrice 補；不改 scripts/
import sys,requests,datetime
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'scripts')
import intraday_institutional_detector as d
def mis(b):
    ch='|'.join(f'{m}_{c}.tw' for c in b for m in ('tse','otc'))
    try: js=requests.get('https://mis.twse.com.tw/stock/api/getStockInfo.jsp',params={'ex_ch':ch,'json':1,'delay':0},headers={'User-Agent':'Mozilla/5.0','Referer':'https://mis.twse.com.tw/'},timeout=12).json()
    except Exception as e: print('MIS fail',type(e).__name__); return []
    return [q for q in map(d.parse_quote,js.get('msgArray') or []) if q]
def yh(c):
    for s in ('.TW','.TWO'):
        try:
            r=requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{c}{s}',params={'interval':'1d','range':'10d'},headers={'User-Agent':'Mozilla/5.0'},timeout=10).json()['chart']['result'][0]
            m=r['meta'];p=m['regularMarketPrice'];D=datetime.datetime.fromtimestamp
            if D(m['regularMarketTime']).strftime('%Y-%m-%d')!='2026-12-31': continue
            y=[x for t,x in zip(r['timestamp'],r['indicators']['quote'][0]['close']) if x and D(t).strftime('%Y-%m-%d')<'2026-12-31' and D(t).strftime('%H:%M:%S')=='09:00:00'][-1]
            return {'code':c,'name':m.get('shortName',c),'price':p,'yesterday':y,'change_pct':(p-y)/y*100,'volume':(m.get('regularMarketVolume') or 0)/1000}
        except Exception: pass
def fetch(codes):
    with ThreadPoolExecutor(2) as ex: out={q['code']:q for r in ex.map(mis,[codes[i:i+20] for i in range(0,len(codes),20)]) for q in r}
    n=len(out); miss=[c for c in codes if c not in out]
    with ThreadPoolExecutor(4) as ex: ys=[q for q in ex.map(yh,miss) if q]
    out.update({q['code']:q for q in ys}); print('MIS',n,'Yahoo補',[q['code'] for q in ys]); return out
d.fetch_realtime_batch=fetch
d.main()
