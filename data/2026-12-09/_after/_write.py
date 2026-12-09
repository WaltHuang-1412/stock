import json
D='2026-12-09'; T=f'data/tracking/tracking_{D}.json'
t=json.load(open(T,encoding='utf-8')); t['phase']='after_market'
st={'9933':(60.6,1.0,0,'D0；收 60.6（+1.0%）；今日三大法人 +1,207 張（外資 +1,407）、真連買 10 天；反轉 L0 → 續抱不加碼'),
 '2412':(167.0,0.60,1,'D1；收 167.0（+0.6%）；今日 +3,423 張（外資 +3,289）、真連買 8 天；L0 → 續抱不加碼'),
 '1229':(41.45,2.60,2,'D2；收 41.45（+2.6%）；今日 +1,730 張、真連買 6 天；L0 → 續抱不加碼'),
 '2501':(22.4,3.46,2,'D2；收 22.4（+3.5%）；今日 +393 張、真連買 5 天；L0 → 續抱不加碼'),
 '5880':(26.05,-1.33,4,'D4；收 26.05（-1.3%）；今日三大法人 -1,112 張（外資 -1,268）、真連買 0 天；反轉 L4（賣超佔日均量 10.4% ≥8%，不受待複核保護；12-08 已為 L2）→ 次日開盤出場')}
for r in t['recommendations']+t['carry_over_recommendations']:
    c,p,d,h=st[r['stock_code']]
    r.update(actual_close=c,close_price=c,return_pct=p,result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=h)
    if r.get('note'): r['note']=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {r['recommend_price']}／停損 {r['stop_loss']}，不重複建倉"
t['removed_stocks']=[]
H=[('6770','力積電','鐵律① 12-09 收 50.1<停損 73.26（已決沿用）'),('2337','旺宏','鐵律① 12-09 收 65.5<停損 147.6（已決沿用）'),
('2313','華通','鐵律① 12-09 收 214.5<停損 235.98（已決沿用）；官方處置股至 12/10，分盤撮合'),('3090','日電貿','鐵律① 12-09 收 114.5<停損 256.5（已決沿用）'),
('1301','台塑','11-06 出場決議（已決沿用）；12-09 收 59.3>停損 54.08；今日 L4（-6,033 張）'),('4938','和碩','11/12 已決維持；12-09 收 82.9>停損 76.5'),('2330','台積電零股','L3/L4 已決沿用；今日仍 L4；12/10 除息約 7 元')]
ex=[dict(stock_code=c,stock_name=x,category='持倉（已決事項）',reason=w) for c,x,w in H]
ex.insert(0,dict(stock_code='5880',stock_name='合庫金',category='追蹤推薦（新定案，次日開盤出場）',reason='12-09 盤後 L4：賣超 -1,112 張佔日均量 10.4%（≥8%），外資 -1,268，真連買 0 天；12-08 已 L2。推薦價 26.4，收 26.05'))
t['tomorrow_opening_exits']=ex
t['pending_review']=[]
t['tomorrow_recommendations']=[dict(stock_code='1303',stock_name='南亞',industry='塑化／電子材料（industry_chains 未登錄，視同待審 13 分；對應主題：ABF載板/PCB基板漲價、AI電力設備）',recommend_date='2026-12-10',
 recommend_price=239.0,target_price=258.12,stop_loss_pct=-10,stop_loss=215.1,settlement_days=10,position='10%',track='A',score=84,
 score_breakdown={'時事':16,'法人':22,'產業':13,'技術':10,'價格位置':3,'動能':15,'營收':5,'EPS':5,'賣超天數6日':-5},
 entry_rule='開盤高於 246.2（+3%）不追；低於 215.1 不進場',
 reason='法人 TOP50 買超第 1（+5,611 張、外資 +4,808、投信 +1,105）；反轉 L0；近 5 日外資 +5,638 張；5 日 -5.9% 回檔；10 月營收 YoY +64.6%、Q3 EPS YoY +1095%。弱點：真連買僅 1 天、10 日中 6 天賣超、動能數字幾乎全來自今日單日買超（今日 5,611 > 10 日累計 2,041）；月線季線雙下；同集團 1301 台塑今日 L4；大盤恐慌、外資連賣。今日 11 月營收公告已含在新聞面，無法說會')]
t['after_market_prices']={'date':D,'9933':60.6,'2412':167.0,'1229':41.45,'2501':22.4,'5880':26.05,'6770':50.1,'2337':65.5,'2313':214.5,'3090':114.5,'1301':59.3,'4938':82.9,'2330':None,'TAIEX':38633.29}
t['data_quality_after']={'t86':'2026-12-09（當日初版，之後可能修訂）','market_net':'三大法人 -354.9 億（外資 -357.3、投信 +19.9、自營商 -17.5）'}
json.dump(t,open(T,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
