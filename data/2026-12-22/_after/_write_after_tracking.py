import json
D='2026-12-22'
def load(p): return json.load(open(p,encoding='utf-8'))
def save(p,o): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)

settled={
 '2412':dict(src='2026-12-08',name='中華電',rp=166.0,close=172.5,ret=3.92,d=10,note='D10 到期，收盤 172.5 > 推薦價 166.0（到期結算，未達目標 179.28）'),
}
for c,s in settled.items():
    p=f"data/tracking/tracking_{s['src']}.json"; t=load(p); n=0
    for key in ('recommendations','track_b_recommendations'):
        for r in t.get(key,[]) or []:
            if r['stock_code']==c and r.get('result','holding')=='holding':
                r.update(result='success',actual_close=s['close'],settled_date=D,settled_price=s['close'],return_pct=s['ret'],
                         holding_days=s['d'],success_note=s['note'],sync_note=f'{D} 盤後結算，同步寫入來源檔／removed_stocks／predictions'); n+=1
    assert n==1,(c,n); save(p,t)

p=f'data/tracking/tracking_{D}.json'; t=load(p)
hold={
 '3045':dict(close=126.5,d=8,st='D8；收 126.5（-0.8%，今日 -0.8%）；今日 +3,823 張（外資 +6,347、投信 -2,923）、真連買 7 天、10 日累計 +21,542、L0；動能 +400% → 續抱不加碼'),
 '3023':dict(close=303.0,d=6,st='D6；收 303.0（+2.2%，今日 +7.4%）；今日 +711 張（投信 +617）、真連買 4 天、10 日累計 +3,326、L0 → 續抱'),
 '2332':dict(close=20.1,d=2,st='D2；收 20.1（+6.1%，今日 +3.3%；盤中高 20.85 曾越目標 20.47、收盤未達）；今日 T86 轉賣 -1,923 張（外資 -1,849），佔前 5 日均量 16.2% ≥8% → 反轉 L4（鐵律③），不適用 v8.3.3 待複核 → 12-23 開盤出場，入帳價用 12-23 收盤'),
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
                 holding_days=h['d'],holding_days_label=f"D{h['d']}/10",holding_status=h['st'],
                 holding_days_note='settlement_checker 12-22 盤後輸出')
t['carry_over']=['3045','3023','2332']
t['removed_stocks']=[dict(stock_code=c,stock_name=s['name'],recommend_date=s['src'],recommend_price=s['rp'],result='success',
    settled_date=D,settled_price=s['close'],actual_close=s['close'],return_pct=s['ret'],holding_days=s['d'],
    removal_reason=s['note'],settled_by='settlement_checker D10 到期') for c,s in settled.items()]
t['tomorrow_recommendations']=[]
t['pending_review']=[]
t['tomorrow_opening_exits']=[
 dict(stock_code='2332',stock_name='友訊',category='追蹤 tracking_2026-12-18（鐵律③ L4，盤後判定，新決議）',recommend_date='2026-12-18',recommend_price=18.95,
      reason='12-22 T86 三大法人賣超 -1,923 張（外資 -1,849、自營 -75），佔前 5 日均量 16.2% ≥8%，不受 v8.3.3 待複核保護 → 次日開盤出場；10 日累計仍 +4,644 張；12-22 收 20.1（+6.07%）；入帳價用 12-23 收盤。註：若以 12-22 當日量 30,451 張為分母僅 6.3%，T86 為初版'),
 dict(stock_code='6770',stock_name='力積電',category='持倉（已決事項）',reason='鐵律① 收 47.8<停損 73.26；今日 L4 賣超 -4,598 張佔 7.3%'),
 dict(stock_code='2337',stock_name='旺宏',category='持倉（已決事項）',reason='鐵律① 收 61.7<停損 147.6；今日 +3,952 張、10 日累計 -8,465 張（狀態不明）'),
 dict(stock_code='2313',stock_name='華通',category='持倉（已決事項）',reason='鐵律① 收 181.0<停損 235.98；今日 +787 張、10 日累計 -46,452 張（狀態不明）；官方注意股'),
 dict(stock_code='3090',stock_name='日電貿',category='持倉（已決事項）',reason='鐵律① 收 119.0<停損 256.5；今日 L4 賣超 -189 張佔 8.8%'),
 dict(stock_code='1301',stock_name='台塑',category='持倉（已決事項）',reason='11-06 出場決議；收 58.6>停損 54.08（未觸發）；今日 L3（近 2 日 -2,081 張、累計轉負）'),
 dict(stock_code='4938',stock_name='和碩',category='持倉（已決事項）',reason='11/12 已決維持；收 84.3>停損 76.5；今日 L0（+358 張）'),
 dict(stock_code='2330',stock_name='台積電零股',category='持倉（已決事項）',reason='L3/L4 已決沿用；今日 L4 賣超 -5,472 張佔 15.7%；yaml 無 stop_loss 欄位'),
]
t.setdefault('track_b_observations',[]).append(dict(stock_code='1409',stock_name='新纖',source='after_market',
  note='12-22 TOP50 唯一通過硬性門檻者；評分 56<70（時事10/法人16/產業13/技術10/價位10＝59；動能 -13.9% +10、5日 +7.3% -10、外資持股比週減 -3）；當日資料源 0 提及（篩選①未過）、真連買 1 天（12-21 才賣 -2,893 張）'))
t['phase']='after_market'
t['market_context'].update(taiex_close=38667.49,taiex_close_chg_pct=-2.16,taiex_close_as_of=D)
t['after_market_review']={
 't86_note':'12-22 T86 於 16:3x 已公布並寫入快取（初版，可能於隔日修訂）',
 'taiex':'收 38,667.49（-853.20 點、-2.16%，Yahoo ^TWII）',
 'settled':['2412 中華電 success +3.92%（D10 到期，172.5>166.0）'],
 'origin_files_written':['tracking_2026-12-08.json'],
 'new_exit_decision':['2332 友訊：12-22 盤後 L4（-1,923 張佔前 5 日均量 16.2%）→ 12-23 開盤出場，入帳價用 12-23 收盤'],
 'not_recommended':'今日無達標推薦：12-22 法人 TOP50 買超 50 檔逐檔篩選，5日>10% 31 檔、動能>100% 7 檔、10 日累計為負 6 檔、反轉 L1 2 檔（9904 寶成、1216 統一）、追蹤中／今日結算 2 檔（3045、2412）、外資近5日<0 1 檔（1229 聯華）；唯一通過者 1409 新纖評分 56<70',
 'flow_defects':'無新增缺陷',
}
save(p,t); print('ok')
