import sys,json,requests,datetime
from concurrent.futures import ThreadPoolExecutor
TODAY='2026-12-31'
def one(c):
    for suf in ('.TW','.TWO'):
        try:
            r=requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{c}{suf}' if c[0]!='^' else f'https://query1.finance.yahoo.com/v8/finance/chart/{c}',params={'interval':'1d','range':'1mo'},headers={'User-Agent':'Mozilla/5.0'},timeout=15).json()['chart']['result'][0]
            m=r['meta']; q=r['indicators']['quote'][0]
            if not m.get('regularMarketPrice'): continue
            D=lambda t:datetime.datetime.fromtimestamp(t)
            s=[(str(D(t).date()),x,v) for t,x,v in zip(r['timestamp'],q['close'],q['volume']) if x and str(D(t).date())<TODAY and D(t).strftime('%H:%M:%S')=='09:00:00']
            p=m['regularMarketPrice']; g=lambda n:round((p/s[-n][1]-1)*100,2)
            return c,dict(price=p,open=[x for t,x in zip(r['timestamp'],q['open']) if str(D(t).date())==TODAY and x][:1],time=D(m['regularMarketTime']).strftime('%m-%d %H:%M'),vol=m.get('regularMarketVolume'),high=m.get('regularMarketDayHigh'),low=m.get('regularMarketDayLow'),prev_date=s[-1][0],prev_close=round(s[-1][1],2),prev2_date=s[-2][0],chg_pct=g(1),two_day_pct=g(2),d5_prev=round((s[-1][1]/s[-6][1]-1)*100,1),d5_now=g(5),ma20=round((sum(x[1] for x in s[-19:])+p)/20,2))
        except Exception as e: err=repr(e)
    return c,None
codes=sys.argv[2:]
if codes==['TOP50']: codes=[x['code'] for x in json.load(open(f'data/2026-12-30/institutional_top50.json',encoding='utf-8'))['stocks'] if x['total']>0]
with ThreadPoolExecutor(4) as ex: out=dict(ex.map(one,codes))
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('missing',[c for c in out if not out[c]])
if len(codes)<60 and 'TOP' not in sys.argv[2]:
    for c,o in out.items(): print(c,o)
