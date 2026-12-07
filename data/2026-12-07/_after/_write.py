import json
D='2026-12-07'; T=f'data/tracking/tracking_{D}.json'
load=lambda p:json.load(open(p,encoding='utf-8'))
save=lambda o,p:json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t=load(T); t['phase']='after_market'
why='鐵律③法人反轉出場（12-04 賣超 -21,291 張，已決 12-07 開盤出場）；依規定以當日收盤 24.55 入帳（開盤價 25.30 計為 -5.60%）'
com=dict(result='fail',actual_close=24.55,settled_date=D,settled_price=24.55,return_pct=-8.40,fail_reason=why,
  sync_note='v8.3.7 三處同步：①tracking_2026-12-04.json ②tracking_2026-12-07.json removed_stocks ③predictions.json')
t['removed_stocks']=[dict(stock_code='2409',stock_name='友達',track='A',recommend_date='2026-12-04',recommend_price=26.8,last_close=24.55,open_price=25.3,holding_days='D1/10',removal_reason=why,settled_by='鐵律③人工出場',**com)]
s=load('data/tracking/tracking_2026-12-04.json'); n=0
for r in s['recommendations']:
    if r['stock_code']=='2409': r.update(close_price=24.55,**com); n+=1
assert n==1; save(s,'data/tracking/tracking_2026-12-04.json')
st={'1229':(40.7,0.74,0,'D0；收 40.7（+0.7%）；今日三大法人 +1,487 張（外資 +1,495）、真連買 4 天；反轉 L1（買超減速 40%）→ 續抱不加碼'),
    '2501':(21.45,-0.92,0,'D0；收 21.45（-0.9%）；今日三大法人 +150 張、真連買 3 天；反轉 L0 → 續抱不加碼'),
    '5880':(26.05,-1.33,2,'D2；收 26.05（-1.3%）；今日三大法人 +103 張（外資 -75）、真連買 4 天；反轉 L1（買超減速 96%）→ 續抱不加碼')}
for r in t['recommendations']+t['carry_over_recommendations']:
    c,p,d,h=st[r['stock_code']]
    r.update(actual_close=c,close_price=c,return_pct=p,result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=h)
    if r['stock_code']=='5880': r['note']='⏳沿用進行中追蹤 D2/10，維持原進場價 26.4／停損 23.76，不重複建倉'
H=[('6770','力積電','鐵律① 12-07 收 49.55<停損 73.26（已決沿用）'),('2337','旺宏','鐵律① 12-07 收 66.9<停損 147.6（已決沿用）'),
('2313','華通','鐵律① 12-07 收 217.0<停損 235.98（已決沿用）；官方處置股，分盤撮合'),('3090','日電貿','鐵律① 12-07 收 115.0<停損 256.5（已決沿用）'),
('1301','台塑','11-06 出場決議（已決沿用）；12-07 收 59.8>停損 54.08'),('4938','和碩','11/12 已決維持；12-07 收 81.2>停損 76.5'),('2330','台積電零股','L3/L4 已決沿用；12-07 收 2,140，不重評')]
t['tomorrow_opening_exits']=[dict(stock_code=c,stock_name=x,category='持倉（已決事項）',reason=w) for c,x,w in H]
t['pending_review']=[]
t['tomorrow_recommendations']=[dict(stock_code='2412',stock_name='中華電',industry='電信（AI以外資金輪動：防禦，中度催化）',recommend_date='2026-12-08',
 recommend_price=166.0,target_price=179.28,stop_loss_pct=-10,stop_loss=149.4,settlement_days=10,position='5%',track='A',score=76,
 score_breakdown={'時事':15,'法人':25,'產業':16,'技術':11,'價格位置':11,'EPS':3,'電信模式扣分':-5},
 entry_rule='開盤高於 170.98（+3%）不追；低於 149.4 不進場',
 reason='12-07 三大法人 +4,967 張（外資 +3,228、投信 +1,586），TOP50 平均排名 4.5；真連買 6 天、近 5 日外資 +30K 張；反轉 L0；月季線上；Q3 EPS +28.7%。弱點：12-04 才以失敗結算同一檔（-3.0%）；電信類歷史勝率 30%（扣 5）；營收年增 +13.4% 但未回檔不加分；10 日要漲 8% 對電信股偏難')]
t['after_market_prices']={'date':D,'2409':24.55,'5880':26.05,'1229':40.7,'2501':21.45,'2412':166.0,'6770':49.55,'2337':66.9,'2313':217.0,'3090':115.0,'1301':59.8,'4938':81.2,'2330':2140.0,'TAIEX':38886.28}
t['data_quality_after']={'t86':'2026-12-07（當日初版，之後可能修訂）','market_net':'三大法人 -207.3 億（外資 -107.1、投信 -67.8、自營商 -32.5）'}
save(t,T)
