import json
p='data/tracking/tracking_2026-12-03.json'
t=json.load(open(p,encoding='utf-8'))
r=t['recommendations'][0]
r.update(intraday_price=26.45,intraday_return_pct=0.19,intraday_status='D0；盤中 26.45（+0.2%），反轉 L0，停損 23.76 未觸；續抱')
c=t['carry_over_recommendations'][0]
c.update(intraday_price=159.5,intraday_return_pct=-3.92,holding_days=9,holding_days_label='D9/10',
 intraday_status='D9；盤中 159.5（-3.9%），反轉 L0，停損 149.4 未觸；出場工具建議減碼但鐵律未觸發，續抱不加碼；D10 為 12-04')
for e in t['opening_exits_today']:
    if e['stock_code']=='3661': e['intraday_note']='盤中 4,160（-1.7%，較昨收 +5.85%），仍 L4（10.3%）；維持已決出場，盤後以收盤價入帳'
t['intraday_price_time']='2026-12-03 12:12（Yahoo 延遲報價）'
t['track_b_recommendations']=[]
t['track_b_observations']=[
 {'stock_code':'6443','stock_name':'元晶','intraday_price':28.75,'detector_strength':90,'reason':'偵測器強訊號；動能 >+100% 且盤前 5 日 +29.4%（追高）→ 排除'},
 {'stock_code':'5876','stock_name':'上海商銀','intraday_price':51.4,'reason':'盤前 90 分、反轉 L0、外資 5 日買超；催化未對齊 → 不推薦'},
 {'stock_code':'2886','stock_name':'兆豐金','intraday_price':48.55,'reason':'外資近 5 日 -181K 張 → 不推薦'}]
json.dump(t,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
