import json
D='2026-12-28'; p=f'data/tracking/tracking_{D}.json'
t=json.load(open(p,encoding='utf-8'))
H={
 '3029':(164.0,0,-0.91,'D0；收 164.0（-0.91%）；12-28 法人 +544 張（外資 +710、投信 -47、自營 -119），真連買 4 天、10 日 7 買 3 賣累計 +3,604 張；反轉 L0；盤中最低 158.0，距停損 157.23 收盤計 4.1% → 續抱，收盤跌破 157.23 出場'),
 '3023':(309.0,9,-0.16,'D9；收 309.0（+4.22%）；12-28 三大法人 -599 張（外資 +820、投信 -1,414），佔前 5 日均量 17.6%（以當日全日量計 15.8%）≥8% → 反轉 L4，不適用待複核 → 12-29 開盤出場（同日亦為 D10 到期），入帳價用 12-29 收盤'),
 '2412':(169.0,2,-0.59,'D2；收 169.0（-2.03%）；12-28 三大法人 -1,837 張（外資 +777、投信 -3,098），佔前 5 日均量 18.5%（以當日全日量計 19.2%）≥8% → 反轉 L4，盤中待複核成立（所用為 12-28 新 T86，非盤中同源資料）→ 12-29 開盤出場，入帳價用 12-29 收盤'),
}
for r in t['recommendations']+t['carry_over_recommendations']:
    c,d,chg,st=H[r['stock_code']]; rp=r['recommend_price']
    r.update(close_price=c,actual_close=c,change_percent=chg,return_pct=round((c-rp)/rp*100,2),result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=st,holding_days_note='settlement_checker 12-28 盤後輸出')
E=lambda c,n,cat,why,**k:dict(stock_code=c,stock_name=n,category=cat,reason=why,**k)
HC='持倉（已決事項）'
t['tomorrow_opening_exits']=[
 E('2412','中華電','追蹤（鐵律③法人反轉 L4，盤中待複核成立）','12-28 賣超 -1,837 張（外資 +777、投信 -3,098）佔前 5 日均量 18.5%≥8%；10 日累計仍約 +26K 張但不受待複核保護；收 169.0；次日開盤出場，入帳價用 12-29 收盤',recommend_date='2026-12-23',recommend_price=172.5),
 E('3023','信邦','追蹤（鐵律③法人反轉 L4，盤後新判定；同日 D10 到期）','12-28 賣超 -599 張（外資 +820、投信 -1,414）佔前 5 日均量 17.6%≥8%；10 日累計 +2,465 張；收 309.0；次日開盤出場，入帳價用 12-29 收盤',recommend_date='2026-12-14',recommend_price=296.5),
 E('6770','力積電',HC,'鐵律① 收 46.5<停損 73.26；12-28 +2,154 張（外資 +702）、10 日累計 +6,089 張、L0；已決不重評'),
 E('2337','旺宏',HC,'鐵律① 收 58.2<停損 147.6；12-28 L3（-162 張、近 2 日 -627 張）、10 日累計 -7,743 張'),
 E('2313','華通',HC,'鐵律① 收 175.5<停損 235.98；12-28 -1,015 張（外資 -1,493）、10 日累計約 -48K 張（狀態不明）'),
 E('3090','日電貿',HC,'鐵律① 收 120.5<停損 256.5；12-28 +518 張（外資 -736、投信 +1,223）、L0；已決不重評'),
 E('1301','台塑',HC,'11-06 出場決議；收 58.3>停損 54.08（未觸發）；12-28 -352 張、10 日累計約 -18K 張（狀態不明）'),
 E('4938','和碩',HC,'11/12 已決維持；收 89.2>停損 76.5；12-28 +3,939 張（外資 -1,451、投信 +5,106）、真連買 8 天'),
 E('2330','台積電零股',HC,'L3/L4 已決沿用；12-28 +188 張（外資 -806、投信 +919）、10 日累計 +3,722 張、L0；yaml 無 stop_loss 欄位'),
]
t['pending_review']=[]
t['removed_stocks']=[]
t['tomorrow_recommendations']=[dict(stock_code='9933',stock_name='中鼎',industry='統包工程（industry_chains tier_from_tracker 待審區，產業邏輯以 13 分計）',
 recommend_price=57.6,target_price=62.21,stop_loss_pct=-10,stop_loss=51.84,settlement_days=10,position='10%',track='A',score=81,
 score_breakdown={'時事':17,'法人':16,'產業':13,'技術':12,'價格位置':8,'動能（-15.5%）':10,'EPS':5,'營收':0,'外資持股比':0},
 entry_rule='開盤高於 59.33（+3%）不追；低於 51.84 不進場',
 reason='12-28 三大法人 +1,177 張（外資 +953、投信 0、自營 +223），買超佔成交 24.8%，進入 TOP50（平均排名 33）；真連買 5 天、10 日 9 買 1 賣累計 +5,579 張、近 5 日外資 +2,383 張、反轉 L0；對應🟡強催化「台積電產能瓶頸與擴廠（含廠務工程）」↑，點名中鼎↑；11 月營收年增 +20.8%（回檔未達 -5%，不加分）、Q3 EPS 2.17 元年增 +155.3%（+5）；外資持股比週 +0.01%（不調整）；月線 -0.9%、季線上 +12.8%。弱點：投信未參與、連買 5 天中有 3 天僅 62～226 張、自 12-21 的 59.7 連日走低、12-09 曾推薦此股於 12-14 停損 -10.83%',
 note='預估推薦：12-28 T86 為初版，12-29 盤前須以完整流程重驗；若修訂後掉出 TOP50 且月線乖離回到 0～+5%，法人現身門檻即不過',
 filters={'催化對齊':'🟡強催化↑點名，通過（非🔴超強主題）','外資近5天':'+2,383 張 通過','反轉':'L0 通過','法人現身門檻':'在 12-28 TOP50，通過','已大漲':'5 日 +1.2%，通過','Step 8':'真連買 5 天＋累計>0＋L0，通過'},
 dossier='stock_dossier_after.json：三來源 ok；5 天內無法說會／除權息／重訊；topic_tracker 點名↑，無矛盾')]
ob=lambda c,n,s,why:dict(stock_code=c,stock_name=n,score=s,source='after_market',note=why)
t.setdefault('track_b_observations',[]).extend([
 ob('2464','盟立',92,'外資近 5 日 -7,681 張（篩選②未過）、真連買僅 1 天；12-24 為 L4；不推薦'),
 ob('2317','鴻海',85,'外資近 5 日約 -25K 張（篩選②未過），投信 +40K 對作；不推薦'),
 ob('2327','國巨*',84,'Step 8 未過：真連買僅 2 天；月線下 -7.1%；主題點名→；被動元件族群歷史勝率 18.2%（-5）；觀察'),
 ob('3189','景碩',76,'篩選①未過：ABF 主題點名↓；真連買 3 天、近 5 日轉正 +1,327 張；6 日 -20.3% 接近注意門檻；觀察'),
 ob('8046','南電',73,'篩選①未過：點名↓（主動 ETF 砍股）；真連買 3 天、近 5 日 +2,731 張；觀察'),
 ob('2353','宏碁',71,'Step 8 未過：真連買僅 1 天；今日外資 -1,826、投信 +5,491 對作；記憶體漲價墊高成本點名↓；觀察'),
])
t['phase']='after_market'
t['market_context'].update(taiex_close=37870.34,taiex_close_chg_pct=-0.45,taiex_close_as_of=D,foreign_net_1228_bn=14.66,trust_net_1228_bn=17.93,total_net_1228_bn=26.31)
t['yesterday_verification']={'settled':[],'results':[dict(stock_code=r['stock_code'],stock_name=r['stock_name'],result='holding',return_pct=r['return_pct'],close_price=r['close_price']) for r in t['recommendations']+t['carry_over_recommendations']],
 'accuracy':dict(settled_today=0,success=0,fail=0,cumulative_pct=53.8,cumulative_success=433,cumulative_fail=372),'note':'今日無結算；results 為持有中狀態，不計入勝率'}
t['after_market_review']={
 't86_note':'12-28 T86 於 16:3x 已公布並寫入快取（初版，隔日可能修訂）',
 'taiex':'收 37,870.34（-169.68 點、-0.45%，TWSE FMTQIK）；三大法人 +26.31 億（外資 +14.66、投信 +17.93、自營 -6.28）',
 'settled':[],'origin_files_written':[],
 'new_exit_decision':['2412 中華電 L4 18.5%（待複核成立）','3023 信邦 L4 17.6%（盤後新判定，12-29 亦為 D10）'],
 'd10_upcoming':['3023 信邦：12-29'],
 'not_recommended':'TOP50 買超 50 檔：5 日>10% 10 檔、動能>100% 12 檔、10 日累計為負 12 檔、追蹤中 1 檔、進入評分 15 檔；通過全部門檻 1 檔（9933 中鼎 81）',
 'flow_defects':'無新增缺陷；外資買、投信賣對作型態再現（2412 中華電、3023 信邦同日 L4 皆由投信賣超造成），待回測'}
json.dump(t,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('ok')
