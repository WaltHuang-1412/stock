# 執行期包裝：原偵測器遇到 z='-'(當下無成交)會整檔略過，改用最佳買價；不改 scripts/
import sys,time,requests
sys.path.insert(0,'scripts')
import intraday_institutional_detector as d
def fetch(codes):
    out={}
    for i in range(0,len(codes),20):
        ch='|'.join(f'{m}_{c}.tw' for c in codes[i:i+20] for m in ('tse','otc'))
        for attempt in range(3):
            try:
                js=requests.get('https://mis.twse.com.tw/stock/api/getStockInfo.jsp',params={'ex_ch':ch,'json':1,'delay':0},headers={'User-Agent':'Mozilla/5.0','Referer':'https://mis.twse.com.tw/'},timeout=15).json()
                break
            except Exception: js={}; time.sleep(6)
        for m in js.get('msgArray',[]):
            try:
                # 漲跌停時五檔首格為市價單 0.0000,取第一個大於 0 的價位
                lv=lambda k:next((float(x) for x in (m.get(k) or '').split('_') if x not in ('','-') and float(x)>0),None)
                p=lv('z') or lv('b') or lv('a') or lv('l')
                y=float(m['y']); v=int(m.get('v') or 0)
                if p and y: out[m['c']]={'code':m['c'],'name':m.get('n'),'price':p,'yesterday':y,'change_pct':(p-y)/y*100,'volume':v}
            except (ValueError,KeyError): pass
        time.sleep(2)
    return out
d.fetch_realtime_batch=fetch
from concurrent.futures import ThreadPoolExecutor
_o=d.fetch_avg_volume_batch
def par(codes):
    out={}
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(lambda c:_o([c]),codes): out.update(r)
    return out
d.fetch_avg_volume_batch=par
d.main()
