import sys,json,urllib.request,ssl
sys.path.insert(0,'scripts')
import settlement_checker as sc
codes='1229 2501 2412 9933 3045 2382 3044 3023 6770 2337 2313 3090 1301 4938 2330'.split()
off={}
try:
    j=json.load(urllib.request.urlopen('https://www.twse.com.tw/rwd/zh/afterTrading/MI_INDEX?date=20261214&type=ALLBUT0999&response=json',timeout=60))
    for tb in j['tables']:
        f=tb.get('fields') or []
        if '收盤價' in f:
            for r in tb['data']: off[r[0]]=(r[f.index('開盤價')],r[f.index('最低價')],r[f.index('收盤價')])
        if tb.get('title') and '價格指數' in tb['title']:
            for r in tb['data']:
                if r[0]=='發行量加權股價指數': print('TAIEX',r)
except Exception as e: print('MI_INDEX fail',e)
for c in codes:
    s=sc.get_close_series(c)
    d,cl=s[-1]
    print(c,d,cl,'| prev',s[-2],'| 2d %.1f%%'%((cl/s[-3][1]-1)*100),'| 官方(開,低,收)',off.get(c))
for u in ['BFI82U?dayDate=20261214&type=day&response=json']:
    j=json.load(urllib.request.urlopen('https://www.twse.com.tw/rwd/zh/fund/'+u,timeout=60)); print(j.get('data'))
