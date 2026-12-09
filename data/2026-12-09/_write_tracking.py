import json
prev=json.load(open('data/tracking/tracking_2026-12-08.json',encoding='utf-8'))
src={r['stock_code']:r for r in prev['recommendations']+prev['carry_over_recommendations']}
keys=('stock_code','stock_name','industry','recommend_date','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','score')
def carry(code,d,reason):
    x={k:src[code][k] for k in keys}
    x.update(result='holding',holding_days=d,holding_days_label=f'D{d}/10',
        note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉",reason=reason)
    return x
cos=[carry('2412',0,'重評 70 分（動能 +53.7% 扣 10）；12-08 三大法人 +8,368 張、真連買 7 天、反轉 L0'),
     carry('1229',1,'12-08 +1,315 張、真連買 5 天、反轉 L0；動能 +234%，若為新單會排除；續抱不加碼（score 欄為原推薦分數）'),
     carry('5880',3,'12-08 -526 張、反轉 L2（佔量 4.4%）、動能 +193%；續抱密切觀察不加碼（score 欄為原推薦分數）'),
     carry('2501',1,'12-08 +1,385 張、真連買 4 天、反轉 L0；動能 +193%，若為新單會排除；續抱不加碼（score 欄為原推薦分數）')]
new={"stock_code":"9933","stock_name":"中鼎","industry":"統包工程（industry_chains AI／tier_from_tracker「AI Factory電力架構與重電」）",
 "recommend_date":"2026-12-09","recommend_price":60.0,"target_price":64.8,"stop_loss_pct":-10,"stop_loss":54.0,"settlement_days":10,
 "position":"10%","track":"A","score":99,"result":"holding","holding_days":0,"holding_days_label":"D0/10",
 "entry_rule":"開盤高於 61.8（+3%）不追；低於 54.0 不進場",
 "score_breakdown":{"時事":14,"法人":21,"產業":14,"技術":12,"價格位置":13,"動能":10,"訊號A_L2":10,"EPS":5,"外資持股比":5,"重電冷門模式":-5},
 "reason":"12-08 三大法人 +2,788 張（外資 +3,309）、真連買 10 天、10 日累計 +23K 張、近 5 日外資 +10K 張；反轉 L0；訊號A L2；月季線上（月線 +7.9%）；Q3 EPS YoY +155%；外資持股比週 +0.52%（12-03）；10 月營收 YoY +53.9%（未回檔不加分）。弱點：11-23 以來已漲 15.6%；前 10 月累計營收年減 6.7%；題材僅中度；重電類歷史勝率 26.7%",
 "dossier":"三來源 ok；無法說會／除權息；今日重訊 3 則皆為子公司俊鼎事項（股利、會計主管異動、競業解除），中性；mentions 6 筆"}
exits=[dict(x) for x in prev['tomorrow_opening_exits']]
t={"date":"2026-12-09","version":"v8.3.11","phase":"before_market",
 "settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"恐慌","score":-5,"defense_ratio":"60-75%","taiex_prev_close":38976.81,"taiex_as_of":"2026-12-08","vix":21.83,"sox_pct":-0.65},
 "recommendations":[new],
 "carry_over":[x['stock_code'] for x in cos],
 "carry_over_recommendations":cos,
 "opening_exits_today":exits,
 "tomorrow_opening_exits":[],
 "track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],
 "pending_review":[],
 "not_recommended_reasons":{
  "3481":"105 分但真連買僅 2 天（Step 8 觀察）","3231":"101 分但今日法說會，不開新倉","2002":"95 分但近 5 日外資 -7,053 張",
  "1301":"91 分但真連買 1 天，且持倉有出場決議","3706":"88 分但真連買 1 天","2382":"78 分，今日法說會且真連買 2 天"}}
json.dump(t,open('data/tracking/tracking_2026-12-09.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
print(len(exits),t['carry_over'])
