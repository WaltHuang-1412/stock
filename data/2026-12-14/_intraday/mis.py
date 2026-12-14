import requests,json,time
codes='2412 9933 1229 2501 3045 2382 3044 3023 2330 6770 2337 2313 3090 1301 4938'.split()
out={}
for i in range(0,len(codes),5):
    ch='|'.join(f'tse_{c}.tw|otc_{c}.tw' for c in codes[i:i+5])
    try:
        for m in requests.get('https://mis.twse.com.tw/stock/api/getStockInfo.jsp',params={'ex_ch':ch,'json':1,'delay':0},headers={'User-Agent':'Mozilla/5.0'},timeout=15).json().get('msgArray',[]):
            f=lambda k:next((float(x) for x in (m.get(k) or '').split('_') if x not in('-','') and float(x)>0),None)
            z,b,a=f('z'),f('b'),f('a')
            px=z or (b or a); y=f('y')
            out[m['c']]=dict(price=px,src='成交' if z else '最佳買賣價',y=y,o=f('o'),h=f('h'),l=f('l'),v=f('v'),t=m.get('t'))
    except Exception as e: print('ERR',e)
    time.sleep(3)
for c in codes:
    o=out.get(c)
    print(c,o and (o['price'],o['src'],'日%+.2f%%'%((o['price']/o['y']-1)*100),o['o'],o['h'],o['l'],o['v'],o['t']))
json.dump(out,open('data/2026-12-14/_intraday/mis.json','w',encoding='utf-8'),ensure_ascii=False)
