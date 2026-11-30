import json
D='2026-11-30'
prev=json.load(open('data/tracking/tracking_2026-11-27.json',encoding='utf-8'))
pc={r['stock_code']:r for r in prev['recommendations']+prev['carry_over_recommendations']}
rec={"stock_code":"2610","stock_name":"華航","industry":"航空","recommend_price":21.6,"target_price":23.33,"stop_loss_pct":-10,"stop_loss":19.44,
 "settlement_days":10,"position":"5-10%","score":94,"result":"holding","holding_days":0,"holding_days_label":"D0/10",
 "entry_rule":"參考 11-27 收盤；開盤高於 22.25（+3%）不追；開盤低於停損價 19.44 不進場",
 "score_breakdown":{"時事":20,"法人":13,"產業":16,"技術":12,"價格位置":8,"動能":10,"營收":0,"EPS":5,"外資持股比":0,"訊號A":10},
 "reason":"11-27 三大法人 +1,938 張（外資 -538、投信 +2,600）；10 日累計 +76K 張（外資 +65K、投信 +12K）、8 買 2 賣、真連買 1 天；近 5 日 +34K（外資 +23K、投信 +10K）；反轉 L0、動能 -16.3%(+10)；訊號A L2(+10)；Q3 EPS 0.72 元年增 +46.9%、毛利率季增 +6.3pp(+5)；10 月營收年增 +22.4%（回檔不足不加分）；中東超強鏈今日方向「燃料供應危機緩解」、華航標↑；MA20 -1.9%／MA60 +3.3%、5 日 +1.4%。弱點：11-27 才依 L4 鐵律出場（11-19 推薦、-5.68%）；真連買僅 1 天、11-26 爆量賣超 -5,380 張、11-27 外資仍賣；94 分中 25 分來自加減分；催化對齊為流程判讀（11-27 判未對齊）；外資持股比資料停在 11-23"}
def carry(code,note):
    r=dict(pc[code])
    for k in ('intraday_price','intraday_pct_vs_recommend','intraday_time','intraday_status','return_pct','change_percent','holding_status','actual_close','close_price'):
        r.pop(k,None)
    r.setdefault('recommend_date', '2026-11-27')
    r['result']='holding'; r['note']=note
    return r
c2412=carry('2412','⏳沿用進行中追蹤 D5/10（settlement_checker 輸出），維持原進場價 166.0／停損 149.4，不重複建倉；續抱不加碼')
c2412['holding_days']=5; c2412['holding_days_label']='D5/10'
c2880=carry('2880','⏳沿用 D0/10（settlement_checker 輸出）；已決：今日開盤出場（11-27 L4），收盤價結算')
c2603=carry('2603','⏳沿用 D0/10（settlement_checker 輸出）；已決：今日開盤出場（11-27 L4），收盤價結算')
for r in (c2880,c2603): r['holding_days']=0; r['holding_days_label']='D0/10'
exits=[dict(x) for x in prev['tomorrow_opening_exits']]
for x in exits: x['status']='已決事項（11-27 定案），原樣沿用、未重評'
mr=json.load(open(f'data/{D}/market_regime.json',encoding='utf-8'))
t={"date":D,"version":"v8.3.11","phase":"before_market","settings":{"stop_loss_pct":-10,"settlement_days":10},
"market_context":{"regime":mr['regime'],"score":mr['score'],"defense_ratio":mr['stock_defense_ratio'],"taiex_1127_close":39308.08,"taiex_1127_pct":0.4,
 "vs_ma240_pct":-0.86,"vs_ma20_pct":-3.8,"vix":23.81,"foreign_1127_net_100m":-296.28,"total_inst_1127_net_100m":-213.04,"us_session":"2026-11-27（提早收盤）","bubble_stage":"惡化"},
"recommendations":[rec],"carry_over":["2412"],"carry_over_recommendations":[c2412,c2880,c2603],"opening_exits_today":exits,
"track_b_recommendations":[],"stale_series":["2867 三商壽（併購停牌，序列查詢失敗，凍結判定）"],
"watchlist":[
 {"stock_code":"2891","stock_name":"中信金","score":92,"reason":"通過三篩；11-30 15:00 法說，當天不開新倉；營收兩資料源衝突"},
 {"stock_code":"2317","stock_name":"鴻海","score":92,"reason":"外資5日賣超、反轉狀態不明"},
 {"stock_code":"1101","stock_name":"台泥","score":92,"reason":"催化未對齊（所屬主題中度、標→）"},
 {"stock_code":"6505","stock_name":"台塑化","score":87,"reason":"外資5日賣超；11-30 14:30 法說"},
 {"stock_code":"2353","stock_name":"宏碁","score":87,"reason":"催化未對齊、反轉狀態不明"},
 {"stock_code":"3481","stock_name":"群創","score":69,"reason":"通過三篩但未達 70"},
 {"stock_code":"6412","stock_name":"群電","score":55,"reason":"通過三篩但未達 70"},
 {"stock_code":"2371","stock_name":"大同","score":42,"reason":"超強催化覆寫成立但未達 70"}],
"not_recommended_reasons":{"2891":"今日法說","2317":"②外資5日賣超;③非L0","1101":"①催化未對齊","6505":"②外資5日賣超;今日法說","2353":"①;③非L0","2027":"①;②","9945":"①催化未對齊","5880":"①催化未對齊;今日法說","2883":"②外資5日賣超"},
"data_quality":{"t86":"2026-11-27（11-30 重抓修訂版；12,247 筆中 9 筆合計有變動、新增 5 筆；本次推薦、追蹤與持倉僅 2330 台積電 -7,136→-7,207）",
 "revenue_month":"2026-10","eps":"2026-09-30（2881、2882、2887 停在 06-30，EPS 視為 0）","foreign_ratio":"2026-11-23～11-27",
 "script_fix":"本次未修改 scripts","conflict":"2891 中信金營收：check_revenue_yoy 10 月年增 -27.2%，market_intelligence 表列 +12.8%"},
"preflight_notes":"缺檔 8 項為分析前正常狀態（已補齊）；daily.sh 字面比對誤報（已知）；軌道B 深度展開缺席警告（本日已展開）"}
# EPS 停在上一季者歸零已由評分腳本處理
json.dump(t,open(f'data/tracking/tracking_{D}.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok')
