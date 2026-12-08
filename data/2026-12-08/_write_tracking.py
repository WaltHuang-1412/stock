import json
prev=json.load(open('data/tracking/tracking_2026-12-07.json',encoding='utf-8'))
def carry(code):
    for key in ('recommendations','carry_over_recommendations'):
        for r in prev.get(key,[]):
            if r['stock_code']==code:
                return {k:r[k] for k in ('stock_code','stock_name','industry','recommend_date','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track')}
def c(code,score,d,reason):
    x=carry(code); x.update(score=score,result='holding',holding_days=d,holding_days_label=f'D{d}/10',
      note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉",reason=reason)
    return x
cos=[c('1229',100,0,'重評 100 分（五維 65＋動能+15＋訊號A L3+15＋EPS+5）；12-07 三大法人 +1,487 張、真連買 4 天、反轉 L0'),
     c('5880',80,2,'重評 80 分（五維 60＋動能+15＋訊號A L3+15－營收5－金融弱模式5）；12-07 +103 張、反轉 L0、真連買 4 天'),
     c('2501',63,0,'重評 63 分（訊號A 已不在名單、不在當日 TOP50）；12-07 +150 張、反轉 L0、真連買 3 天；續抱不加碼')]
new={"stock_code":"2412","stock_name":"中華電","industry":"電信（industry_chains 電信 tier_0 電信龍頭）","recommend_date":"2026-12-08",
 "recommend_price":166.0,"target_price":179.28,"stop_loss_pct":-10,"stop_loss":149.4,"settlement_days":10,"position":"5%","track":"A","score":76,
 "result":"holding","holding_days":0,"holding_days_label":"D0/10",
 "entry_rule":"開盤高於 170.98（+3%）不追；低於 149.4 不進場",
 "score_breakdown":{"時事":15,"法人":25,"產業":16,"技術":11,"價格位置":11,"EPS":3,"龍頭預警L1_Broadcom":-5},
 "reason":"12-07 三大法人 +4,967 張（外資 +3,228、投信 +1,586），TOP50 平均排名 4.5；真連買 6 天、近 5 日外資 +29K 張；反轉 L0；月季線上；Q3 EPS +28.7%；避險資金轉進電信（中度催化）。弱點：10 日外資累計 -39K 張；12-04 才以失敗結算同一檔（-3.0%）；10 日要漲 8% 對電信股偏難",
 "dossier":"窗口內無法說會／除權息／重大訊息，三來源 ok；mentions 14 筆（防禦偏多；Broadcom 龍頭預警列名）"}
exits=[dict(x,category='持倉（已決事項）') for x in prev['tomorrow_opening_exits']]
t={"date":"2026-12-08","version":"v8.3.11","phase":"before_market",
 "settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"空頭","score":-2,"defense_ratio":"40-60%","taiex_prev_close":38886.28,"taiex_as_of":"2026-12-07","vix":23.26,"sox_pct":-3.96},
 "recommendations":[new],
 "carry_over":[x['stock_code'] for x in cos],
 "carry_over_recommendations":cos,
 "opening_exits_today":exits,
 "tomorrow_opening_exits":[],
 "track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],
 "pending_review":[],
 "not_recommended_reasons":{"2327":"91 分但 10 日 5買5賣、近 5 日三大 -749 張（Step 8 觀察）；12/09 法說；被動元件弱模式","2345":"覆寫後約 71 分，但 10 日 4買6賣、真連買 1 天（Step 8 觀察）","5876":"69 分未達 70"}}
json.dump(t,open('data/tracking/tracking_2026-12-08.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
print(len(exits),[x['stock_code'] for x in cos])
