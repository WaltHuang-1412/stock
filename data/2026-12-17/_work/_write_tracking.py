import json
T='2026-12-17'
prev=json.load(open('data/tracking/tracking_2026-12-16.json',encoding='utf-8'))
old={r['stock_code']:r for r in prev['carry_over_recommendations']+prev['recommendations']}
keys=('stock_code','stock_name','industry','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','score','recommend_date')
def carry(c,d,today,reason):
    x={k:old[c].get(k) for k in keys}
    x.setdefault('track','A'); x['track']=x['track'] or 'A'
    x['stop_loss']=round(x['recommend_price']*(1+x['stop_loss_pct']/100),2)
    x.update(result='holding',holding_days=d,holding_days_label=f'D{d}/10',today_score=today,reason=reason,
      note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉")
    assert x['recommend_date']
    return x
cos=[
 carry('3045',4,99,'12-16 三大法人 +1,716 張、真連買 3 天、反轉 L0、訊號A L3；防禦輪動轉弱（中↓），續抱不加碼'),
 carry('2412',6,97,'12-16 +1,147 張、真連買 10 天、反轉 L0、訊號A L3；防禦輪動轉弱，續抱不加碼'),
 carry('9933',0,90,'12-16 +475 張、真連買 10 天、反轉 L0、訊號A L3；核電題材降為持平，續抱不加碼'),
 carry('3044',2,66,'12-16 +138 張、反轉 L0、動能 +207%；續抱不加碼'),
 carry('2501',7,63,'12-16 +73 張（外資 -2,006）、反轉 L0；房市題材偏空，續抱不加碼'),
 carry('3023',2,52,'L4 待複核（佔比 7.1%、10 日累計 +2,427 張）；停損 266.85，最高警戒'),
]
rec=dict(recommend_date=T,stock_code='2382',stock_name='廣達',industry='AI伺服器（龍頭）',catalyst_theme='AI伺服器與半導體（超強↑）',
 recommend_price=264.0,target_price=285.1,stop_loss_pct=-10,stop_loss=237.6,settlement_days=10,position='5%',track='A',score=88,
 score_breakdown={'時事':22,'法人':21,'產業':19,'技術':10,'價格位置':6,'訊號A L2':10,'EPS':5,'冷門模式':-5},
 entry_rule='開盤高於 271.92（+3%）不追；低於 237.6 不進場',result='holding',dossier='三來源 ok',
 reason='12-16 三大法人 +2,165 張（外資 +267、投信 +1,024）、真連買 8 天、10 日 9 買 1 賣累計約 +1.1 萬張、近 5 日外資 +644 張；訊號A L2；反轉 L0；費半 +6%、Dell +8%；Q3 EPS YoY +66.2%、11 月營收 YoY +91.9%。弱點：昨日（12-16）12-10 那筆剛停損；月線與季線下；AI 基建融資疑慮標廣達偏空；AI伺服器龍頭模式近期勝率偏低')
t={"date":T,"version":"v8.3.11","phase":"before_market","settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"恐慌","score":-5,"defense_ratio":"60-75%","taiex_prev_close":36866.52,"taiex_as_of":"2026-12-16","vix":23.77,"sox_pct":5.99,"nasdaq_pct":1.48},
 "recommendations":[rec],"carry_over":[x['stock_code'] for x in cos],"carry_over_recommendations":cos,
 "opening_exits_today":prev['tomorrow_opening_exits'],"tomorrow_opening_exits":[],"track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],
 "pending_review":prev['pending_review'],
 "not_recommended_reasons":{"6213":"聯茂 102 分：不在買超 TOP50 且月線 +1.5%（法人現身門檻）","2345":"智邦 91 分：近 5 日外資賣超、真連買 1 天","2317":"鴻海 90 分：真連買 1 天","2453":"凌群 90 分：反轉 L1、真連買 1 天","2301":"光寶科 89 分：真連買 1 天","2353":"宏碁 88 分：真連買 1 天、催化未對齊","6285":"啟碁 88 分：動能>100%、5 日 +17.7%、近 5 日外資賣超","3443":"創意 85 分：真連買 0 天","3029":"零壹 79 分：真連買 2 天","6239":"力成 78 分：真連買 1 天"}}
json.dump(t,open(f'data/tracking/tracking_{T}.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok')
