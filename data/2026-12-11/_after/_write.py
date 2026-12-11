import json
D='2026-12-11'; T=f'data/tracking/tracking_{D}.json'
def load(p): return json.load(open(p,encoding='utf-8'))
def save(o,p): json.dump(o,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t=load(T); t['phase']='after_market'
st={'1229':(41.05,1.61,4,'今日三大法人 +1,312 張（外資 +1,461）、真連買 8 天；反轉 L0 → 續抱不加碼'),
'2501':(22.0,1.62,4,'今日 +44 張（外資 +226）、真連買 7 天；L0 → 續抱不加碼'),
'2412':(168.5,1.51,3,'今日 +1,369 張（外資 +730）、真連買 10 天；L1（買超減速） → 續抱不加碼'),
'9933':(57.4,-4.33,2,'今日 +1,139 張（外資 +742）、真連買 10 天；L1；距停損 5.9% → 續抱不加碼'),
'3045':(128.0,0.39,1,'今日 -314 張（外資 +1,343、投信 -1,804）；L2（佔日均量 3.8%） → 續抱不加碼、密切觀察'),
'2382':(261.5,-2.61,1,'今日 +1,681 張（投信 +1,222、外資 +87）、真連買 5 天；L0；距停損 2.5% → 續抱、最高警戒')}
why='停損出場：12-11 收盤 40.45（跌停）低於停損 41.04；當日加權 -5.31%。法人小買 +178 張，非法人出貨觸發'
for r in t['recommendations']+t['carry_over_recommendations']:
    k=r['stock_code']
    if k=='1808':
        r.update(result='fail',actual_close=40.45,close_price=40.45,settled_date=D,settled_price=40.45,return_pct=-11.29,change_percent=-11.29,holding_days=1,holding_days_label='D1/10',fail_reason=why)
        r.pop('note',None); continue
    c,p,d,h=st[k]
    r.update(actual_close=c,close_price=c,return_pct=p,change_percent=p,result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=f'D{d}；收 {c}（{p:+.1f}%）；{h}')
    r['note']=f"⏳沿用進行中追蹤 D{d}/10，維持原進場價 {r['recommend_price']}／停損 {r['stop_loss']}，不重複建倉"
t['removed_stocks']=[dict(stock_code='1808',stock_name='潤隆',recommend_date='2026-12-10',recommend_price=45.6,result='fail',settled_date=D,settled_price=40.45,actual_close=40.45,return_pct=-11.29,holding_days=1,removal_reason=why,settled_by='settlement_checker 鐵律①停損')]
src='data/tracking/tracking_2026-12-10.json'; s=load(src); n=0
for r in s['recommendations']:
    if r['stock_code']=='1808':
        r.update(result='fail',actual_close=40.45,close_price=40.45,settled_date=D,settled_price=40.45,return_pct=-11.29,fail_reason=why,holding_days=1,sync_note='12-11 盤後回寫'); n+=1
assert n==1; save(s,src)
H=[('6770','力積電','鐵律① 12-11 收 47.25<停損 73.26（已決沿用）；今日 L4'),('2337','旺宏','鐵律① 12-11 收 61.4<停損 147.6（已決沿用）；今日 L4'),
('2313','華通','鐵律① 12-11 收 203.5<停損 235.98（已決沿用）；今日 L4'),('3090','日電貿','鐵律① 12-11 收 110.0<停損 256.5（已決沿用）'),
('1301','台塑','11-06 出場決議（已決沿用）；12-11 收 56.0>停損 54.08；今日 L4（-7,628 張）'),('4938','和碩','11/12 已決維持；12-11 收 80.1>停損 76.5；今日 L4（-652 張）'),('2330','台積電零股','L3/L4 已決沿用；12-11 仍 L4（-7,292 張）')]
t['tomorrow_opening_exits']=[dict(stock_code=c,stock_name=x,category='持倉（已決事項）',reason=w) for c,x,w in H]
t['pending_review']=[]
base=dict(recommend_date='2026-12-14',stop_loss_pct=-10,settlement_days=10,track='A',dossier='三來源 ok')
t['tomorrow_recommendations']=[
 dict(base,stock_code='3044',stock_name='健鼎',industry='PCB／ABF載板（industry_chains 僅 tier_from_tracker 待審區；主題「ABF載板/PCB基板漲價」）',catalyst_theme='ABF載板/PCB基板漲價（含CCL、玻纖布、銅箔、鑽針）',
  recommend_price=482.0,target_price=520.6,stop_loss=433.8,position='5%',score=91,
  score_breakdown={'時事':18,'法人':21,'產業':14,'技術':12,'價格位置':6,'動能':10,'營收':5,'EPS':5},
  entry_rule='開盤高於 496.5（+3%）不追；低於 433.8 不進場；12-14 盤前依美股重新確認',
  reason='12-11 三大法人 +1,140 張（外資 +971）、真連買 3 天、10 日 8 買 2 賣累計 +3,859 張；法人買超 TOP20；反轉 L0；11 月營收 YoY +117.9%、Q3 EPS YoY +112%。弱點：當日 -6.9%、月線季線之下；大盤恐慌'),
 dict(base,stock_code='3023',stock_name='信邦',industry='連接器（industry_chains AI tier_2；主題「AI晶片高階測試與先進製程設備」）',catalyst_theme='AI晶片高階測試與先進製程設備',
  recommend_price=296.5,target_price=320.2,stop_loss=266.85,position='5%',score=76,
  score_breakdown={'時事':18,'法人':6,'產業':14,'技術':12,'價格位置':13,'動能':10,'EPS':3},
  entry_rule='開盤高於 305.0（+3%）不追；低於 266.85 不進場；12-14 盤前依美股重新確認',
  reason='真連買 3 天、10 日 9 買 1 賣累計 +3,482 張、近 5 日外資 +365 張；反轉 L0；月線季線之上、當日平盤收（大盤 -5.31%）；11 月營收 YoY +35.3%、Q3 EPS YoY +24%。弱點：今日買超僅 35 張、不在 TOP50；公司澄清未發布財測')]
px={'date':D,'1229':41.05,'2501':22.0,'2412':168.5,'9933':57.4,'1808':40.45,'3045':128.0,'2382':261.5,'6770':47.25,'2337':61.4,'2313':203.5,'3090':110.0,'1301':56.0,'4938':80.1,'2330':2010.0,'TAIEX':36814.39}
t['after_market_prices']=px
t['data_quality_after']={'t86':'2026-12-11（當日初版，之後可能修訂）','market_net':'三大法人 -707.9 億（外資 -501.9、投信 -97.5、自營商 -108.5）'}
res=[dict(stock_code=r['stock_code'],result=r['result'],return_pct=r['return_pct'],close_price=r['close_price']) for r in t['recommendations']+t['carry_over_recommendations']]
t['yesterday_verification']=dict(accuracy='待更新',settled=['1808'],results=res)
save(t,T)
