import json
p='data/tracking/tracking_2026-12-04.json'
t=json.load(open(p,encoding='utf-8'))
t['recommendations'][0].update(intraday_price=26.0,intraday_return_pct=-2.99,
 intraday_status='D0；盤中 26.0（-3.0%），反轉 L0，停損 24.12 未觸；出場工具示警（跌破MA5、自5日高點-5.4%）但鐵律未觸發，續抱不加碼')
for c in t['carry_over_recommendations']:
    if c['stock_code']=='2412':
        c.update(intraday_price=160.5,intraday_return_pct=-3.31,holding_days=10,holding_days_label='D10/10',
          intraday_status='D10 到期日；盤中 160.5（-3.3%），反轉 L0，停損 149.4 未觸；盤後以收盤價結算（收盤 > 166.0 才成功）')
    else:
        c.update(intraday_price=26.35,intraday_return_pct=-0.19,holding_days=1,holding_days_label='D1/10',
          intraday_status='D1；盤中 26.35（-0.2%），反轉 L0，停損 23.76 未觸；續抱不加碼')
px={'6770':53.3,'2337':71.8,'2313':224.5,'3090':119.0,'1301':61.9,'4938':85.0,'2330':2285.0}
for e in t['opening_exits_today']:
    e['intraday_note']=f"盤中 {px[e['stock_code']]}；維持已決出場，不重評"
t['intraday_price_time']='2026-12-04 12:13（Yahoo 延遲報價）'
t['track_b_recommendations']=[]
t['track_b_observations']=[
 {'stock_code':'2072','stock_name':'世紀能源','intraday_price':79.0,'detector_strength':65,'reason':'偵測器強訊號；籌碼動能 +500% >100% → 排除'},
 {'stock_code':'1504','stock_name':'東元','intraday_price':60.1,'reason':'反轉 L0、動能 -9.3%；分數 65 未達盤中門檻 75'},
 {'stock_code':'3035','stock_name':'智原','intraday_price':187.5,'reason':'偵測器中訊號；籌碼動能 +407% >100% → 排除'},
 {'stock_code':'4571','stock_name':'鈞興-KY','intraday_price':170.0,'reason':'偵測器中訊號；籌碼動能 +201% >100% → 排除'},
 {'stock_code':'1708','stock_name':'東鹼','intraday_price':49.2,'reason':'偵測器中訊號；反轉狀態不明、近5日外資 -1,865 張'}]
json.dump(t,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
