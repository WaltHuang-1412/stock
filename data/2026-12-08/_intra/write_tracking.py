import json
p='data/tracking/tracking_2026-12-08.json'
t=json.load(open(p,encoding='utf-8'))
px={'2412':(165.5,0),'1229':(41.05,1),'2501':(22.2,1),'5880':(26.05,3)}
for r in t['recommendations']+t['carry_over_recommendations']:
    price,d=px[r['stock_code']]
    r['intraday_price']=price
    r['intraday_return_pct']=round((price/r['recommend_price']-1)*100,2)
    r['intraday_action']='續抱不加碼'
    r['holding_days']=d
    r['holding_days_label']=f'D{d}/10'
t['phase']='intraday'
t['track_b_recommendations']=[]
t['track_b_observations']=[
 {'stock_code':'8466','stock_name':'美吉吉-KY','note':'偵測器中訊號55，12/08起處置，排除'},
 {'stock_code':'2327','stock_name':'國巨*','note':'10日5買5賣、真連買1天；12/09法說'},
 {'stock_code':'6505','stock_name':'台塑化','note':'67分，未達75；油價催化向下'},
 {'stock_code':'6239','stock_name':'力成','note':'52分，未達75'},
 {'stock_code':'2345','stock_name':'智邦','note':'盤前71分，未達75'}]
t['intraday_note']='加權約38,734(-0.4% vs 12-07收38,886.28)；今日無盤中新推薦'
json.dump(t,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
