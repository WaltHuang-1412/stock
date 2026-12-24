import json
D='data/2026-12-24/_intraday/'
px=json.load(open(D+'px2.json',encoding='utf-8'))
f='data/tracking/tracking_2026-12-24.json'
t=json.load(open(f,encoding='utf-8'))
dd={'2412':1,'3045':10,'3023':8}
st={'2412':'續抱；無觸停損、2 日累計 -1.74%、反轉重掃籌碼健康（12-23 +3,581 張、真連買 10 天）；exit_signal_checker 均線提示非鐵律',
    '3045':'續抱不加碼；今日 D10 到期，盤後以收盤對 127.5 結算（盤中 125.5 低於推薦價，收盤 ≤127.5 即判失敗）；L0、真連買 8 天',
    '3023':'續抱；12:10 報 319.5（距目標 320.2 僅 0.2%），12:26 回到 314.5；收盤 ≥320.2 才於盤後結算成功；L0、真連買 5 天；自 5 日高點 346.5 回落'}
for r in t['recommendations']+t['carry_over_recommendations']:
    c=r['stock_code']; p=px[c]
    r['intraday_price']=p['price']; r['intraday_time']='2026-'+p['time']
    r['intraday_day_change_pct']=p['chg_pct']
    r['intraday_return_pct']=round((p['price']-r['recommend_price'])/r['recommend_price']*100,2)
    r['holding_days']=dd[c]; r['holding_days_label']=f'D{dd[c]}/10'
    r['holding_days_note']='settlement_checker 12-24 盤中輸出（含今日）'
    r['intraday_status']=st[c]; r['result']='holding'
    assert abs(r['stop_loss']-round(r['recommend_price']*(1+r['stop_loss_pct']/100),2))<0.011, c
t['phase']='intraday'
t['track_b_recommendations']=[]
obs=t.get('track_b_observations',[])
def P(c): return px[c]['price'],px[c]['chg_pct']
obs+=[{'stock_code':'2353','stock_name':'宏碁','source':'intraday','note':'盤前 87 分；今日 %s（%+.2f%%）未反映；L0、真連買 4 天、外資近 5 日約 +10K；11 月營收年增 +24.3%%（回檔不足不加分）、外資持股比週變化 -0.08%%（不調整）；篩選①催化對齊未過（僅🟢中度 AI PC），與盤前判定一致，不推薦'%P('2353')},
      {'stock_code':'4958','stock_name':'臻鼎-KY','source':'intraday','note':'盤前 96 分；今日 %s（%+.2f%%）；2 日累計 -5.57%%（12-22 收 278.5 起算）已回到 -10%% 以內，但盤前所訂重評條件之二「近 5 日三大合計轉正」未成立（仍 -3,271 張，12-24 T86 未公布）；外資持股比週減 -0.38%%（-3）；續觀察'%P('4958')},
      {'stock_code':'1216','stock_name':'統一','source':'intraday','note':'盤前 79 分；今日 %s（%+.2f%%）；L0、真連買 4 天；營收年增 +6.4%%（不調整）、持股比 +0.09%%（不調整）；篩選①未過（無對應催化），不推薦'%P('1216')},
      {'stock_code':'2887','stock_name':'台新新光金','source':'intraday','note':'盤前 62 分 <75；今日 %s（%+.2f%%）；真連買 1 天；營收連 3 月年減（-5）；不推薦'%P('2887')},
      {'stock_code':'3665','stock_name':'貿聯-KY','source':'intraday','note':'盤前 63 分（已含營收 +5、EPS +5）<75；今日 %s（%+.2f%%）；2 日累計 -9.09%%；當日時事無提及；不推薦'%P('3665')}]
obs.append({'stock_code':'4569','stock_name':'六方科-KY','source':'intraday','note':'偵測器強訊號 60；L0、真連買 3 天、動能 -78.9%、5 日 -3.9%；10 日累計僅 +23 張、不在 TOP50、無對應催化；時事10/法人5/產業6/技術12/價位6=39，動能 +15、偵測器 +5 → 59 分 <75，不推薦'})
t['track_b_observations']=obs
tw=38081.97; pc=37271.13
t['intraday_review']={'time':'2026-12-24 12:26（Yahoo regularMarketPrice）','taiex':tw,'taiex_chg_pct':round((tw-pc)/pc*100,2),
 'exit_signals':'無新增：無觸及停損／2 日累計 -10%／新增 L3-L4（追蹤 3 檔 2 日累計最差 2412 中華電 -1.74%）',
 'pending_review':[],'track_b_new':0,
 'd10_today':['3045 台灣大：今日 D10 到期，盤後以收盤對 127.5 結算；settlement_checker 盤中以盤中價 125.5 列「應結算 fail」，依規定等收盤價'],
 'near_target':['3023 信邦：12:10 報 319.5、12:26 報 314.5，目標 320.2；收盤 ≥320.2 才結算'],
 'holdings_stop_check':{c:{'price':px[c]['price'],'chg_pct':px[c]['chg_pct']} for c in ['6770','2337','2313','3090','1301','4938','2330']},
 'detector':'原腳本僅取得 26/391 檔行情（強訊號 2 檔：1402 遠東新、7732 金興精密）；補價重跑 331 檔、訊號 37 檔、強訊號 14 檔；合計 15 檔強訊號：13 檔被硬性門檻排除、3023 信邦為追蹤股、4569 六方科-KY 評 59 分 <75',
 'preflight':'ERROR「L4 未出場 17 檔」為掃描盤前候選池之誤報：追蹤 3 檔（2412／3045／3023）皆不在其中；2330 台積電零股、2337 旺宏、2313 華通為持倉且已列已決出場事項；其餘 14 檔非追蹤亦非持倉'}
json.dump(t,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok',t['intraday_review']['taiex_chg_pct'],[(r['stock_code'],r['intraday_return_pct']) for r in t['recommendations']+t['carry_over_recommendations']])
