import sys,json,time,requests,datetime
sys.path.insert(0,'scripts')
import settlement_checker as sc
codes=sys.argv[2:]; out={}
def yq(c):
    for suf in ('.TW','.TWO'):
        try:
            j=requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{c}{suf}',params={'interval':'1d','range':'5d'},headers={'User-Agent':'Mozilla/5.0'},timeout=15).json()
            m=j['chart']['result'][0]['meta']
            if m.get('regularMarketPrice'): return m['regularMarketPrice'],m.get('regularMarketTime'),m.get('regularMarketVolume'),suf
        except Exception as e: pass
    return None,None,None,None
for c in codes:
    p,t,v,suf=yq(c)
    s=sc.get_close_series(c) or []
    prev=[x for x in s if str(x[0])<'2026-12-22']
    pc=prev[-1] if prev else (None,None); pc2=prev[-2] if len(prev)>1 else (None,None)
    ts=datetime.datetime.fromtimestamp(t).strftime('%m-%d %H:%M') if t else None
    out[c]={'price':p,'time':ts,'vol':v,'prev_date':str(pc[0]),'prev_close':pc[1],'prev2_date':str(pc2[0]),'prev2_close':pc2[1],
            'chg_pct':round((p-pc[1])/pc[1]*100,2) if p and pc[1] else None,
            'two_day_pct':round((p-pc2[1])/pc2[1]*100,2) if p and pc2[1] else None}
    print(c,out[c]); time.sleep(0.4)
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
