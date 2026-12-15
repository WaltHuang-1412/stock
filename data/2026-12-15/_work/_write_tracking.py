import json
T='2026-12-15'
prev=json.load(open('data/tracking/tracking_2026-12-14.json',encoding='utf-8'))
def src(d,c):
    t=json.load(open(f'data/tracking/tracking_{d}.json',encoding='utf-8'))
    return next(r for r in t.get('recommendations',[])+t.get('track_b_recommendations',[]) if r['stock_code']==c)
keys=('stock_code','stock_name','industry','recommend_price','target_price','stop_loss_pct','stop_loss','settlement_days','position','track','score')
def carry(c,rd,d,today,reason):
    s=src(rd,c); x={k:s.get(k) for k in keys}
    x['recommend_date']=rd
    x['stop_loss']=round(x['recommend_price']*(1+x['stop_loss_pct']/100),2)
    x.update(result='holding',holding_days=d,holding_days_label=f'D{d}/10',today_score=today,reason=reason,
      note=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {x['recommend_price']}／停損 {x['stop_loss']}，不重複建倉")
    return x
cos=[
 carry('2412','2026-12-08',4,114,'三大法人 +3,246 張、真連買 10 天、反轉 L0、訊號A L3；續抱不加碼'),
 carry('3045','2026-12-10',2,85,'+550 張（外資 -264）、真連買 1 天、反轉 L0、訊號A L2；續抱不加碼'),
 carry('3023','2026-12-14',0,74,'+191 張、真連買 4 天、反轉 L0；續抱'),
 carry('3044','2026-12-14',0,72,'+187 張（外資 -171）、真連買 4 天、反轉 L0；續抱'),
 carry('2382','2026-12-10',2,71,'+1,716 張、反轉 L0；NVIDIA -3.07%（龍頭 L1）；距停損 3.7%，最高警戒、不加碼'),
 carry('2501','2026-12-07',5,47,'+261 張、真連買 8 天、反轉 L0；11 月營收連續衰退、房市題材偏空；續抱不加碼'),
]
p=4040.0
recs=[dict(recommend_date=T,stock_code='3661',stock_name='世芯-KY',industry='IC設計／ASIC設計服務（industry_chains 半導體、IC設計 tier_0）',
  catalyst_theme='ASIC客製化晶片需求鏈',recommend_price=p,target_price=round(p*1.08,1),stop_loss_pct=-10,stop_loss=round(p*0.9,2),
  settlement_days=10,position='5%',track='A',score=91,
  score_breakdown={'時事':22,'法人':17,'產業':17,'技術':14,'價格位置':11,'動能':15,'EPS':3,'龍頭預警':-5,'外資持股比':-3},
  entry_rule=f'開盤高於 {round(p*1.03,1)}（+3%）不追；低於 {round(p*0.9,2)} 不進場',result='holding',dossier='三來源 ok',
  reason='12-14 三大法人 +786 張（外資 +512）、真連買 3 天、10 日 6 買 4 賣累計 +2,612 張、近 5 日外資 +520 張；法人買超 TOP50；反轉 L0；11 月營收 YoY +520.9%、Q3 EPS YoY +129.8%。弱點：毛利率季減 16.8pp、外資持股比週減 0.36、AMD 龍頭 L1、近兩日振幅大（-9.5% 後 +7.3%）')]
t={"date":T,"version":"v8.3.11","phase":"before_market","settings":{"stop_loss_pct":-10,"settlement_days":10},
 "market_context":{"regime":"恐慌","score":-4,"defense_ratio":"60-75%","taiex_prev_close":37028.17,"taiex_as_of":"2026-12-14","vix":24.61,"sox_pct":-3.07,"nasdaq_pct":-1.18},
 "recommendations":recs,"carry_over":[x['stock_code'] for x in cos],"carry_over_recommendations":cos,
 "opening_exits_today":[dict(x) for x in prev['tomorrow_opening_exits']],"tomorrow_opening_exits":[],"track_b_recommendations":[],
 "stale_series":[{"stock_code":"2867","stock_name":"三商壽","note":"序列查詢失敗（併購停牌），凍結判定"}],
 "pending_review":[],
 "not_recommended_reasons":{"2317":"鴻海 102 分但真連買 1 天、催化偏空","6213":"聯茂為處置股（禁止進場），今日法說","2609":"陽明 101 分但真連買 1 天","3231":"緯創 96 分但真連買 1 天、催化偏空","2890":"永豐金 88 分但近 5 日外資 -18K","9933":"中鼎 88 分但催化未對齊，12-14 剛停損","2345":"智邦 5 日 +13.7%、外資賣","2892":"第一金近 5 日外資 -26K"}}
json.dump(t,open(f'data/tracking/tracking_{T}.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
tot=0
for r in cos+recs:
    print(r['stock_code'],r['recommend_date'],r['recommend_price'],r['target_price'],r['stop_loss'],r['position'])
