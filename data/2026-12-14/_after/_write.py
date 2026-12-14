import json
D='2026-12-14'; T=f'data/tracking/tracking_{D}.json'
def load(p): return json.load(open(p,encoding='utf-8'))
def save(o,p): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t=load(T); t['phase']='after_market'
why='停損出場：12-14 收盤 53.5 低於停損 54.0（低點 51.9），2 日累計 -14.4%；法人當日仍買超 +2,027 張，非法人出貨觸發'
st={'1229':(40.7,0.74,5,'今日三大法人 -294 張（外資 -355）；L4（佔 5 日均量 9.0%，≥8%）→ 12-15 開盤出場（鐵律③，已決事項）'),
'2501':(21.8,0.69,5,'今日 +261 張（外資 +260）、真連買 8 天；L0 → 續抱不加碼'),
'2412':(169.0,1.81,4,'今日 +3,246 張（外資 +1,972）、真連買 10 天；L1（買超減速）→ 續抱不加碼'),
'3045':(130.0,1.96,2,'今日 +550 張（外資 -264、投信 +562）；L1 → 續抱不加碼'),
'2382':(265.0,-1.30,2,'今日 +1,716 張（投信 +1,208、外資 +310）、真連買 6 天；L0；距停損 3.7% → 續抱、最高警戒'),
'3044':(485.5,0.73,0,'今日 +187 張（外資 -171）、真連買 4 天；L0 → 續抱'),
'3023':(290.5,-2.02,0,'今日 +191 張（外資 +171）、真連買 4 天；L0 → 續抱')}
for r in t['recommendations']+t['carry_over_recommendations']:
    k=r['stock_code']
    if k=='9933':
        r.update(result='fail',actual_close=53.5,close_price=53.5,settled_date=D,settled_price=53.5,return_pct=-10.83,change_percent=-10.83,holding_days=3,holding_days_label='D3/10',fail_reason=why)
        r.pop('note',None); continue
    c,p,d,h=st[k]
    r.update(actual_close=c,close_price=c,return_pct=p,change_percent=p,result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=f'D{d}；收 {c}（{p:+.1f}%）；{h}')
    if d: r['note']=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {r['recommend_price']}／停損 {r['stop_loss']}，不重複建倉"
t['removed_stocks']=[dict(stock_code='9933',stock_name='中鼎',recommend_date='2026-12-09',recommend_price=60.0,result='fail',settled_date=D,settled_price=53.5,actual_close=53.5,return_pct=-10.83,holding_days=3,removal_reason=why,settled_by='settlement_checker 鐵律①停損')]
src='data/tracking/tracking_2026-12-09.json'; s=load(src); n=0
for r in s['recommendations']:
    if r['stock_code']=='9933':
        r.update(result='fail',actual_close=53.5,close_price=53.5,settled_date=D,settled_price=53.5,return_pct=-10.83,fail_reason=why,holding_days=3,sync_note='12-14 盤後回寫'); n+=1
assert n==1; save(s,src)
H=[('1229','聯華','追蹤（法人反轉）','鐵律③：12-14 L4（賣超 -294 張佔 5 日均量 9.0%）；停損 36.36 未觸；收 40.7'),
('6770','力積電','持倉（已決事項）','鐵律① 12-14 收 46.0<停損 73.26（已決沿用）；今日 L4'),('2337','旺宏','持倉（已決事項）','鐵律① 12-14 收 58.1<停損 147.6（已決沿用）；今日 L4'),
('2313','華通','持倉（已決事項）','鐵律① 12-14 收 183.5（跌停）<停損 235.98（已決沿用）；今日 L4'),('3090','日電貿','持倉（已決事項）','鐵律① 12-14 收 104.5<停損 256.5（已決沿用）；今日 L4'),
('1301','台塑','持倉（已決事項）','11-06 出場決議（已決沿用）；收 56.1>停損 54.08'),('4938','和碩','持倉（已決事項）','11/12 已決維持；收 80.0>停損 76.5'),('2330','台積電零股','持倉（已決事項）','L3/L4 已決沿用')]
t['tomorrow_opening_exits']=[dict(stock_code=c,stock_name=x,category=g,reason=w) for c,x,g,w in H]
t['pending_review']=[]; t['tomorrow_recommendations']=[]
t['after_market_prices']={'date':D,'1229':40.7,'2501':21.8,'2412':169.0,'9933':53.5,'3045':130.0,'2382':265.0,'3044':485.5,'3023':290.5,'6770':46.0,'2337':58.1,'2313':183.5,'3090':104.5,'1301':56.1,'4938':80.0,'2330':2050.0,'TAIEX':37028.17}
t['data_quality_after']={'t86':'2026-12-14（當日初版，之後可能修訂）','market_net':'三大法人 +220.0 億（外資 +249.1、投信 -30.7、自營商 +1.5）'}
res=[dict(stock_code=r['stock_code'],result=r['result'],return_pct=r['return_pct'],close_price=r['close_price']) for r in t['recommendations']+t['carry_over_recommendations']]
t['yesterday_verification']=dict(accuracy='見 predictions.json',settled=['9933'],results=res)
save(t,T)
