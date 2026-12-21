import json
D='2026-12-21'
def load(p): return json.load(open(p,encoding='utf-8'))
def save(p,o): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=2)

settled={
 '2382':dict(src='2026-12-17',name='廣達',rp=264.0,close=285.5,ret=8.14,d=2,note='收盤 285.5 ≥ 目標 285.1（到目標價）'),
 '4906':dict(src='2026-12-18',name='正文',rp=33.3,close=36.1,ret=8.41,d=1,note='收盤 36.1（漲停）≥ 目標 35.96（到目標價）'),
}
# ① 來源檔
for c,s in settled.items():
    p=f"data/tracking/tracking_{s['src']}.json"; t=load(p); n=0
    for r in t['recommendations']:
        if r['stock_code']==c and r.get('result')=='holding':
            r.update(result='success',actual_close=s['close'],settled_date=D,settled_price=s['close'],return_pct=s['ret'],
                     holding_days=s['d'],success_note=s['note'],sync_note=f'{D} 盤後結算，同步寫入來源檔／removed_stocks／predictions'); n+=1
    assert n==1,(c,n); save(p,t)

# ② 當日 tracking
p=f'data/tracking/tracking_{D}.json'; t=load(p)
hold={
 '2412':dict(close=172.5,d=9,st='D9；收 172.5（+3.9%，今日持平）；今日 +7,599 張（外資 +6,924）、真連買 10 天、10 日累計 +39,943、L0 → 續抱；12-22 為 D10，以收盤對 166.0 結算'),
 '3045':dict(close=127.5,d=7,st='D7；收 127.5（0.0%，今日 -0.8%）；今日 +5,130 張（外資 +8,143、投信 -3,259）、真連買 6 天、L0；動能 +268% → 續抱不加碼'),
 '3023':dict(close=282.0,d=5,st='D5；收 282.0（-4.9%，今日 -0.7%）；今日 +233 張、真連買 3 天、10 日累計 +2,610、L0 → 續抱，距停損 266.85 僅 5.4%'),
 '2332':dict(close=19.45,d=1,st='D1；收 19.45（+2.6%，今日 +5.7%）；今日 +769 張、真連買 6 天、10 日累計 +7,812、L0 → 續抱'),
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
                 holding_days_note='settlement_checker 12-21 盤後輸出')
t['carry_over']=['2412','3045','3023','2332']
t['removed_stocks']=[dict(stock_code=c,stock_name=s['name'],recommend_date=s['src'],recommend_price=s['rp'],result='success',
    settled_date=D,settled_price=s['close'],actual_close=s['close'],return_pct=s['ret'],holding_days=s['d'],
    removal_reason=s['note'],settled_by='settlement_checker 目標價') for c,s in settled.items()]
t['tomorrow_recommendations']=[]
t['pending_review']=[]
t['tomorrow_opening_exits']=[
 dict(stock_code='6770',stock_name='力積電',category='持倉（已決事項）',reason='鐵律① 收 49.15<停損 73.26；今日 +14,712 張（L0），不改變已決出場'),
 dict(stock_code='2337',stock_name='旺宏',category='持倉（已決事項）',reason='鐵律① 收 62.4<停損 147.6；今日 +1,811 張、10 日累計 -11,089 張（狀態不明）'),
 dict(stock_code='2313',stock_name='華通',category='持倉（已決事項）',reason='鐵律① 收 180.0<停損 235.98；今日 L4 賣超 -10,075 張佔 14.9%、10 日 0 買 10 賣'),
 dict(stock_code='3090',stock_name='日電貿',category='持倉（已決事項）',reason='鐵律① 收 120.0<停損 256.5；今日 L0'),
 dict(stock_code='1301',stock_name='台塑',category='持倉（已決事項）',reason='11-06 出場決議；收 61.1>停損 54.08（未觸發）；今日 L3（近 2 日 -9,694 張、10 日累計 -32,645）'),
 dict(stock_code='4938',stock_name='和碩',category='持倉（已決事項）',reason='11/12 已決維持；收 84.9>停損 76.5；今日 L0（+2,189 張）'),
 dict(stock_code='2330',stock_name='台積電零股',category='持倉（已決事項）',reason='L3/L4 已決沿用；今日 +8,944 張但 10 日累計 -18,282 張，狀態不明'),
]
t['phase']='after_market'
t['market_context'].update(taiex_close=39520.69,taiex_close_chg_pct=2.82,taiex_close_as_of=D)
t['after_market_review']={
 't86_note':'12-21 T86 於 16:3x 已公布並寫入快取（初版，可能於隔日修訂）',
 'taiex':'收 39,520.69（+1,083.31 點、+2.82%，Yahoo ^TWII）',
 'settled':['2382 廣達 success +8.14%（285.5≥285.1）','4906 正文 success +8.41%（36.1≥35.96）'],
 'origin_files_written':['tracking_2026-12-17.json','tracking_2026-12-18.json'],
 'not_recommended':'今日無達標推薦：12-21 法人 TOP50 買超 50 檔逐檔篩選，動能>100% 或 5日>10% 29 檔、10 日累計為負 13 檔、外資近5日<0（2303 聯電、2002 中鋼）、反轉 L1（2610 華航、2634 漢翔、2501 國建、4958 臻鼎-KY），其餘為追蹤中（2412、3045、2382）',
 'flow_defects':'無新增缺陷',
}
save(p,t); print('ok')
