import json
D='2026-12-23'
def load(p): return json.load(open(p,encoding='utf-8'))
def save(p,o): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)
NOTE='鐵律③法人反轉 L4 出場（12-22 賣超 -1,923 張佔前 5 日均量 16.2%，12-22 盤後定案 12-23 開盤出場）；依規定以 12-23 收盤 19.65 入帳（+3.69%；開盤價 20.0 計為 +5.54%）。出場當日 12-23 T86 法人回買 +2,219 張（外資 +2,199），已決事項不重評'
settled={'2332':dict(src='2026-12-18',name='友訊',rp=18.95,close=19.65,ret=3.69,d=3,note=NOTE)}
for c,s in settled.items():
    p=f"data/tracking/tracking_{s['src']}.json"; t=load(p); n=0
    for key in ('recommendations','track_b_recommendations'):
        for r in t.get(key,[]) or []:
            if r['stock_code']==c and r.get('result','holding')=='holding':
                r.update(result='success',actual_close=s['close'],settled_date=D,settled_price=s['close'],return_pct=s['ret'],
                         holding_days=s['d'],success_note=s['note'],sync_note=f'{D} 盤後結算，同步寫入來源檔／removed_stocks／predictions'); n+=1
    assert n==1,(c,n); save(p,t)
p=f'data/tracking/tracking_{D}.json'; t=load(p)
r=t['recommendations'][0]; assert r['stock_code']=='2412'
r.update(actual_close=169.5,close_price=169.5,return_pct=-1.74,result='holding',holding_days=0,holding_days_label='D0/10',
  holding_days_note='settlement_checker 12-23 盤後輸出',
  holding_status='D0；收 169.5（-1.74%，今日 -1.74%）；今日 +3,581 張（外資 +2,489、投信 +954）、真連買 10 天、10 日累計 +33,408、籌碼健康；動能 -1.5% → 續抱（D0 不判定）')
hold={
 '3045':dict(close=125.5,d=9,st='D9；收 125.5（-1.57%，今日 -0.79%）；今日 +2,629 張（外資 +4,821、投信 -2,613）、真連買 8 天、10 日累計 +22,896、L0；動能 +367% → 續抱不加碼；12-24 為 D10 到期日，盤後以收盤對 127.5 結算'),
 '3023':dict(close=315.0,d=7,st='D7；收 315.0（+6.24%，今日 +3.96%；盤中高 327.5 曾越目標 320.2、收盤未達，不結算）；今日 +1,019 張（外資 +256、投信 +743）、真連買 5 天、10 日累計 +4,287、L0 → 續抱'),
}
for r in t['carry_over_recommendations']:
    c=r['stock_code']
    if c in settled:
        s=settled[c]
        r.update(result='success',actual_close=s['close'],close_price=s['close'],settled_date=D,settled_price=s['close'],return_pct=s['ret'],
                 holding_days=s['d'],holding_days_label=f"D{s['d']}/10",success_note=s['note'])
    else:
        h=hold[c]; rp=r['recommend_price']
        r.update(actual_close=h['close'],close_price=h['close'],return_pct=round((h['close']-rp)/rp*100,2),
                 holding_days=h['d'],holding_days_label=f"D{h['d']}/10",holding_status=h['st'],holding_days_note='settlement_checker 12-23 盤後輸出')
t['carry_over']=['3045','3023']
t['removed_stocks']=[dict(stock_code=c,stock_name=s['name'],recommend_date=s['src'],recommend_price=s['rp'],result='success',
    settled_date=D,settled_price=s['close'],actual_close=s['close'],return_pct=s['ret'],holding_days=s['d'],
    open_price=20.0,open_return_pct=5.54,removal_reason=s['note'],settled_by='鐵律③法人反轉 L4（已決事項）') for c,s in settled.items()]
t['tomorrow_recommendations']=[]
t['pending_review']=[]
t['tomorrow_opening_exits']=[
 dict(stock_code='6770',stock_name='力積電',category='持倉（已決事項）',reason='鐵律① 收 47.25<停損 73.26；12-23 L0（+1,935 張，外資 +3,818、自營 -1,977）'),
 dict(stock_code='2337',stock_name='旺宏',category='持倉（已決事項）',reason='鐵律① 收 59.5<停損 147.6；12-23 L4 賣超 -2,866 張佔 8.7%、10 日累計 -9,089 張'),
 dict(stock_code='2313',stock_name='華通',category='持倉（已決事項）',reason='鐵律① 收 171.0<停損 235.98；12-23 L4 賣超 -5,151 張佔 7.5%、10 日累計 -50,154 張（9 賣 1 買）'),
 dict(stock_code='3090',stock_name='日電貿',category='持倉（已決事項）',reason='鐵律① 收 113.0<停損 256.5；12-23 L2（-59 張佔 2.9%）'),
 dict(stock_code='1301',stock_name='台塑',category='持倉（已決事項）',reason='11-06 出場決議；收 58.2>停損 54.08（未觸發）；12-23 狀態不明（+285 張、10 日累計 -30,036 張）'),
 dict(stock_code='4938',stock_name='和碩',category='持倉（已決事項）',reason='11/12 已決維持；收 83.1>停損 76.5；12-23 L0（+364 張、真連買 6 天）'),
 dict(stock_code='2330',stock_name='台積電零股',category='持倉（已決事項）',reason='L3/L4 已決沿用；12-23 L4 賣超 -3,063 張佔 9.4%（外資 -3,434）；yaml 無 stop_loss 欄位'),
]
obs=t.setdefault('track_b_observations',[])
obs += [
 dict(stock_code='2353',stock_name='宏碁',source='after_market',note='12-23 TOP50 通過硬性門檻、評分 79（時事13/法人15/產業14/技術12/價位10＝64；動能 -8.3% +10、EPS Q3 年增 +92% +5）；真連買 4 天、外資近 5 日 +10,528、L0；惟篩選①催化對齊未過（僅對應🟢中度「AI PC」主題、方向持平），不推薦；12-24 盤前完整流程優先重評'),
 dict(stock_code='3189',stock_name='景碩',source='after_market',note='評分 80 但 Step 8 未過：真連買僅 1 天（12-22 才賣 -2,276 張為 L4）、10 日 4 買 6 賣、近 5 日三大合計 -301 張；今日 -9.91%、2 日 -17.75%、低於月線 26.7%；動能 -105% 的 +15 來自近 5 日淨賣，非佈局；觀察'),
 dict(stock_code='2368',stock_name='金像電',source='after_market',note='評分 68<70（時事12/法人18/產業15/技術5/價位1＝51；動能 -18.8% +10、營收 +5、EPS +5、外資持股比週減 -3）；今日 -9.13%、2 日 -11.6% 型態轉弱；10 日累計僅 +837 張、投信 10 日 -15,129 對作'),
]
t['phase']='after_market'
t['market_context'].update(taiex_close=37271.13,taiex_close_chg_pct=-3.61,taiex_close_as_of=D)
t['after_market_review']={
 't86_note':'12-23 T86 於 16:3x 已公布並寫入快取（初版，可能於隔日修訂）',
 'taiex':'收 37,271.13（-1,396.36 點、-3.61%，Yahoo ^TWII；12-22 收 38,667.49）',
 'settled':['2332 友訊 success +3.69%（鐵律③ L4 已決開盤出場，收盤 19.65 入帳；開盤 20.0 計 +5.54%）'],
 'origin_files_written':['tracking_2026-12-18.json'],
 'new_exit_decision':[],
 'target_touch_not_settled':['3023 信邦：盤中高 327.5 > 目標 320.2，收盤 315.0 未達，不結算'],
 'd10_tomorrow':['3045 台灣大：12-24 D10 到期，盤後以收盤對 127.5 結算'],
 'not_recommended':'今日無達標推薦：12-23 法人 TOP50 買超 50 檔逐檔篩選，動能>100% 或 5 日>10% 共 28 檔、10 日累計為負 8 檔、反轉 L1 4 檔（2887、4958、1216、2883）、外資近 5 日<0 2 檔（3702、6669）、追蹤中 1 檔（2412）；進入評分 7 檔：3189 景碩 80（Step 8 未過）、2353 宏碁 79（篩選①未過）、2368 金像電 68、3665 貿聯-KY 57、2504 國產 55、2332 友訊 46、2385 群光 37',
 'flow_defects':'無新增缺陷；既有已知項再現：L4 出場執行日法人翻買（2332 友訊 +2,219 張）',
}
save(p,t); print('ok')
