import json
D='2026-12-10'; T=f'data/tracking/tracking_{D}.json'
def load(p): return json.load(open(p,encoding='utf-8'))
def save(o,p): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t=load(T); t['phase']='after_market'
st={'1229':(42.25,4.58,3,'今日三大法人 +2,482 張（外資 +2,480）、真連買 7 天；反轉 L0 → 續抱不加碼'),
'2501':(22.85,5.54,3,'今日 +1,066 張（外資 +1,091）、真連買 6 天；L0；距目標 2.3% → 續抱不加碼'),
'2412':(169.0,1.81,2,'今日 +3,037 張（外資 +2,700）、真連買 9 天；L0 → 續抱不加碼'),
'9933':(62.5,4.17,1,'今日 +1,977 張（外資 +2,010）、真連買 10 天；L1（買超減速） → 續抱不加碼'),
'1808':(44.9,-1.54,0,'今日 -65 張（外資 -62）、連買中斷；L2（佔日均量 2.1%） → 續抱不加碼、明日密切觀察'),
'3045':(126.5,-0.78,0,'今日 +602 張（外資 +423）、真連買 9 天；L1（買超減速） → 續抱不加碼'),
'2382':(268.0,-0.19,0,'今日 +525 張（外資 +512）、真連買 4 天；L0 → 續抱不加碼（停損 255.07）')}
for r in t['recommendations']+t['carry_over_recommendations']:
    c,p,d,h=st[r['stock_code']]
    r.update(actual_close=c,close_price=c,return_pct=p,result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=f'D{d}；收 {c}（{p:+.1f}%）；{h}')
    if r.get('note'): r['note']=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {r['recommend_price']}／停損 {r['stop_loss']}，不重複建倉"
why='法人反轉出場：12-09 盤後 L4（賣超 -1,112 張佔日均量 10.4%）定案，12-10 開盤出場；收盤價入帳 26.2（開盤價 25.9 計為 -1.89%）。出場當日法人回買 +1,381 張'
t['removed_stocks']=[dict(stock_code='5880',stock_name='合庫金',recommend_date='2026-12-03',recommend_price=26.4,result='fail',settled_date=D,settled_price=26.2,actual_close=26.2,return_pct=-0.76,open_price=25.9,holding_days=5,removal_reason=why,settled_by='鐵律③法人反轉 L4（已決事項）')]
src='data/tracking/tracking_2026-12-03.json'; s=load(src); n=0
for r in s['recommendations']:
    if r['stock_code']=='5880':
        r.update(result='fail',actual_close=26.2,close_price=26.2,settled_date=D,settled_price=26.2,return_pct=-0.76,fail_reason=why,holding_days=5,sync_note='12-10 盤後回寫'); n+=1
assert n==1; save(s,src)
H=[('6770','力積電','鐵律① 12-10 收 50.9<停損 73.26（已決沿用）'),('2337','旺宏','鐵律① 12-10 收 66.4<停損 147.6（已決沿用）'),
('2313','華通','鐵律① 12-10 收 226.0<停損 235.98（已決沿用）；今日 L4；處置期間末日 12/10'),('3090','日電貿','鐵律① 12-10 收 117.5<停損 256.5（已決沿用）'),
('1301','台塑','11-06 出場決議（已決沿用）；12-10 收 59.7>停損 54.08；今日 L4（-4,525 張）'),('4938','和碩','11/12 已決維持；12-10 收 83.1>停損 76.5；今日 L4（-589 張）'),('2330','台積電零股','L3/L4 已決沿用；12-10 仍 L4（-5,113 張）')]
t['tomorrow_opening_exits']=[dict(stock_code=c,stock_name=x,category='持倉（已決事項）',reason=w) for c,x,w in H]
t['pending_review']=[]
t['tomorrow_recommendations']=[dict(stock_code='6239',stock_name='力成',industry='記憶體／半導體封測（AI tier_2、記憶體 tier_2、半導體 tier_1）',recommend_date='2026-12-11',
 recommend_price=205.0,target_price=221.4,stop_loss_pct=-10,stop_loss=184.5,settlement_days=10,position='10%',track='A',score=82,
 score_breakdown={'時事':22,'法人':6,'產業':14,'技術':12,'價格位置':6,'動能':10,'訊號A_L2':10,'營收':5,'EPS':5,'外資持股比':-3,'記憶體封測冷門模式':-5},
 entry_rule='開盤高於 211.0（+3%）不追；低於 184.5 不進場',
 reason='12-10 三大法人 +519 張（外資 +437）、真連買 4 天、10 日 9 買 1 賣累計 +6,447 張、近 5 日外資 +3,464 張；反轉 L0；訊號A L2；5 日 -9.1% 回檔；11 月營收 YoY +28.8%、Q3 EPS YoY +71%；記憶體超強催化、美光 +12.66%。弱點：今日不在法人買超 TOP50；月線季線雙下（月 -2.5%／季 -18%）；外資持股比週減 0.10%；同類股歷史勝率 20%；題材方向為持平（分析師估記憶體價一年內觸頂）；投信近 5 日 -479 張',
 dossier='三來源 ok；無法說會／除權息／重大訊息；mentions 6 筆（皆中性，含美光桃園廠勞資爭議推估影響）')]
t['after_market_prices']={'date':D,'1229':42.25,'2501':22.85,'2412':169.0,'9933':62.5,'1808':44.9,'3045':126.5,'2382':268.0,'5880':26.2,'6770':50.9,'2337':66.4,'2313':226.0,'3090':117.5,'1301':59.7,'4938':83.1,'2330':2110.0,'TAIEX':38880.12}
t['data_quality_after']={'t86':'2026-12-10（當日初版，之後可能修訂）','market_net':'三大法人 -74.9 億（外資 -83.0、投信 +12.6、自營商 -4.6）'}
save(t,T)

# 驗證器欄位
t=load(T)
res=[]
for r in t['recommendations']+t['carry_over_recommendations']:
    r['change_percent']=r['return_pct']
    res.append(dict(stock_code=r['stock_code'],result='holding',return_pct=r['return_pct'],close_price=r['close_price']))
res.append(dict(stock_code='5880',result='fail',return_pct=-0.76,close_price=26.2))
t['yesterday_verification']=dict(accuracy='53.7%（425 勝／366 敗，共 791 筆）',settled=['5880'],results=res)
save(t,T)
