import json
D='2026-12-04'; T=f'data/tracking/tracking_{D}.json'
load=lambda p:json.load(open(p,encoding='utf-8'))
save=lambda o,p:json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t=load(T); t['phase']='after_market'
why='D10 到期結算：收盤 161.0 ≤ 推薦價 166.0（停損 149.4 未觸、目標 179.28 未到）'
com=dict(result='fail',actual_close=161.0,settled_date=D,settled_price=161.0,return_pct=-3.01,fail_reason=why,
  sync_note='v8.3.7 三處同步：①tracking_2026-11-20.json ②tracking_2026-12-04.json removed_stocks ③predictions.json')
t['removed_stocks']=[dict(stock_code='2412',stock_name='中華電',track='A',recommend_date='2026-11-20',recommend_price=166.0,last_close=161.0,holding_days='D10/10',removal_reason=why,settled_by='settlement_checker D10',**com)]
s=load('data/tracking/tracking_2026-11-20.json'); n=0
for r in s['recommendations']:
    if r['stock_code']=='2412': r.update(close_price=161.0,**com); n+=1
assert n==1; save(s,'data/tracking/tracking_2026-11-20.json')
keep=[]
for r in t['carry_over_recommendations']:
    if r['stock_code']=='2412': continue
    r.update(actual_close=26.25,close_price=26.25,return_pct=-0.57,result='holding',holding_days=1,holding_days_label='D1/10',
      holding_status='D1；收 26.25（-0.6%）距停損 23.76 9.5%；今日三大法人 +1,081 張（外資 +1,428、投信 -10），反轉 L1（買超減速 -82%）→ 續抱不加碼'); keep.append(r)
t['carry_over_recommendations']=keep; t['carry_over']=['5880']
ex='鐵律③法人反轉 L4：12-04 賣超 -21,291 張佔 5 日均量 18.6%（≥8%，不適用待複核）→ 12-07 開盤出場'
t['recommendations'][0].update(actual_close=26.0,close_price=26.0,return_pct=-2.99,result='holding',holding_days=0,holding_days_label='D0/10',
  holding_status='D0；收 26.0（-3.0%），停損 24.12 未觸；'+ex)
H=[('6770','力積電','鐵律① 12-04 收 52.9<停損 73.26（已決沿用）'),('2337','旺宏','鐵律① 12-04 收 71.8<停損 147.6（已決沿用）'),
('2313','華通','鐵律① 12-04 收 217.0<停損 235.98（已決沿用）；官方處置股，分盤撮合'),('3090','日電貿','鐵律① 12-04 收 118.5<停損 256.5（已決沿用）'),
('1301','台塑','11-06 出場決議（已決沿用）；12-04 收 61.4>停損 54.08'),('4938','和碩','11/12 已決維持；12-04 收 84.2>停損 76.5'),('2330','台積電零股','L3/L4 已決沿用；12-04 收 2,260，不重評')]
t['tomorrow_opening_exits']=[dict(stock_code='2409',stock_name='友達',category='推薦追蹤（鐵律）',reason=ex)]+[dict(stock_code=c,stock_name=x,category='持倉（已決事項）',reason=w) for c,x,w in H]
t['pending_review']=[]; t['tomorrow_recommendations']=[]
t['tomorrow_note']='盤後預測 0 檔（12-07）：反轉 L0、外資 5 日買超、動能≤100% 僅 3023 信邦（約 44 分）、3380 明泰（法人現身門檻未過）'
t['after_market_prices']={'date':D,'2409':26.0,'5880':26.25,'2412':161.0,'6770':52.9,'2337':71.8,'2313':217.0,'3090':118.5,'1301':61.4,'4938':84.2,'2330':2260.0,'TAIEX':40963.46}
save(t,T)
