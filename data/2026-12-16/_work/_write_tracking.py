import json
T='2026-12-16'
prev=json.load(open('data/tracking/tracking_2026-12-15.json',encoding='utf-8'))
old={r['stock_code']:r for r in prev['carry_over_recommendations']+prev['recommendations']}
keys=('stock_code','stock_name','industry','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','score','recommend_date')
def carry(c,d,today,reason):
    x={k:old[c].get(k) for k in keys}
    x['stop_loss']=round(x['recommend_price']*(1+x['stop_loss_pct']/100),2)
    x.update(result='holding',holding_days=d,holding_days_label=f'D{d}/10',today_score=today,reason=reason,
      note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉")
    return x
cos=[
 carry('2412',5,117,'12-15 三大法人 +8,034 張、真連買 10 天、反轉 L0、訊號A L3；續抱不加碼'),
 carry('3045',3,79,'+1,484 張、真連買 2 天、反轉 L0；續抱不加碼'),
 carry('2382',3,75,'+466 張（外資 -532）、真連買 7 天、反轉 L0；NVIDIA -3.56%（龍頭 L1）；收 258.5 距停損 1.3%，最高警戒'),
 carry('3023',1,75,'+21 張、真連買 5 天、反轉 L0；收 278 距停損 4.0%，最高警戒'),
 carry('3661',0,68,'+118 張、反轉 L0、動能轉高；續抱不加碼'),
 carry('3044',1,62,'+213 張（外資 -239）、真連買 5 天、反轉 L0；續抱不加碼'),
 carry('2501',6,59,'+153 張、真連買 9 天、反轉 L0；房市題材偏空、營收衰退；續抱不加碼'),
]
def rec(code,name,ind,theme,p,score,bd,reason):
    return dict(recommend_date=T,stock_code=code,stock_name=name,industry=ind,catalyst_theme=theme,recommend_price=p,
      target_price=round(p*1.08,1),stop_loss_pct=-10,stop_loss=round(p*0.9,2),settlement_days=10,position='5%',track='A',score=score,
      score_breakdown=bd,entry_rule=f'開盤高於 {round(p*1.03,2)}（+3%）不追；低於 {round(p*0.9,2)} 不進場',result='holding',dossier='三來源 ok',reason=reason)
recs=[
 rec('9933','中鼎','統包工程（industry_chains AI／tier_from_tracker「AI Factory電力架構與重電」）','核電重啟與能源政策',51.7,96,
   {'時事':15,'法人':11,'產業':13,'技術':12,'價格位置':5,'動能':15,'訊號A L3':15,'營收':5,'EPS':5},
   '12-15 三大法人 +484 張、真連買 10 天（10 買 0 賣）、10 日累計約 +1.7 萬張、近 5 日外資 +6,558 張；訊號A L3；反轉 L0；11 月營收 YoY +20.8%、Q3 EPS YoY +155.3%；核電重啟題材列名。弱點：12-09 推薦 @60.0 已於 12-14 停損、月線 -9.1%、5 日 -13.8%、單日買超縮小'),
 rec('4904','遠傳','電信（industry_chains 電信 tier_0）','防禦資金輪動／電信',107.5,95,
   {'時事':15,'法人':10,'產業':16,'技術':14,'價格位置':10,'動能':15,'訊號A L3':15},
   '12-15 三大法人 +495 張（外資 -252、投信 +190）、真連買 3 天、10 日 8 買 2 賣累計 +7,761 張、近 5 日外資 +729 張；訊號A L3；反轉 L0；月線 +2.5%、5 日 +2.9%；11 月營收 YoY +8.7%。弱點：當日外資賣超、買盤明顯降溫、季線壓在上方'),
]
t={"date":T,"version":"v8.3.11","phase":"before_market","settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"恐慌","score":-5,"defense_ratio":"60-75%","taiex_prev_close":36102.06,"taiex_as_of":"2026-12-15","vix":25.4,"sox_pct":-0.52,"nasdaq_pct":-0.87},
 "recommendations":recs,"carry_over":[x['stock_code'] for x in cos],"carry_over_recommendations":cos,
 "opening_exits_today":prev['tomorrow_opening_exits'],"tomorrow_opening_exits":[],"track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],"pending_review":[],
 "not_recommended_reasons":{"6213":"聯茂為處置股（禁止進場）","2609":"陽明 91 分但真連買 2 天、催化僅觀察級","3029":"零壹 88 分但近 5 日外資賣超、真連買 1 天","6669":"緯穎 88 分但 AI 伺服器鏈偏空","6285":"啟碁 86 分但動能>100%、近 5 日外資賣超","2327":"國巨 85 分但近 5 日外資賣超、10 日累計負","3706":"神達 83 分但催化未對齊","2542":"興富發房市題材偏空"}}
json.dump(t,open(f'data/tracking/tracking_{T}.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
print('ok')
