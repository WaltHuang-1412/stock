import json
D='2026-12-08'; T=f'data/tracking/tracking_{D}.json'
t=json.load(open(T,encoding='utf-8')); t['phase']='after_market'
st={'2412':(164.5,-0.90,0,'D0；收 164.5（-0.9%）；今日三大法人 +8,368 張（外資 +8,258）、真連買 7 天；反轉 L0（加速買超）→ 續抱不加碼'),
    '1229':(41.25,2.10,1,'D1；收 41.25（+2.1%）；今日三大法人 +1,315 張（外資 +1,320）、真連買 5 天；反轉 L0 → 續抱不加碼'),
    '2501':(22.35,3.23,1,'D1；收 22.35（+3.2%）；今日三大法人 +1,385 張、真連買 4 天；反轉 L0 → 續抱不加碼'),
    '5880':(26.0,-1.52,3,'D3；收 26.0（-1.5%）；今日三大法人 -526 張（外資 -804）、真連買歸零；反轉 L2（單日反轉，佔量 4.4%）→ 續抱觀察不加碼')}
for r in t['recommendations']+t['carry_over_recommendations']:
    c,p,d,h=st[r['stock_code']]
    r.update(actual_close=c,close_price=c,return_pct=p,result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=h)
    if r.get('note'): r['note']=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {r['recommend_price']}／停損 {r['stop_loss']}，不重複建倉"
t['removed_stocks']=[]
H=[('6770','力積電','鐵律① 12-08 收 51.2<停損 73.26（已決沿用）'),('2337','旺宏','鐵律① 12-08 收 67.3<停損 147.6（已決沿用）'),
('2313','華通','鐵律① 12-08 收 224.0<停損 235.98（已決沿用）；官方處置股，分盤撮合'),('3090','日電貿','鐵律① 12-08 收 118.0<停損 256.5（已決沿用）'),
('1301','台塑','11-06 出場決議（已決沿用）；12-08 收 60.5>停損 54.08'),('4938','和碩','11/12 已決維持；12-08 收 84.3>停損 76.5'),('2330','台積電零股','L3/L4 已決沿用；12-08 收 2,130，不重評')]
t['tomorrow_opening_exits']=[dict(stock_code=c,stock_name=x,category='持倉（已決事項）',reason=w) for c,x,w in H]
t['pending_review']=[]
t['tomorrow_recommendations']=[dict(stock_code='9933',stock_name='中鼎',industry='統包工程（industry_chains AI／tier_from_tracker「AI Factory電力架構與重電」）',recommend_date='2026-12-09',
 recommend_price=60.0,target_price=64.8,stop_loss_pct=-10,stop_loss=54.0,settlement_days=10,position='10%',track='A',score=98,
 score_breakdown={'時事':14,'法人':20,'產業':14,'技術':12,'價格位置':13,'動能':10,'訊號A_L2':10,'EPS':5,'外資持股比':5,'重電冷門模式':-5},
 entry_rule='開盤高於 61.8（+3%）不追；低於 54.0 不進場',
 reason='三大法人連買 10 天、10 日累計 +23,078 張（12-08 +2,788）、外資近 5 日 +10,982 張；反轉 L0；訊號A L2；月季線上（月線 +7.9%）；Q3 EPS YoY +155%；外資持股比週 +0.52%；10 月營收 YoY +53.9%（未回檔不加分）。弱點：11-23 以來已漲 15.6%；前 10 月累計營收年減 6.7%；題材僅中度；重電類歷史勝率 20%')]
t['after_market_prices']={'date':D,'2412':164.5,'1229':41.25,'2501':22.35,'5880':26.0,'9933':60.0,'6770':51.2,'2337':67.3,'2313':224.0,'3090':118.0,'1301':60.5,'4938':84.3,'2330':2130.0,'TAIEX':38976.81}
t['data_quality_after']={'t86':'2026-12-08（當日初版，之後可能修訂）','market_net':'三大法人 -281.8 億（外資 -249.5、投信 -50.5、自營商 +18.2）'}
json.dump(t,open(T,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
