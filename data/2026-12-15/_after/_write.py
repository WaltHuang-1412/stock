import json
T='data/tracking/tracking_2026-12-15.json'
S='data/tracking/tracking_2026-12-07.json'
close={"1229":40.9,"2501":21.6,"2412":172.5,"3045":131.0,"2382":258.5,"3044":474.5,"3023":278.0,"3661":4090.0,"6770":44.2,"2337":56.6,"2313":167.0,"3090":105.0,"1301":54.1,"4938":78.8,"2330":2000.0}
# 1) source file
s=json.load(open(S,encoding='utf-8'))
for r in s['recommendations']:
    if r['stock_code']=='1229':
        r.update({"result":"success","actual_close":40.9,"close_price":40.9,"settled_date":"2026-12-15","settled_price":40.9,"return_pct":1.24,"holding_days":6,"holding_days_label":"D6/10",
          "success_note":"鐵律③法人反轉出場（12-14 L4 賣超 -294 張佔 5 日均量 9.0%，已決 12-15 開盤出場）；依規定以當日收盤 40.9 入帳（開盤價 41.0 計 +1.49%）。今日 T86 回補 +533 張（出場決議已定，不重評）",
          "sync_note":"12-15 盤後回寫"})
json.dump(s,open(S,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
# 2) today's tracking
t=json.load(open(T,encoding='utf-8'))
t['phase']='after_market'
rem={"stock_code":"1229","stock_name":"聯華","recommend_date":"2026-12-07","recommend_price":40.4,"result":"success","settled_date":"2026-12-15","settled_price":40.9,"actual_close":40.9,"return_pct":1.24,"holding_days":6,
 "removal_reason":"法人反轉出場：12-14 L4（賣超 -294 張佔 5 日均量 9.0%，≥8% 立即出場）已決，12-15 開盤出場；收盤價入帳 40.9（開盤價 41.0 計 +1.49%）。12-15 T86 回補 +533 張，決議不重評",
 "settled_by":"鐵律③法人反轉 L4（已決事項）"}
t['removed_stocks']=[rem]
def upd(lst):
    for r in lst or []:
        c=r['stock_code']
        if c in close and r.get('recommend_price'):
            r['actual_close']=close[c]; r['close_price']=close[c]
            r['return_pct']=round((close[c]/r['recommend_price']-1)*100,2)
upd(t.get('recommendations')); upd(t.get('carry_over_recommendations'))
hs={"3661":"D0；收 4090（+1.2%）；今日 +59 張、反轉 L0 → 續抱",
"2501":"D6；今日 +153 張、真連買 9 天、L0 → 續抱不加碼",
"2412":"D5；今日 +8,034 張、真連買 10 天、L1（買超減速）→ 續抱不加碼",
"3045":"D3；今日 +1,484 張、真連買 2 天、L1（買超減速）→ 續抱不加碼",
"2382":"D3；今日 +466 張、真連買 7 天、L0；距停損 255.07 僅 1.4% → 最高警戒",
"3044":"D1；今日 +213 張、真連買 5 天、L0 → 續抱不加碼",
"3023":"D1；今日 +21 張、真連買 5 天、L0；收 278（-6.2%），距停損 266.85 僅 4.0% → 最高警戒"}
for lst in (t.get('recommendations'),t.get('carry_over_recommendations')):
    for r in lst or []:
        if r['stock_code'] in hs: r['holding_status']=hs[r['stock_code']]
t['after_market_prices']=dict(date="2026-12-15",**close,TAIEX=None)
t['data_quality_after']={"t86":"2026-12-15（當日初版，之後可能修訂；16:31 已公布）","note":"chip_analysis 以包裝改從今日起算；候選池 179 檔含 TOP50；預測工具輸出另存 _after/"}
t['yesterday_verification']={"settled":["1229"],"results":[{"stock_code":"1229","result":"success","return_pct":1.24,"close_price":40.9}]}
t['tomorrow_recommendations']=[]
ex=lambda c,n,cat,why:{"stock_code":c,"stock_name":n,"category":cat,"reason":why}
t['tomorrow_opening_exits']=[
 ex("6770","力積電","持倉（已決事項）","鐵律① 12-15 收 44.2<停損 73.26；今日 L4（賣超 -3,213 張佔 7.3%）"),
 ex("2337","旺宏","持倉（已決事項）","鐵律① 12-15 收 56.6<停損 147.6；今日 L4（19.2%）"),
 ex("2313","華通","持倉（已決事項）","鐵律① 12-15 收 167.0<停損 235.98、2 日累計 -18.2%；今日 L4（15.0%）"),
 ex("3090","日電貿","持倉（已決事項）","鐵律① 12-15 收 105.0<停損 256.5（已決沿用）；12-14 L4，今日 L1"),
 ex("1301","台塑","持倉（已決事項）","11-06 出場決議（已決沿用）；今日 L4（賣超 -5,222 張佔 20.8%）；收 54.1 僅高於停損 54.08 0.04%"),
 ex("4938","和碩","持倉（已決事項）","11/12 已決維持；收 78.8>停損 76.5（距 3.0%）；今日 L0"),
 ex("2330","台積電零股","持倉（已決事項）","L3/L4 已決沿用；今日 L4（賣超 -8,892 張佔 30.7%）")]
t['stale_series']=[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}]
t['not_recommended_reasons']=t.get('not_recommended_reasons')
t['after_note']="12-15 盤後：結算 1 筆（1229 聯華 success +1.24%）；明日新推薦 0 檔"
json.dump(t,open(T,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
