import json
prev=json.load(open('data/tracking/tracking_2026-12-09.json',encoding='utf-8'))
src={r['stock_code']:r for r in prev['recommendations']+prev['carry_over_recommendations']}
keys=('stock_code','stock_name','industry','recommend_date','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','score')
def carry(code,d,reason,today=None):
    x={k:src[code][k] for k in keys}
    x.update(result='holding',holding_days=d,holding_days_label=f'D{d}/10',
        note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉",reason=reason)
    if today: x['today_score']=today
    return x
cos=[carry('2412',1,'今日重評 102 分；12-09 三大法人 +3,423 張（外資 +3,289）、真連買 8 天、反轉 L0、訊號A L2',102),
     carry('9933',0,'今日重評 86 分；12-09 +1,207 張、真連買 10 天、反轉 L0、訊號A L2',86),
     carry('1229',2,'12-09 +1,730 張、真連買 6 天、反轉 L0；動能 +329%，若為新單會排除；續抱不加碼（score 欄為原推薦分數）'),
     carry('2501',2,'12-09 +393 張、真連買 5 天、反轉 L0；動能 +500%，若為新單會排除；續抱不加碼（score 欄為原推薦分數）')]
def new(code,name,ind,px,pct,pos,score,bd,reason,dossier):
    stop=round(px*(1+pct/100),2); tgt=round(px*1.08,2)
    return {"stock_code":code,"stock_name":name,"industry":ind,"recommend_date":"2026-12-10","recommend_price":px,"target_price":tgt,
      "stop_loss_pct":pct,"stop_loss":stop,"settlement_days":10,"position":pos,"track":"A","score":score,"result":"holding","holding_days":0,"holding_days_label":"D0/10",
      "entry_rule":f"開盤高於 {round(px*1.03,1)}（+3%）不追；低於 {stop} 不進場","score_breakdown":bd,"reason":reason,"dossier":dossier}
recs=[
 new('1808','潤隆','建設營建（台灣房市 中度催化；產業鏈未列核心）',45.6,-10,'10%',91,
  {"時事":12,"法人":17,"產業":10,"技術":12,"價格位置":15,"動能":10,"訊號A_L2":10,"EPS":5},
  "12-09 三大法人 +865 張（外資 +884）、真連買 10 天、10 日累計 +12K 張、近 5 日外資 +5,274 張；反轉 L0；訊號A L2；月線上 +15.4%；Q3 EPS YoY +536%。營收快取仍為 10 月，本因子未採計。弱點：10 個交易日由 33.35 漲至 45.6（+37%）且中間曾單日大幅回落；當日時事資料無提及；題材弱",
  "三來源 ok；無法說會／除權息／重訊；mentions 0 筆"),
 new('3045','台灣大','電信（industry_chains 電信；AI以外資金輪動：防禦 中度催化）',127.5,-10,'10%',83,
  {"時事":15,"法人":21,"產業":16,"技術":10,"價格位置":11,"動能":0,"訊號A_L2":10},
  "12-09 三大法人 +1,266 張（外資 +1,546）、真連買 8 天、10 日累計 +35K 張、近 5 日外資 +17K 張；反轉 L0；訊號A L2；月季線上（月線 +1.8%）；電信類歷史勝率 71%。營收快取仍為 10 月，本因子未採計。弱點：防禦股，大盤若強彈相對落後；近 5 日已漲 4.1%",
  "三來源 ok；無法說會／除權息／重訊；mentions 8 筆"),
 new('2382','廣達','AI伺服器（龍頭）',268.5,-5,'5%',79,
  {"時事":22,"法人":20,"產業":19,"技術":12,"價格位置":6,"動能":0,"EPS":5,"AI伺服器龍頭冷門模式":-5},
  "🔥超強催化覆寫（動能 +500%）：倉位 5%、停損 -5%。12-09 三大法人 +986 張、真連買 3 天、近 5 日外資 +4,294 張、反轉 L0；Q3 EPS YoY +66%；11 月營收年增（revenue_check +91.9%，未回檔 2% 不加分）。弱點：10 日中 5 天賣超；輝達治理危機列為利空鏈；AI伺服器龍頭歷史勝率 15.4%；覆寫型推薦過往多在 D0-D1 轉法人大賣",
  "三來源 ok；無法說會／除權息／重訊；mentions 50 筆（利多：11月營收、明年 ODM 展望；利空：輝達調查、AI 融資疑慮、OpenAI 營收落差）")]
exits=[dict(x) for x in prev['tomorrow_opening_exits']]
t={"date":"2026-12-10","version":"v8.3.11","phase":"before_market","settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"恐慌","score":-5,"defense_ratio":"60-75%","taiex_prev_close":38633.29,"taiex_as_of":"2026-12-09","vix":20.73,"sox_pct":3.29},
 "recommendations":recs,"carry_over":[x['stock_code'] for x in cos],"carry_over_recommendations":cos,
 "opening_exits_today":exits,"tomorrow_opening_exits":[],"track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],
 "pending_review":[],
 "not_recommended_reasons":{
  "2317":"103 分但真連買僅 2 天","3044":"102 分但近 5 日外資 -79 張、真連買 1 天","2344":"97 分但近 5 日外資 -6,830 張","3006":"93 分但真連買 1 天",
  "1303":"88 分但今日 14:30 法說會且真連買 1 天（取消昨日盤後預排）","5388":"78 分；法人量小、外資持股比週減、當日無提及","5876":"70 分；不在強催化鏈、今日公告 11 月自結損益","6669":"69 分未達門檻"}}
json.dump(t,open('data/tracking/tracking_2026-12-10.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
print([(r['stock_code'],r['target_price'],r['stop_loss'],r['entry_rule']) for r in recs],len(exits))
