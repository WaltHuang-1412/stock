import json
D='2026-12-24'
def load(p): return json.load(open(p,encoding='utf-8'))
def save(p,o): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
NOTE='D10 到期結算：12-24 收盤 125.5 ≤ 推薦價 127.5（-1.57%），依規定判失敗。未觸停損 114.75、未達目標 137.7。到期當日 12-24 法人仍買超 +2,317 張（外資 +5,099、投信 -2,995）、真連買 9 天、L0——法人持續買但股價未跟上'
settled={'3045':dict(src='2026-12-10',name='台灣大',rp=127.5,close=125.5,ret=-1.57,d=10,note=NOTE)}
for c,s in settled.items():
    p=f"data/tracking/tracking_{s['src']}.json"; t=load(p); n=0
    for key in ('recommendations','track_b_recommendations'):
        for r in t.get(key,[]) or []:
            if r['stock_code']==c and r.get('result','holding')=='holding':
                r.update(result='fail',actual_close=s['close'],settled_date=D,settled_price=s['close'],return_pct=s['ret'],
                         holding_days=s['d'],fail_reason=s['note'],sync_note=f'{D} 盤後結算，同步寫入來源檔／removed_stocks／predictions'); n+=1
    assert n==1,(c,n); save(p,t)
p=f'data/tracking/tracking_{D}.json'; t=load(p)
hold={
 '2412':dict(close=170.0,d=1,st='D1；收 170.0（-1.45%，今日 +0.29%）；今日法人轉賣 -544 張（外資 -22、投信 -764、自營 +241），真連買由 10 天中斷為 0 天，10 日累計仍 +29,827 張；反轉 L2（單日反轉，賣超佔前 5 日均量 4.9%，貼近 L4 門檻 5% 但未達）→ 續抱不加碼，12-25 盤前重掃'),
 '3023':dict(close=309.5,d=8,st='D8；收 309.5（+4.38%，今日 -1.75%）；今日法人小賣 -51 張（外資 +394、投信 -473），真連買中斷為 0 天，10 日累計 +3,099 張；反轉 L2（賣超佔 2.0%）；距目標 320.2 為 3.5% → 續抱，12-28 為 D10 到期日'),
}
for r in t['carry_over_recommendations']:
    c=r['stock_code']
    if c in settled:
        s=settled[c]
        r.update(result='fail',actual_close=s['close'],close_price=s['close'],settled_date=D,settled_price=s['close'],return_pct=s['ret'],
                 holding_days=s['d'],holding_days_label=f"D{s['d']}/10",fail_reason=s['note'])
    else:
        h=hold[c]; rp=r['recommend_price']
        r.update(actual_close=h['close'],close_price=h['close'],return_pct=round((h['close']-rp)/rp*100,2),result='holding',
                 holding_days=h['d'],holding_days_label=f"D{h['d']}/10",holding_status=h['st'],holding_days_note='settlement_checker 12-24 盤後輸出')
t['carry_over']=['2412','3023']
t['removed_stocks']=[dict(stock_code=c,stock_name=s['name'],recommend_date=s['src'],recommend_price=s['rp'],result='fail',
    settled_date=D,settled_price=s['close'],actual_close=s['close'],return_pct=s['ret'],holding_days=s['d'],
    removal_reason=s['note'],fail_reason=s['note'],settled_by='settlement_checker D10 到期（收盤 ≤ 推薦價）') for c,s in settled.items()]
t['tomorrow_recommendations']=[]
t['pending_review']=[]
t['tomorrow_opening_exits']=[
 dict(stock_code='6770',stock_name='力積電',category='持倉（已決事項）',reason='鐵律① 收 46.65<停損 73.26；12-24 L4 賣超 -9,206 張佔 14.6%（外資 -8,633）、10 日累計 -8,390 張'),
 dict(stock_code='2337',stock_name='旺宏',category='持倉（已決事項）',reason='鐵律① 收 59.4<停損 147.6；12-24 L3 連續賣超（近 2 日 -3,331 張）、10 日累計 -9,940 張'),
 dict(stock_code='2313',stock_name='華通',category='持倉（已決事項）',reason='鐵律① 收 178.5<停損 235.98；12-24 +1,020 張（外資 -3,335、投信 +5,042）、10 日累計 -47,689 張（狀態不明）'),
 dict(stock_code='3090',stock_name='日電貿',category='持倉（已決事項）',reason='鐵律① 收 118.0<停損 256.5；12-24 L4 賣超 -254 張佔 14.2%'),
 dict(stock_code='1301',stock_name='台塑',category='持倉（已決事項）',reason='11-06 出場決議；收 59.0>停損 54.08（未觸發）；12-24 +1,081 張、10 日累計 -24,430 張（狀態不明）'),
 dict(stock_code='4938',stock_name='和碩',category='持倉（已決事項）',reason='11/12 已決維持；收 83.8>停損 76.5；12-24 L0（+651 張、10 日累計 +5,856 張）'),
 dict(stock_code='2330',stock_name='台積電零股',category='持倉（已決事項）',reason='L3/L4 已決沿用；12-24 法人回買 +3,801 張（外資 +3,014）、10 日累計 -3,758 張（狀態不明）；yaml 無 stop_loss 欄位'),
]
obs=t.setdefault('track_b_observations',[])
obs += [
 dict(stock_code='8112',stock_name='至上',source='after_market',note='12-24 TOP50 第 48、通過硬性門檻，評分 77（時事18/法人11/產業13/技術10/價位10＝62；動能 -13.9% +10、EPS Q3 年增 +680% +5）；今日 +843 張（外資 +886）、10 日 9 買 1 賣累計 +5,709、外資近 5 日 +885、L0；惟 Step 8 未過：真連買僅 1 天（12-23 才賣 -123 張、當日 L2），屬「偏多但不連續→觀察」；對應🔴DRAM 與記憶體但當日影響鏈未點名、僅登錄 tier_from_tracker；12-25 盤前完整流程優先重評'),
 dict(stock_code='3189',stock_name='景碩',source='after_market',note='評分 74 但 Step 8 未過：真連買 2 天、10 日 5 買 5 賣、近 5 日三大合計 -170 張；美銀 12-24 下修目標價（催化方向↓）；2 日 -9.15%、低於月線 24.8%；觀察'),
 dict(stock_code='4958',stock_name='臻鼎-KY',source='after_market',note='盤前所訂重評條件兩項皆成立（2 日累計 -5.75%、近 5 日三大合計 +4,712 張），但含今日 T86 後動能由 -151% 翻為 +350.5%（>100% 追高排除），對應催化 ABF／PCB 方向↓不符超強催化覆寫 → 不推薦，續觀察'),
]
t['phase']='after_market'
t['market_context'].update(taiex_close=38040.02,taiex_close_chg_pct=2.06,taiex_close_as_of=D)
t['after_market_review']={
 't86_note':'12-24 T86 於 16:3x 已公布並寫入快取（初版，可能於隔日修訂）；12-23 T86 已有修訂（例：2330 台積電 -3,063→-3,040 張）',
 'taiex':'收 38,040.02（+768.89 點、+2.06%，Yahoo ^TWII；12-23 收 37,271.13）',
 'settled':['3045 台灣大 fail -1.57%（D10 到期，收盤 125.5 ≤ 推薦價 127.5）'],
 'origin_files_written':['tracking_2026-12-10.json'],
 'new_exit_decision':[],
 'target_touch_not_settled':[],
 'd10_upcoming':['3023 信邦：12-28 D10 到期（目前 D8，收 309.5，推薦價 296.5）'],
 'reversal_after':'2412 中華電 L2（-544 張，佔 4.9%，貼近 5% 門檻未達）；3023 信邦 L2（-51 張，佔 2.0%）；皆非 L3／L4，無出場、無待複核',
 'not_recommended':'今日無達標推薦：12-24 法人 TOP50 買超 50 檔逐檔篩選，5 日>10% 11 檔、動能>100% 16 檔、10 日累計為負／狀態不明 12 檔、反轉 L1 3 檔（8046、3037、2471）、今日到期結算 1 檔（3045）；進入評分 7 檔：8112 至上 77（Step 8 未過）、3189 景碩 74（Step 8 未過）、2376 技嘉 61（篩選②未過）、2609 陽明 56、8926 台汽電 53（篩選②未過）、2887 台新新光金 51、2883 凱基金 46',
 'flow_defects':'無新增缺陷；既有已知項再現：動能因子單日翻轉（4958 臻鼎-KY -151%→+350.5%）、preflight D10 檢查未偵測到期（3045）',
}
save(p,t); print('ok')
