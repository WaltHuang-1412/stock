import sys; sys.path.insert(0,'scripts')
import settlement_checker as sc, yaml, json, urllib.request
out=[]
for c in ["2412","3045","3023","2332","2867"]:
    s=sc.get_close_series(c)
    out.append(f"{c} 末3筆 {s[-3:] if s else None}")
d=yaml.safe_load(open('portfolio/my_holdings.yaml',encoding='utf-8'))
for h in d.get('holdings',[]):
    if not h.get('quantity'): continue
    s=sc.get_close_series(str(h['symbol']))
    if not s: out.append(f"{h['symbol']} {h['name']} 序列查詢失敗"); continue
    day,close=s[-1]; sl=h.get('stop_loss')
    hit='無停損欄' if not sl else ('🛑 觸及停損' if close<sl else '✅ 未觸發')
    out.append(f"{h['symbol']} {h['name']}｜qty {h['quantity']}｜{day} 收盤 {close}｜前收 {s[-2]}｜停損 {sl}｜{hit}")
req=urllib.request.Request('https://query1.finance.yahoo.com/v8/finance/chart/%5ETWII?range=5d&interval=1d',headers={'User-Agent':'Mozilla/5.0'})
j=json.load(urllib.request.urlopen(req,timeout=20))['chart']['result'][0]
import datetime
out.append('TWII meta price %s time %s'%(j['meta'].get('regularMarketPrice'),datetime.datetime.fromtimestamp(j['meta'].get('regularMarketTime'))))
for t,c in zip(j['timestamp'],j['indicators']['quote'][0]['close']): out.append(f"TWII {datetime.datetime.fromtimestamp(t)} {c}")
print('\n'.join(out))
