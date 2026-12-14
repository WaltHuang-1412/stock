import json
T='2026-12-14'
prev=json.load(open('data/tracking/tracking_2026-12-11.json',encoding='utf-8'))
def src(d,c):
    t=json.load(open(f'data/tracking/tracking_{d}.json',encoding='utf-8'))
    return next(r for r in t.get('recommendations',[])+t.get('track_b_recommendations',[]) if r['stock_code']==c)
keys=('stock_code','stock_name','industry','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','score')
def carry(c,rd,d,today,reason):
    s=src(rd,c); x={k:s.get(k) for k in keys}
    x['recommend_date']=rd
    x['stop_loss']=round(x['recommend_price']*(1+x['stop_loss_pct']/100),2)
    x.update(result='holding',holding_days=d,holding_days_label=f'D{d}/10',today_score=today,reason=reason,
      note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉")
    return x
cos=[
 carry('2412','2026-12-08',3,113,'三大法人 +1,369 張、真連買 10 天、反轉 L0、訊號A L3；續抱不加碼'),
 carry('9933','2026-12-09',2,107,'+1,139 張、真連買 10 天、反轉 L0、訊號A L3；今日催化未對齊、距停損 5.9%'),
 carry('1229','2026-12-07',4,70,'+1,312 張、真連買 8 天、反轉 L0；續抱不加碼'),
 carry('2501','2026-12-07',4,47,'+44 張、真連買 7 天、反轉 L0；11 月營收連續衰退；續抱不加碼'),
 carry('3045','2026-12-10',1,63,'-314 張、反轉 L2；密切觀察、準備停損'),
 carry('2382','2026-12-10',1,68,'+1,681 張、反轉 L0；Dell -8.85% 人工龍頭預警 L2；距停損 2.5%，最高警戒、不加碼'),
]
def new(c,n,ind,theme,price,score,parts,reason):
    return dict(recommend_date=T,stock_code=c,stock_name=n,industry=ind,catalyst_theme=theme,recommend_price=price,
      target_price=round(price*1.08,1),stop_loss_pct=-10,stop_loss=round(price*0.9,2),settlement_days=10,position='5%',track='A',
      score=score,score_breakdown=parts,entry_rule=f'開盤高於 {round(price*1.03,1)}（+3%）不追；低於 {round(price*0.9,2)} 不進場',
      result='holding',dossier='三來源 ok',reason=reason)
recs=[
 new('3044','健鼎','PCB／ABF載板（industry_chains 僅 tier_from_tracker 待審區）','ABF載板/PCB基板漲價（含CCL、玻纖布、銅箔、鑽針）',482.0,91,
   dict(時事=18,法人=21,產業=14,技術=12,價格位置=6,動能=10,營收=5,EPS=5),
   '12-11 三大法人 +1,140 張（外資 +971）、真連買 3 天、10 日 8 買 2 賣累計 +3,859 張；法人買超 TOP20；反轉 L0；11 月營收 YoY +117.9%、Q3 EPS YoY +112.5%。弱點：12-11 下跌、月線季線之下；大盤恐慌'),
 new('3023','信邦','連接器（industry_chains AI tier_2）','AI晶片高階測試與先進製程設備',296.5,76,
   dict(時事=18,法人=6,產業=14,技術=12,價格位置=13,動能=10,EPS=3),
   '真連買 3 天、10 日 9 買 1 賣累計 +3,482 張、近 5 日外資 +365 張；反轉 L0；月線季線之上；11 月營收 YoY +35.3%、Q3 EPS YoY +24.3%。弱點：12-11 僅買超 35 張、不在 TOP50；今日資料源無提及'),
]
t={"date":T,"version":"v8.3.11","phase":"before_market","settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"恐慌","score":-6,"defense_ratio":"60-75%","taiex_prev_close":36814.39,"taiex_as_of":"2026-12-11","vix":23.25,"sox_pct":4.24,"nasdaq_pct":1.09},
 "recommendations":recs,"carry_over":[x['stock_code'] for x in cos],"carry_over_recommendations":cos,
 "opening_exits_today":[dict(x) for x in prev['tomorrow_opening_exits']],"tomorrow_opening_exits":[],"track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],
 "pending_review":[],
 "not_recommended_reasons":{"2892":"第一金 94 分但近 5 日外資 -44K、真連買 2 天","2886":"兆豐金 89 分（訊號A L3）但近 5 日外資 -5,543 張；12-15 法說","2383":"台光電 84 分但外資賣、10 日累計負","6213":"聯茂為處置股（禁止進場）","2345":"智邦未過法人現身門檻、外資 5 日賣","2355":"敬鵬累計負、反轉狀態不明、注意股"}}
json.dump(t,open(f'data/tracking/tracking_{T}.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
for r in cos+recs: print(r['stock_code'],r['recommend_date'],r['recommend_price'],r['target_price'],r['stop_loss'])
