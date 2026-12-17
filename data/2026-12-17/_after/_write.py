import json
D='2026-12-17'
T=f'data/tracking/tracking_{D}.json'
load=lambda p:json.load(open(p,encoding='utf-8'))
dump=lambda o,p:json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
close={"9933":55.4,"4904":103.0,"2412":171.0,"3045":127.0,"2382":270.5,"3023":284.5,"3044":534.0,"2501":21.4}
settle={
 "3044":dict(name="健鼎",rd="2026-12-14",price=482.0,res="success",px=534.0,ret=10.79,days=3,
   note="收盤 534.0 ≥ 目標 520.6（到目標價）",by="settlement_checker 目標價"),
 "4904":dict(name="遠傳",rd="2026-12-16",price=107.5,res="fail",px=103.0,ret=-4.19,days=1,
   note="鐵律③法人反轉 L4：12-16 賣超 -1,906 張佔 5 日均量 35.3%，12-17 開盤出場已決；依規定以當日收盤價 103.0 入帳",by="鐵律③法人反轉（已決事項）")}
for code,s in settle.items():
    p=f"data/tracking/tracking_{s['rd']}.json"; src=load(p); n=0
    for r in src['recommendations']:
        if r['stock_code']==code:
            r.update(result=s['res'],actual_close=s['px'],close_price=s['px'],settled_date=D,settled_price=s['px'],
                     return_pct=s['ret'],holding_days=s['days'],holding_days_label=f"D{s['days']}/10",sync_note=f'{D} 盤後回寫')
            r['success_note' if s['res']=='success' else 'fail_reason']=s['note']; n+=1
    assert n==1,(code,n); dump(src,p); print('回寫',p,code)
t=load(T); t['phase']='after_market'
t['removed_stocks']=[dict(stock_code=c,stock_name=s['name'],recommend_date=s['rd'],recommend_price=s['price'],result=s['res'],
  settled_date=D,settled_price=s['px'],actual_close=s['px'],return_pct=s['ret'],holding_days=s['days'],removal_reason=s['note'],settled_by=s['by']) for c,s in settle.items()]
status={
"2382":"D0；收 270.5（+2.5%）；今日 +1,148 張、真連買 9 天、L0 → 續抱",
"9933":"D1；收 55.4（+7.2%），距目標 55.8 僅 0.7%；今日買超、L1 → 續抱，收盤≥55.8 即結算",
"2412":"D7；今日買超、L1（買超減速）→ 續抱不加碼",
"3045":"D5；收 127.0（-0.4%）；L1（買超減速）→ 續抱不加碼",
"3023":"D3；收 284.5（-4.0%）；今日 +572 張、L1；待複核②降級 → 維持追蹤，距停損 266.85 仍 6.2%",
"2501":"D8；收 21.4（-1.1%）；今日賣超 -261 張佔日均量 9.2%（≥8%）L4 → 12-18 開盤出場",
"3044":"已結算（success）","4904":"已結算（fail，鐵律③）"}
days={"2382":0,"9933":1,"2412":7,"3045":5,"3023":3,"2501":8,"3044":3,"4904":1}
for lst in (t['recommendations'],t['carry_over_recommendations']):
    for r in lst:
        c=r['stock_code']; px=close[c]
        r.update(actual_close=px,close_price=px,return_pct=round((px/r['recommend_price']-1)*100,2),holding_status=status[c],
                 holding_days=days[c],holding_days_label=f'D{days[c]}/10')
        if c in settle:
            s=settle[c]; r.update(result=s['res'],settled_date=D,settled_price=px)
            r['success_note' if s['res']=='success' else 'fail_reason']=s['note']
t['pending_review']=[]
t['pending_review_resolved']=[dict(stock_code="3023",stock_name="信邦",note="12-17 盤後複核②：T86 12-17 公布（+572 張），反轉降為 L1，不成立兩次≥5% → 維持追蹤、不出場；停損 266.85 仍有效")]
ex=lambda c,n,cat,why:dict(stock_code=c,stock_name=n,category=cat,reason=why)
t['tomorrow_opening_exits']=[
 ex("2501","國建","追蹤股（鐵律③法人反轉 L4）","12-17 賣超 -261 張佔日均量 9.2%（≥8%，不適用待複核）；10 日累計 +4,134 張為正；D8/10"),
 ex("6770","力積電","持倉（已決事項）","鐵律① 收 49.0<停損 73.26"),
 ex("2337","旺宏","持倉（已決事項）","鐵律① 收 63.5<停損 147.6"),
 ex("2313","華通","持倉（已決事項）","鐵律① 收 186.0<停損 235.98；今日 L4（23.3%）"),
 ex("3090","日電貿","持倉（已決事項）","鐵律① 收 117.0<停損 256.5"),
 ex("1301","台塑","持倉（已決事項）","11-06 出場決議；收 57.6>停損 54.08（未觸發）；10 日累計為負"),
 ex("4938","和碩","持倉（已決事項）","11/12 已決維持；收 81.5>停損 76.5"),
 ex("2330","台積電零股","持倉（已決事項）","L3/L4 已決沿用；今日反轉掃描為「狀態不明」（累計 -45,734 張）")]
t['tomorrow_recommendations']=[dict(stock_code="2332",stock_name="友訊",industry="網通設備／光通訊（industry_chains 待審區，產業邏輯以 13 計）",
  recommend_price=18.95,target_price=20.47,stop_loss_pct=-10,stop_loss=17.06,settlement_days=10,position="5%",track="A",score=78,
  score_breakdown={"時事":21,"法人":15,"產業":13,"技術":11,"價格位置":13,"EPS":5,"營收":0,"外資持股比":0},
  entry_rule="開盤高於 19.52（+3%）不追；低於 17.06 不進場",
  reason="12-17 外資買超 +2,654 張（三大法人 +2,711 張），真連買 4 天、近 5 日外資 +4,361 張，反轉 L0、動能 +20%；對應光通訊（超強催化，台鋼集團攜工研院切入 AI 光通訊）；Q3 EPS YoY +750%（低基期 0.17 元）；月季線雙上。弱點：投信未參與、11 月營收 YoY -6.7%、兩日已漲 8.6%、題材量產在 2027 年、大盤仍為「恐慌」局勢")]
t['yesterday_verification']=dict(settled=list(settle),results=[dict(stock_code=c,result=s['res'],return_pct=s['ret'],close_price=s['px']) for c,s in settle.items()])
t['after_market_prices']=dict(date=D,TAIEX=38267.23,**close,**{"6770":49.0,"2337":63.5,"2313":186.0,"3090":117.0,"1301":57.6,"4938":81.5,"2330":2090.0})
t['data_quality_after']=dict(t86="2026-12-17（當日初版，16:31 後落檔 16,421 筆；之後可能修訂）",note="chip_analysis 以包裝從今日起算；候選池 68 檔；重跑輸出另存 _after/；盤前 revenue/eps/foreign/price_position/stock_dossier/institutional_top50 JSON 已備份 _after/_bak_*")
t['after_note']="12-17 盤後：結算 2 筆（3044 success +10.79%、4904 fail -4.19%）；2501 次日開盤出場；3023 複核②降級維持追蹤；明日新推薦 1 檔（2332 友訊 78 分）"
dump(t,T)
