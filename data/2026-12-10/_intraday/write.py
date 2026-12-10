import json
p='data/tracking/tracking_2026-12-10.json'
t=json.load(open(p,encoding='utf-8'))
px={'5880':26.2,'1229':42.0,'2501':22.7,'2412':168.0,'9933':62.2,'1808':44.35,'3045':127.5,'2382':269.5}
for k in ('recommendations','carry_over_recommendations'):
    for r in t.get(k,[]):
        if r['stock_code'] in px:
            r['intraday_price']=px[r['stock_code']]
            r.setdefault('result','holding')
t['track_b_recommendations']=[]
t['track_b_observations']=[
 {'stock_code':'2317','stock_name':'鴻海','note':'103 分；真連買僅 2 天，維持觀察'},
 {'stock_code':'3044','stock_name':'健鼎','note':'102 分；近 5 日外資 -79 張、真連買 1 天'},
 {'stock_code':'2355','stock_name':'敬鵬','note':'91 分；10 日累計為負'},
 {'stock_code':'1326','stock_name':'台化','note':'79 分；近 5 日外資負、真連買 1 天'}]
t['intraday_note']='12-10 盤中無新推薦；加權 38981(+0.90%)；追蹤股僅 5880 L4（已決出場）；持倉 7 檔維持已決出場；2867 停牌凍結'
json.dump(t,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
