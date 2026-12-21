import json
D='data/2026-12-21/_intraday/'
px=json.load(open(D+'px2.json',encoding='utf-8'))
f='data/tracking/tracking_2026-12-21.json'
t=json.load(open(f,encoding='utf-8'))
dd={'2412':9,'3045':7,'3023':5,'2382':2,'2332':1,'4906':1}
st={'2412':'續抱；無出場訊號，法人真連買 10 天；12-22 為 D10',
    '3045':'續抱不加碼；跌破 MA5/MA10（exit_signal_checker 建議減碼屬技術面提示，非鐵律），法人真連買 5 天、L0',
    '3023':'續抱盯停損 266.85；L0、真連買 2 天',
    '2382':'續抱；盤中 287.5 已高於目標 285.1，收盤仍≥285.1 則盤後結算 success（盤中不結算）',
    '2332':'續抱；L0、真連買 5 天',
    '4906':'續抱；盤中漲停 36.1 已高於目標 35.96，收盤仍≥35.96 則盤後結算 success（盤中不結算）'}
for r in t['carry_over_recommendations']:
    c=r['stock_code']; p=px[c]
    r['intraday_price']=p['price']; r['intraday_time']='2026-'+p['time']
    r['intraday_day_change_pct']=p['chg_pct']
    r['intraday_return_pct']=round((p['price']-r['recommend_price'])/r['recommend_price']*100,2)
    r['holding_days']=dd[c]; r['holding_days_label']=f'D{dd[c]}/10'
    r['holding_days_note']='settlement_checker 12-21 盤中輸出（含今日）'
    r['intraday_status']=st[c]; r['result']='holding'
t['phase']='intraday'
t['track_b_recommendations']=[]
obs=t.get('track_b_observations',[])
obs+=[{'stock_code':'2356','stock_name':'英業達','source':'intraday','note':'硬性門檻皆過（L0、動能+6.3%、真連買3天、今日+1.7%），但估分 66<75 且催化未對齊（topic 標↓）'},
      {'stock_code':'5876','stock_name':'上海商銀','source':'intraday','note':'L0、動能-76%，估分 67<75；金控題材僅中度'},
      {'stock_code':'9921','stock_name':'巨大','source':'intraday','note':'偵測器強訊號75；5日+15.9% 已大漲不評分、10日法人累計僅+191張、外資近5日-4張；今日爆量下跌-3.0%'},
      {'stock_code':'3062','stock_name':'建漢','source':'intraday','note':'偵測器強訊號60；今日+4.8%≥3% 且5日+13.8% 已大漲，不評分'}]
t['track_b_observations']=obs
t['intraday_review']={'time':'2026-12-21 12:32（Yahoo regularMarketPrice）','taiex':39579.71,'taiex_chg_pct':round((39579.71-38437.38)/38437.38*100,2),
 'exit_signals':'無觸及停損／2日累計-10%／新增 L3-L4','pending_review':[],'track_b_new':0,
 'intraday_above_target':['2382 廣達 287.5≥285.1','4906 正文 36.1≥35.96'],
 'holdings_stop_check':{c:{'price':px[c]['price']} for c in ['6770','2337','2313','3090','1301','4938','2330']},
 'detector':'原腳本僅取得 46/691 檔行情；強訊號 9921 巨大、3062 建漢皆不過篩選'}
json.dump(t,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok',t['intraday_review']['taiex_chg_pct'])
