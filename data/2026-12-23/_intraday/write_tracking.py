import json
D='data/2026-12-23/_intraday/'
px=json.load(open(D+'px2.json',encoding='utf-8'))
f='data/tracking/tracking_2026-12-23.json'
t=json.load(open(f,encoding='utf-8'))
dd={'2412':0,'3045':9,'3023':7,'2332':3}
st={'2412':'續抱；D0 不判定。法人真連買 10 天、L0；現價低於 MA5 171.80／MA10 171.15（exit_signal_checker 技術面提示，非鐵律）',
    '3045':'續抱不加碼；明日 12-24 為 D10 到期日（盤後以收盤對 127.5 結算）；法人真連買 7 天、籌碼健康；低於 MA5／MA10 屬技術面提示',
    '3023':'續抱；盤中 12:10 曾見 323.0（高於目標 320.2），12:36 回到 318.0；結算以收盤價為準，收盤 ≥320.2 才於盤後結算成功；L0、真連買 4 天',
    '2332':'🛑 已決事項：今日開盤出場（12-22 盤後定案，鐵律③ L4，賣超 -1,923 張；盤中重掃佔前 5 日均量 11.4% 仍 ≥8%）；入帳價用今日收盤，盤後同步寫三處'}
for r in t['recommendations']+t['carry_over_recommendations']:
    c=r['stock_code']; p=px[c]
    r['intraday_price']=p['price']; r['intraday_time']='2026-'+p['time']
    r['intraday_day_change_pct']=p['chg_pct']
    r['intraday_return_pct']=round((p['price']-r['recommend_price'])/r['recommend_price']*100,2)
    r['holding_days']=dd[c]; r['holding_days_label']=f'D{dd[c]}/10'
    r['holding_days_note']='settlement_checker 12-23 盤中輸出（含今日）'
    r['intraday_status']=st[c]; r['result']='holding'
t['phase']='intraday'
t['track_b_recommendations']=[]
obs=t.get('track_b_observations',[])
obs+=[{'stock_code':'2634','stock_name':'漢翔','source':'intraday','note':'偵測器強訊號60、L0、真連買4天、外資近5日+5,418張、今日+0.9%；但動能+266.3%>100%（買盤集中近日）、5日+8.2%，硬性門檻未過，不評分。營收11月年增+35.2%（不加分）、外資持股比週增+0.31%（不調整）'},
      {'stock_code':'2945','stock_name':'三商家購','source':'intraday','note':'偵測器強訊號65、L0、5日-0.3%；但10日累計僅+4張、動能+250%>100%，法人買超量微不足道，不評分。營收11月年增+30.0%+回檔-2.3%（+5，未採計因未進評分）'}]
t['track_b_observations']=obs
tw=37503.49; pc=38667.49
t['intraday_review']={'time':'2026-12-23 12:37（Yahoo regularMarketPrice）','taiex':tw,'taiex_chg_pct':round((tw-pc)/pc*100,2),
 'exit_signals':'無新增：無觸及停損／2日累計-10%／新增 L3-L4（追蹤 4 檔 2 日累計最差 2412 中華電 -1.45%）；2332 友訊 L4 為已決事項',
 'pending_review':[],'track_b_new':0,
 'target_touch_intraday':['3023 信邦：12:10 報 323.0 > 目標 320.2，12:36 回 318.0；settlement_checker 盤中以盤中價列「應結算」，依規定等盤後收盤價'],
 'd10_tomorrow':['3045 台灣大：12-24 D10 到期，盤後以收盤對 127.5 結算'],
 'holdings_stop_check':{c:{'price':px[c]['price']} for c in ['6770','2337','2313','3090','1301','4938','2330']},
 'detector':'原腳本僅取得 37/596 檔行情（強訊號 0 檔、中訊號 4 檔）；補價重跑 495 檔、訊號 49 檔、強訊號 21 檔，全數不過硬性門檻',
 'preflight':'ERROR「L4 未出場 15 檔」為掃描盤前候選池之誤報：其中僅 2332 友訊為追蹤股（已列今日開盤出場），其餘 14 檔非追蹤亦非持倉'}
json.dump(t,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok',t['intraday_review']['taiex_chg_pct'],[(r['stock_code'],r['intraday_return_pct']) for r in t['recommendations']+t['carry_over_recommendations']])
