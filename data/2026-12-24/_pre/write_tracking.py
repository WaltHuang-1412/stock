import json
prev=json.load(open('data/tracking/tracking_2026-12-23.json',encoding='utf-8'))
co={r['stock_code']:r for r in prev['carry_over_recommendations']}
co['2412']=dict(prev['recommendations'][0],recommend_date='2026-12-23')
KEYS=('stock_code','stock_name','industry','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','recommend_date','score')
def carry(code,days,close,ret,note,reason,**kw):
    s=co[code]
    assert abs(s['stop_loss']-round(s['recommend_price']*(1+s['stop_loss_pct']/100),2))<0.011
    return {k:s[k] for k in KEYS}|{
        'result':'holding','holding_days':days,'holding_days_label':f'D{days}/10','prev_close':close,'return_pct':ret,'reason':reason,
        'note':f"⏳沿用進行中追蹤 D{days}/10（settlement_checker 12-24 盤前輸出），維持原進場價 {s['recommend_price']}／停損 {s['stop_loss']} 不變，不重複建倉"+note}|kw
t={
 'date':'2026-12-24','version':'v8.3.11','phase':'before_market',
 'settings':{'stop_loss_pct':-10,'settlement_days':10},
 'market_context':{'regime':'修正','score':-1,'defense_ratio':'25-40%（MI）；VIX<20 矩陣 0-15%，取保守者','taiex_prev_close':37271.13,'taiex_as_of':'2026-12-23','taiex_chg_pct':-3.61,'vix':15.68,'sox_pct':1.74,'nasdaq_pct':1.16,'foreign_net_bn':103.9,'total_net_bn':-32.04,'bubble_stage':'惡化（維持）'},
 'recommendations':[],
 'carry_over':['2412','3045','3023'],
 'carry_over_recommendations':[
   carry('2412',0,169.5,-1.74,'','12-23 +3,581 張（外資 +2,489、投信 +955）、TOP50 第 10、買超佔成交 38.1%；真連買 10 天（10 買 0 賣）、10 日累計約 +33K、L0；動能 -1.5%；訊號A L2；月線上 +1.2%、季線上 +6.0%；12-24 重訊：發每人 3 萬元激勵金、董事會通過人事案（中性）；ADR -1.18%',
         today_score=100,today_score_breakdown={'時事':16,'法人':22,'產業':16,'技術':12,'價格位置':11,'動能-1.5%':10,'訊號A_L2':10,'EPS':3},
         today_score_note='今日重評 100 分（僅供排序，倉位與分數脫鉤）；不重複建倉、不加碼'),
   carry('3045',9,125.5,-1.57,'；⏰ 今日 12-24 為 D10 到期日，盤後以收盤對 127.5 結算','12-23 +2,629 張（外資 +4,821、投信 -2,612）、真連買 8 天、10 日累計約 +22K、L0；動能 +367% >100% 不加碼；月線下 -0.3%；今日 D10 到期'),
   carry('3023',7,315.0,6.24,'','12-23 +1,019 張（外資 +257、投信 +743）、真連買 5 天、10 日累計 +4,287、L0；距目標 320.2 僅 1.7%；5 日 +14.8%、動能 +132% 不加碼；當日時事資料無提及'),
 ],
 'opening_exits_today':[dict(x,status='已決事項，原樣抄入不重評') for x in prev['tomorrow_opening_exits']],
 'track_b_recommendations':[],
 'stale_series':[{'stock_code':'2867','stock_name':'三商壽','note':'序列查詢失敗（併購停牌），凍結判定，不結算，D 不推進'}],
 'pending_review':[],
 'removed_stocks':[],
 'observations':[
   {'stock_code':'2353','stock_name':'宏碁','score':87,'score_breakdown':{'時事':12,'法人':15,'產業':13,'技術':12,'價格位置':10,'動能-8.3%':10,'訊號A_L2':10,'EPS':5},'status':'觀察，不推薦','reason':'篩選①未過：僅對應🟢中度「AI PC」（方向→、最後訊號 12/23），非今日最強催化鏈；訊號A 腳本標的主題為「記憶體缺貨衝擊終端」屬成本逆風。籌碼面：12-23 +2,217 張（外資 +2,858、投信 -849）、真連買 4 天、8 買 2 賣、外資近 5 日約 +10K、L0、TOP50 第 23'},
   {'stock_code':'4958','stock_name':'臻鼎-KY','score':96,'score_breakdown':{'時事':16,'法人':18,'產業':13,'技術':11,'價格位置':1,'動能-151%':15,'訊號A_L3':15,'營收':5,'EPS':5,'外資持股比':-3},'status':'觀察，不推薦','reason':'近 2 日 295.0→260.5（-11.7%），已符合鐵律②「2 日累計跌幅 >-10%」出場條件，建倉當日即應出場；對應催化「ABF／PCB」今日方向↓（美銀下修同族群目標價）；近 5 日三大合計 -3,271 張、投信 10 日約 -26K 與外資 +26K 對作；月線下 -22.8%。重評條件：2 日累計跌幅回到 -10% 以內且近 5 日三大合計轉正'},
 ],
 'not_recommended_reasons':{
   '1216 統一':'79 分（時事10/法人16/產業14/技術13/價位6＝59；動能 -34.6% +15、訊號A L2 +10、食品內需模式勝率 18.2%〔11 筆〕-5）；篩選①未過：當日資料源提及皆為 2912 統一超（股名子字串誤中），無對應催化；外資 10 日約 +26K 與投信 -27K 對作',
   '2883 凱基金':'71 分（54；動能 -89% +15、訊號A L2 +10、營收 -5、EPS -3）；篩選①未過（僅🟢中度金控／加密貨幣）；真連買 1 天、12-23 外資 +7,764 與投信 -7,198 對作（Step 8：不連續→觀察）',
   '2887 台新新光金':'62 分（59；動能 -58.9% +15、5 日 +7.2% -10、營收 -5、EPS +3）<70；真連買 1 天',
   '2368 金像電':'反轉「狀態不明」（10 日累計 -1,320 張為負）→ 篩選③未過；近 2 日 -11.6%；71 分',
   '3665 貿聯-KY':'63 分<70（動能 +0.4% 無加分）；近 2 日 -12.6%；當日時事 0 提及',
   '3189 景碩':'真連買 1 天、近 5 日三大合計 -1,989 張；近 2 日 -17.7%；美銀 12-24 下修目標價（催化方向↓）',
   '8046 南電':'訊號B 通過基礎篩選；76 分但不在 TOP50、真連買 1 天、近 5 日三大合計 -957 張、近 2 日 -14.3%、美銀下修目標價',
   '3017 奇鋐':'訊號B 通過基礎篩選；50 分<70（不在 TOP50、動能 +51% -10、外資持股比 -3）；近 2 日 -14.9%',
   '4977 眾達-KY':'訊號B 通過基礎篩選；12-23 賣超 -170 張、反轉 L2（-15）、真連買 0 天',
   '2385 群光':'動能 +52% -10、營收連 8 月年減 -5、EPS -3；當日時事 0 提及；<70',
   '2504 國產':'無對應催化（mentions 3 處皆為「國產替代」字串誤中）；EPS 連 3 季年減 -5；價格位置查無資料',
   '8422 可寧衛*／2357 華碩':'法人現身門檻未過（不在 12-23 TOP50 買超 × 月線乖離 +1.2%／+0.6%）；2357 華碩另有伺服器轉運調查利空',
   '3702 大聯大／6669 緯穎／2301 光寶科／1229 聯華':'外資近 5 日為負（約 -79K／-18K／-28K／-17K）→ 篩選②未過',
   '2332 友訊':'12-23 已依鐵律③出場，當日盤後重評 46 分，不回補',
   'TOP50 其餘':'5 日 >10% 已大漲 17 檔（5388、3706、2451、3596、3036、2548、6285、2379、6446、3005、3023、3022、6416、2645、2374、5203、9939）；動能 >100% 另 14 檔（2382、2324、2609、2464、3045、6770、6505、1402、8926、2851、2006、2352、6753、1312）；10 日累計為負或反轉狀態不明 5 檔（1303、3037、6213、2355、3026）；詳見 _pool_summary.json'
 },
 'track_b_observations':[],
 'tomorrow_opening_exits':[],
}
json.dump(t,open('data/tracking/tracking_2026-12-24.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok',len(t['opening_exits_today']),[ (r['stock_code'],r['recommend_date'],r['stop_loss']) for r in t['carry_over_recommendations']])
