import json
prev=json.load(open('data/tracking/tracking_2026-12-22.json',encoding='utf-8'))
co={r['stock_code']:r for r in prev['carry_over_recommendations']}
def carry(code,days,close,ret,note,reason):
    s=co[code]
    return {k:s[k] for k in ('stock_code','stock_name','industry','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','recommend_date','score')}|{
        'result':'holding','holding_days':days,'holding_days_label':f'D{days}/10','prev_close':close,'return_pct':ret,'reason':reason,
        'note':f"⏳沿用進行中追蹤 D{days}/10（settlement_checker 12-23 盤前輸出），維持原進場價 {s['recommend_price']}／停損 {s['stop_loss']} 不變，不重複建倉"+note}
t={
 'date':'2026-12-23','version':'v8.3.11','phase':'before_market',
 'settings':{'stop_loss_pct':-10,'settlement_days':10},
 'market_context':{'regime':'修正','score':-1,'defense_ratio':'25-40%（MI）；VIX<20 矩陣 0-15%，取保守者','taiex_prev_close':38667.49,'taiex_as_of':'2026-12-22','taiex_chg_pct':-2.16,'vix':17.35,'sox_pct':-4.57,'nasdaq_pct':-1.08,'foreign_net_bn':-158.11,'bubble_stage':'惡化（持平）'},
 'recommendations':[{
   'stock_code':'2412','stock_name':'中華電','industry':'電信（industry_chains 電信 tier_0 電信龍頭）',
   'recommend_price':172.5,'target_price':186.3,'stop_loss_pct':-10,'stop_loss':155.25,'settlement_days':10,
   'position':'10%','track':'A','score':90,'result':'holding','holding_days':0,'holding_days_label':'D0/10',
   'entry_rule':'開盤高於 177.68（+3%）不追；低於 155.25 不進場',
   'score_breakdown':{'時事':16,'法人':18,'產業':16,'技術':11,'價格位置':11,'動能-26.0%':10,'訊號A_L2':10,'EPS':3,'龍頭預警L1_Broadcom':-5},
   'reason':'12-22 三大法人 +1,675 張（外資 +933、投信 +369），TOP50 平均排名 26、買超佔成交 22.7%；真連買 10 天（10 買 0 賣）、10 日累計 +33K 張、近 5 日外資 +7,869 張；反轉 L0；動能 -26.0%（佈局中）；訊號A L2；月線上 +3.2%、季線上 +8.1%；Q3 EPS 年增 +28.7%；11 月營收年增 +8.8%；對應🟡強催化「AI資安」「後量子密碼」（12-23 董事長談 2027 換機潮與資安需求）與🟢防禦輪動；電信模式勝率 71.4%（7 筆，僅標註不加分）；Broadcom -2.71% 龍頭預警 L1 -5。弱點：12-22 才以 D10 到期結算同一檔（166.0→172.5，+3.92%，未達目標）；單日買超由 12-21 的 7,599 張降至 1,675 張、平均排名由 1.5 退至 26；股價連 3 日收 172.5 持平；10 日要漲 8% 對電信股偏高',
   'filters':{'催化對齊':'通過（AI資安／PQC 🟡強，topic_tracker 點名）','外資近5天':'+7,869 張 ≥0 通過','反轉':'L0 通過','法人現身門檻':'在 12-22 TOP50 買超名單，通過','已大漲':'5 日 +0.0%'}
 }],
 'carry_over':['3045','3023','2332'],
 'carry_over_recommendations':[
   carry('3045',8,126.5,-0.78,'','12-22 +3,814 張（外資 +6,347、投信 -2,932）、真連買 7 天、10 日累計 +21.5K、L0；動能 +400% >100% 不加碼；12-24 為 D10 到期日'),
   carry('3023',6,303.0,2.19,'','12-22 +711 張、真連買 4 天、10 日累計 +3,326、L0；12-22 重訊：銅鑼廠機電工程合約（中性偏多）；續抱'),
   carry('2332',2,20.1,6.07,'；🛑 已決事項：今日開盤出場（鐵律③ L4），入帳價用 12-23 收盤','12-22 三大法人 -1,923 張，佔前 5 日均量 16.2% ≥8% → 12-22 盤後定案今日開盤出場；今晨 T86 修訂後張數不變'),
 ],
 'opening_exits_today':[dict(x,status='已決事項，原樣抄入不重評') for x in prev['tomorrow_opening_exits']],
 'track_b_recommendations':[],
 'stale_series':[{'stock_code':'2867','stock_name':'三商壽','note':'序列查詢失敗（併購停牌），凍結判定，不結算，D 不推進'}],
 'pending_review':[],
 'removed_stocks':[],
 'not_recommended_reasons':{
   '1216 統一':'評分 69<70（時事10/法人11/產業14/技術13/價位6＝54；動能 -141% +15）；篩選①未過：當日資料源僅營收表 1 處提及、無對應催化主題；外資近 5 日 +21.6K 與投信 -24.3K 對作、近 5 日三大合計 -665 張；食品內需模式勝率 18.2%（11 筆）另 -5 → 64',
   '1215 卜蜂':'法人現身門檻未過：不在 12-22 TOP50 買超 × 月線乖離 +4.5%（0~+5%）；EPS 連 3 季年減 -5；當日資料源 0 提及',
   '1409 新纖':'篩選①未過（當日 0 提及、無對應催化）；真連買僅 1 天、5 日 +7.3% -10、外資持股比週減 -3；12-22 盤後評 56 分，今日條件未變',
   '4958 臻鼎-KY':'維持觀察：真連買 2 天（未達重評條件 ≥3 天）、近 5 日三大合計 -2,891 張、投信 10 日 -24.9K 與外資 +23.1K 對作；不在 12-22 TOP50；12-22 收 278.5（-5.6%），低於月線 18.3%',
   '8046 南電':'訊號B 通過基礎篩選但 12-22 賣超 -203 張、真連買 0 天、近 5 日三大合計 -999 張（Step 8 動能減弱）；Lam／AMAT 龍頭預警 L2 產業；12-22 處置期滿首日；低於月線 21.8%',
   '3661 世芯-KY':'5 日 +14.1% >10% 已大漲；AMD -5.80% 龍頭預警 L2 -15',
   '3443 創意':'外資近 5 日 -191 張（篩選②未過）；AMD 龍頭預警 L2 -15',
   '1229 聯華':'外資近 5 日 -17,728 張（篩選②未過）',
   '2542 興富發':'外資近 5 日 -8,953 張（篩選②未過）',
   '2610 華航':'外資近 5 日 -14,213 張、12-22 轉賣 -915 張；油價 +2.93% 對航空偏空',
   'TOP50 其餘':'5 日 >10% 已大漲 31 檔；動能 >100% 另 13 檔（2337、3045、2609、1402、2317、6505、6116、6282、2615、2367、2634、9945、6446 等）；10 日累計為負 9904、2374、2413；詳見 _pool_summary.json'
 },
 'track_b_observations':[],
 'tomorrow_opening_exits':[],
}
json.dump(t,open('data/tracking/tracking_2026-12-23.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',len(t['opening_exits_today']))
