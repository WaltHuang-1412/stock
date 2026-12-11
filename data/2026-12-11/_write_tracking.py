import json
prev=json.load(open('data/tracking/tracking_2026-12-10.json',encoding='utf-8'))
src={r['stock_code']:r for r in prev['recommendations']+prev['carry_over_recommendations']}
keys=('stock_code','stock_name','industry','recommend_date','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','score')
def carry(code,d,reason,today=None):
    x={k:src[code][k] for k in keys}
    x['stop_loss']=round(x['recommend_price']*(1+x['stop_loss_pct']/100),2)
    x.update(result='holding',holding_days=d,holding_days_label=f'D{d}/10',
      note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉",reason=reason)
    if today: x['today_score']=today
    return x
cos=[
 carry('2412',2,'今日重評 81 分（通過全部門檻）；12-10 三大法人 +3,037 張（外資 +2,700）、真連買 9 天、反轉 Level 0',81),
 carry('9933',1,'12-10 +1,977 張、真連買 10 天、反轉 L0、訊號A L3；當日資料源無提及',104),
 carry('3045',0,'12-10 +602 張、真連買 9 天、反轉 L0、訊號A L3；11 月 EPS 0.9 元、年增近 1 倍',92),
 carry('1229',3,'12-10 +2,482 張、真連買 7 天、反轉 L0；續抱不加碼'),
 carry('2501',3,'12-10 +1,066 張、真連買 6 天、反轉 L0；距目標 2.3%；續抱不加碼'),
 carry('1808',0,'12-10 -65 張、反轉 L2；密切觀察；當日資料源無提及'),
 carry('2382',0,'12-10 +525 張、反轉 L0；NVIDIA -5.46% 龍頭預警 L2；停損 -5%（255.07），最高警戒、不加碼'),
]
t={"date":"2026-12-11","version":"v8.3.11","phase":"before_market","settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"恐慌","score":-5,"defense_ratio":"60-75%","taiex_prev_close":38880.12,"taiex_as_of":"2026-12-10","vix":26.23,"sox_pct":-4.69,"nasdaq_pct":-3.03},
 "recommendations":[],"carry_over":[x['stock_code'] for x in cos],"carry_over_recommendations":cos,
 "opening_exits_today":[dict(x) for x in prev['tomorrow_opening_exits']],"tomorrow_opening_exits":[],"track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],
 "pending_review":[],
 "withdrawn_recommendations":[{"stock_code":"6239","stock_name":"力成","from":"12-10 盤後預排（82 分，參考價 205.0）","reason":"今日重評 78 分；DRAM 主題方向轉↓（DDR 現貨連跌）、美光 -3.97%、費半 -4.69%，準確率篩選①催化對齊未過；同類歷史勝率 30%（10 筆）。不建倉、不計入準確率"}],
 "not_recommended_reasons":{"3044":"健鼎 98 分但真連買僅 2 天","1802":"台玻 95 分但近 5 日外資賣超、真連買 1 天","3035":"智原 93 分但近 5 日外資賣超、真連買 1 天",
  "2454":"聯發科 86 分但近 5 日外資 -558 張、真連買 1 天","5880":"合庫金 86 分但真連買 1 天","5876":"上海商銀 81 分但遭金管會裁罰（催化未對齊）","2002":"中鋼 78 分但動能 +500%","6239":"力成催化未對齊（撤回）"}}
json.dump(t,open('data/tracking/tracking_2026-12-11.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
print(len(cos),len(t['opening_exits_today']),[(x['stock_code'],x['stop_loss'],x['target_price']) for x in cos])
