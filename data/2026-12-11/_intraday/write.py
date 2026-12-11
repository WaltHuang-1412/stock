import json
p='data/tracking/tracking_2026-12-11.json'
t=json.load(open(p,encoding='utf-8'))
px={'1229':41.6,'2501':22.05,'2412':168.0,'9933':58.6,'1808':42.8,'3045':129.5,'2382':263.5}
D={'1229':4,'2501':4,'2412':3,'9933':2,'1808':1,'3045':1,'2382':1}
for r in t['carry_over_recommendations']:
    c=r['stock_code']; v=px[c]
    r['intraday_price']=v; r['holding_days']=D[c]; r['holding_days_label']=f'D{D[c]}/10'
    print(c,r['stock_name'],'ret %.1f 目標 %.1f 停損 %.1f'%((v/r['recommend_price']-1)*100,(r['target_price']-v)/v*100,(v-r['stop_loss'])/v*100))
t['track_b_recommendations']=[]
t['track_b_observations']=[
 {'stock_code':'3023','stock_name':'信邦','note':'75 分；真連買僅 2 天，觀察'},
 {'stock_code':'3044','stock_name':'健鼎','note':'98 分（盤前同源）；真連買僅 2 天，觀察'},
 {'stock_code':'2542','stock_name':'興富發','note':'低於 75 分；房市偏空、催化未對齊'},
 {'stock_code':'2352','stock_name':'佳世達','note':'66 分；催化未對齊'},
 {'stock_code':'1583','stock_name':'程泰','note':'偵測器 65；五維度約 47 分（含偵測器 +5），10 日累計僅 +9 張'}]
t['intraday_note']='12-11 盤中無新推薦；加權 37045.91(-4.72%，12:16)；追蹤 7 檔皆未觸發出場鐵律；持倉已決出場 7 筆沿用；2867 停牌凍結'
json.dump(t,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
