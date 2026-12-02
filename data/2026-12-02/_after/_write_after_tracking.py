import json
T='data/tracking/tracking_2026-12-02.json'
t=json.load(open(T,encoding='utf-8'))
t['phase']='after_market'
S=[('2610','華航','2026-11-30',21.6,21.85,22.10,'D2/10',
    '鐵律出場（12-01 定案）：12-01 反轉 L4（賣超 -11,483 張佔 5 日均量 24.1%）列 12-02 開盤出場；入帳價依規則用當日收盤 21.85。開盤價 22.10（+2.31%），帳面 +1.16%。今日 T86 華航僅 -6 張（外資 -22K、投信 +22K），已決事項不重評'),
   ('5880','合庫金','2026-12-01',26.9,26.4,26.60,'D1/10',
    '鐵律出場（12-01 定案）：12-01 反轉 L4（賣超 -2,802 張佔 11.9%）列 12-02 開盤出場；入帳價依規則用當日收盤 26.4。開盤價 26.60（-1.12%），帳面 -1.86%。已決事項不重評')]
removed=[]
for code,name,rd,rp,close,op,dl,why in S:
    ret=round((close/rp-1)*100,2); res='success' if close>rp else 'fail'
    ent=dict(stock_code=code,stock_name=name,track='A',recommend_date=rd,recommend_price=rp,settled_price=close,last_close=close,
        actual_close=close,return_pct=ret,result=res,holding_days=dl,removal_reason=why,settled_by='鐵律出場（盤後以收盤價入帳）',
        settled_date='2026-12-02',open_price_12_02=op,
        sync_note=f'v8.3.7 三處同步：①tracking_{rd}.json ②tracking_2026-12-02.json removed_stocks ③predictions.json')
    if res=='fail': ent['fail_reason']=why
    removed.append(ent)
    sp=f'data/tracking/tracking_{rd}.json'
    s=json.load(open(sp,encoding='utf-8'))
    for r in s['recommendations']:
        if r['stock_code']==code:
            r.update(result=res,actual_close=close,close_price=close,settled_date='2026-12-02',settled_price=close,return_pct=ret,
                     sync_note=ent['sync_note'])
            r['fail_reason' if res=='fail' else 'success_note']=why
    json.dump(s,open(sp,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t['removed_stocks']=removed
t['recommendations'][0].update(actual_close=3930.0,close_price=3930.0,return_pct=-7.09,result='holding',holding_days=0,holding_days_label='D0/10',
  holding_status='D0；收 3,930（-7.1%）距停損 3,807 3.1%；今日三大法人 -385 張（外資 -450、投信 +155），反轉 Level 4（佔 5 日均量 10.5% ≥8%，不適用待複核）→ 次日開盤出場。注意：今日開 4,380 高於進場上限 4,355（+3%），依進場規則不追')
for c in t['carry_over_recommendations']:
    if c['stock_code']=='2412':
        c.update(actual_close=161.0,close_price=161.0,return_pct=-3.01,result='holding',holding_days=8,holding_days_label='D8/10',
          holding_status='D8；收 161.0（-3.0%）距停損 149.4 7.2%；今日法人 +11K 張（外資 +10K、投信 +1,014），反轉 L0 → 續抱不加碼；D10 為 12-04')
t['carry_over']=['2412']
EX=[('3661','世芯-KY','追蹤推薦（12-02）','鐵律③ 反轉 L4：12-02 賣超 -385 張，佔 5 日均量 10.5%（≥8%，不適用待複核；10 日累計仍 +1,819 張）；推薦價 4,230、收 3,930；停損 3,807 未觸')]
HOLD=[('6770','力積電','鐵律① 12-02 收 52.8<停損 73.26（已決沿用）；今日反轉 L4'),
 ('2337','旺宏','鐵律① 12-02 收 71.0<停損 147.6（已決沿用）；今日反轉 L4'),
 ('2313','華通','鐵律① 12-02 收 226.0<停損 235.98（已決沿用）；官方注意股'),
 ('3090','日電貿','鐵律① 12-02 收 116.0<停損 256.5（已決沿用）'),
 ('1301','台塑','11-06 出場決議（已決沿用）；12-02 收 61.4>停損 54.08；今日反轉 L4（21.8%）'),
 ('4938','和碩','11/12 已決維持；12-02 收 84.5>停損 76.5；今日反轉 L3'),
 ('2330','台積電零股','L3/L4 已決沿用；12-02 收 2,310，不重評')]
t['tomorrow_opening_exits']=[dict(stock_code=c,stock_name=n,category=k,reason=w) for c,n,k,w in EX]+[dict(stock_code=c,stock_name=n,category='持倉（已決事項）',reason=w) for c,n,w in HOLD]
t['pending_review']=[]
t['tomorrow_recommendations']=[]
t['tomorrow_note']='盤後預測 0 檔（12-03）：候選 82 檔，反轉 L0-1 且未被動能/已大漲/外資/現身門檻排除者僅 5876 上海商銀、1476 儒鴻、8112 至上、5522 遠雄、5880 合庫金，皆未對齊今日最強催化（5880 已出場）。寧缺勿濫'
t['after_market_prices']={'date':'2026-12-02','2412':161.0,'2610':21.85,'5880':26.4,'3661':3930.0,'6770':52.8,'2337':71.0,'2313':226.0,'3090':116.0,'1301':61.4,'4938':84.5,'2330':2310.0}
json.dump(t,open(T,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('ok')
