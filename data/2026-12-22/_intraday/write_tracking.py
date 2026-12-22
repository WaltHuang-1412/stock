import json
D='data/2026-12-22/_intraday/'
px=json.load(open(D+'px2.json',encoding='utf-8'))
f='data/tracking/tracking_2026-12-22.json'
t=json.load(open(f,encoding='utf-8'))
dd={'2412':10,'3045':8,'3023':6,'2332':2}
st={'2412':'續抱；今日 D10 到期，盤後以收盤價對 166.0 結算（盤中不結算）；法人真連買 10 天、L0',
    '3045':'續抱不加碼；跌破 MA5/MA10（exit_signal_checker 建議減碼屬技術面提示，非鐵律），法人真連買 6 天、L0',
    '3023':'續抱；今日 +8.0% 回到推薦價之上，L0、真連買 3 天',
    '2332':'續抱；L0、真連買 6 天；exit_signal_checker「5日高點回落 -5.0%」屬技術面提示，非鐵律'}
for r in t['carry_over_recommendations']:
    c=r['stock_code']; p=px[c]
    r['intraday_price']=p['price']; r['intraday_time']='2026-'+p['time']
    r['intraday_day_change_pct']=p['chg_pct']
    r['intraday_return_pct']=round((p['price']-r['recommend_price'])/r['recommend_price']*100,2)
    r['holding_days']=dd[c]; r['holding_days_label']=f'D{dd[c]}/10'
    r['holding_days_note']='settlement_checker 12-22 盤中輸出（含今日）'
    r['intraday_status']=st[c]; r['result']='holding'
t['phase']='intraday'
t['track_b_recommendations']=[]
obs=t.get('track_b_observations',[])
obs+=[{'stock_code':'2634','stock_name':'漢翔','source':'intraday','note':'偵測器強訊號65、L0、動能-59.4%、真連買3天；今日+3.8%≥3% 已反映，且外資近5日 -19 張（篩選②未過），不評分'},
      {'stock_code':'3047','stock_name':'訊舟','source':'intraday','note':'偵測器強訊號60、L0、動能-0.5%、真連買6天、外資近5日+761張；今日+4.8%≥3% 已反映，不評分'}]
t['track_b_observations']=obs
tw=38715.29; pc=39520.69
t['intraday_review']={'time':'2026-12-22 12:54（Yahoo regularMarketPrice）','taiex':tw,'taiex_chg_pct':round((tw-pc)/pc*100,2),
 'exit_signals':'無觸及停損／2日累計-10%／新增 L3-L4','pending_review':[],'track_b_new':0,
 'd10_today':['2412 中華電：盤後以收盤對 166.0 結算'],
 'holdings_stop_check':{c:{'price':px[c]['price']} for c in ['6770','2337','2313','3090','1301','4938','2330']},
 'detector':'原腳本僅取得 49/741 檔行情（強訊號 3 檔）；補價重跑 681 檔、強訊號 22 檔，全數不過硬性門檻',
 'preflight':'ERROR「L4 未出場 8422」為候選池誤報（8422 可寧衛* 非追蹤股亦非持倉）'}
json.dump(t,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok',t['intraday_review']['taiex_chg_pct'])
