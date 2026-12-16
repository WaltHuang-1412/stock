import json
D='2026-12-16'
T=f'data/tracking/tracking_{D}.json'
load=lambda p:json.load(open(p,encoding='utf-8'))
dump=lambda o,p:json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
close={"9933":53.0,"4904":104.0,"2412":173.5,"3045":129.5,"2382":264.0,"3023":274.5,"3661":4495.0,"3044":495.0,"2501":21.35}
settle={
 "3661":dict(name="世芯-KY",rd="2026-12-15",price=4040.0,res="success",px=4495.0,ret=11.26,days=1,
   note="收盤 4495 ≥ 目標 4363.2（到目標價）",by="settlement_checker 目標價"),
 "2382":dict(name="廣達",rd="2026-12-10",price=268.5,res="fail",px=264.0,ret=-1.68,days=4,
   note="鐵律①觸及停損：盤中最低 253.5 低於停損 255.07（12:42 盤中已決出場），依規定以收盤價 264.0 入帳",by="鐵律①觸及停損價（盤中）")}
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
"9933":"D0；收 53.0（+2.5%）；今日 +475 張、真連買 10 天、L1（買超減速）→ 續抱",
"4904":"D0；收 104.0（-3.3%）；今日 -1,906 張 L4（佔日均量 35.3%）→ 12-17 開盤出場",
"2412":"D6；今日 +1,147 張、真連買 10 天、L1 → 續抱不加碼",
"3045":"D4；今日 +1,716 張、真連買 3 天、L1 → 續抱不加碼",
"3044":"D2；今日 +138 張、真連買 6 天、L0 → 續抱不加碼",
"3023":"D2；今日 -94 張 L4（佔日均量 7.1% <8%、10 日累計 +2,427）→ 待複核；距停損 2.8%",
"2501":"D7；今日 +73 張、真連買 10 天、L1 → 續抱不加碼",
"3661":"已結算（success）","2382":"已結算（fail，停損）"}
days={"9933":0,"4904":0,"2412":6,"3045":4,"3044":2,"3023":2,"2501":7,"3661":1,"2382":4}
for lst in (t['recommendations'],t['carry_over_recommendations']):
    for r in lst:
        c=r['stock_code']; px=close[c]
        r.update(actual_close=px,close_price=px,return_pct=round((px/r['recommend_price']-1)*100,2),holding_status=status[c],
                 holding_days=days[c],holding_days_label=f'D{days[c]}/10')
        if c in settle:
            s=settle[c]; r.update(result=s['res'],settled_date=D,settled_price=px)
            r['success_note' if s['res']=='success' else 'fail_reason']=s['note']
t['pending_review']=[dict(stock_code="3023",stock_name="信邦",recommend_date="2026-12-14",ratio_pct=7.1,cum10=2427,
  note="v8.3.3 待複核：12-17 12:30 與盤後各複核一次，兩次皆 ≥5% 才於次一交易日開盤出場；12:30 複核時 12-17 T86 未公布，與本次同源。停損 266.85 不受此保護")]
ex=lambda c,n,cat,why:dict(stock_code=c,stock_name=n,category=cat,reason=why)
t['tomorrow_opening_exits']=[
 ex("4904","遠傳","追蹤股（鐵律③法人反轉 L4）","12-16 賣超 -1,906 張佔 5 日均量 35.3%（≥8%）"),
 ex("6770","力積電","持倉（已決事項）","鐵律① 收 47.3<停損 73.26"),
 ex("2337","旺宏","持倉（已決事項）","鐵律① 收 60.8<停損 147.6"),
 ex("2313","華通","持倉（已決事項）","鐵律① 收 174.0<停損 235.98；今日 L4（18.8%）"),
 ex("3090","日電貿","持倉（已決事項）","鐵律① 收 109.5<停損 256.5"),
 ex("1301","台塑","持倉（已決事項）","11-06 出場決議；盤中最低 50.5 曾觸及停損 54.08，收 54.2；今日 L4（12.1%）"),
 ex("4938","和碩","持倉（已決事項）","11/12 已決維持；收 79.8>停損 76.5"),
 ex("2330","台積電零股","持倉（已決事項）","L3/L4 已決沿用；今日 L3")]
t['tomorrow_recommendations']=[]
t['yesterday_verification']=dict(settled=list(settle),results=[dict(stock_code=c,result=s['res'],return_pct=s['ret'],close_price=s['px']) for c,s in settle.items()])
t['after_market_prices']=dict(date=D,TAIEX=36866.52,**close,**{"6770":47.3,"2337":60.8,"2313":174.0,"3090":109.5,"1301":54.2,"4938":79.8,"2330":2020.0})
t['data_quality_after']=dict(t86="2026-12-16（當日初版，之後可能修訂；16:33 快取落檔 15,093 筆）",note="chip_analysis 以包裝從今日起算；候選池 133 檔；重跑輸出另存 _after/")
t['after_note']="12-16 盤後：結算 2 筆（3661 success +11.26%、2382 fail -1.68%）；4904 次日出場、3023 待複核；明日新推薦 0 檔"
dump(t,T)
