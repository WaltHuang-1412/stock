import json,requests,time,datetime,sys
d=json.load(open('data/2026-12-24/institutional_top50.json',encoding='utf-8'))['stocks']
S=json.load(open('data/2026-12-24/_pool_summary.json',encoding='utf-8'))
out={}
def yq(c):
    for suf in ('.TW','.TWO'):
        try:
            j=requests.get(f'https://query1.finance.yahoo.com/v8/finance/chart/{c}{suf}',params={'interval':'1d','range':'5d'},headers={'User-Agent':'Mozilla/5.0'},timeout=15).json()
            m=j['chart']['result'][0]['meta']
            if m.get('regularMarketPrice'): return m['regularMarketPrice'],m.get('regularMarketTime')
        except Exception: pass
    return None,None
for i,x in enumerate(d):
    c=x['code']; p,t=yq(c); pc=x['close_price']; s=S.get(c,{})
    chg=round((p-pc)/pc*100,2) if p and pc else None
    out[c]={'name':x['name'],'rank':i+1,'avg_rank':x['avg_rank'],'total':round(x['total']/1000),'prev_close':pc,'price':p,'time':datetime.datetime.fromtimestamp(t).strftime('%H:%M') if t else None,'chg':chg,'d5':round(x['5day_change'],1),**{k:s.get(k) for k in('cum','f5','t5','cons','buyd','selld','mom','lvl','pct')}}
    time.sleep(0.25)
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for c,o in out.items(): print(c,o['name'],o['rank'],o['avg_rank'],o['total'],o['prev_close'],o['price'],o['time'],o['chg'],'d5',o['d5'],'cum',o['cum'],'f5',o['f5'],'t5',o['t5'],'cons',o['cons'],o['buyd'],o['selld'],'mom',o['mom'],'lvl',o['lvl'])
