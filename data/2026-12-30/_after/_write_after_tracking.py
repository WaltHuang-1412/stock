import json
D='2026-12-30'; P=lambda d:f'data/tracking/tracking_{d}.json'
L=lambda d:json.load(open(P(d),encoding='utf-8'))
def S(d,t): json.dump(t,open(P(d),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t=L(D)
W='D2 收盤 184.5 ≥ 目標 178.74（settlement_checker 判定達標），以收盤價入帳 +11.48%。資安族群走強，盤中最高 187.5。同日法人轉賣 -3,038 張（外資 -3,057、投信 -51），佔均量 27.2%，屬 L4；達標結案在先，不影響判定'
base=dict(result='success',actual_close=184.5,settled_date=D,settled_price=184.5,return_pct=11.48,holding_days=2)
t['removed_stocks']=[dict(stock_code='3029',stock_name='零壹',recommend_date='2026-12-28',recommend_price=165.5,**base,removal_reason=W,settled_by='達目標價')]
s=L('2026-12-28'); m=[r for r in s['recommendations'] if r['stock_code']=='3029' and r['result']=='holding']; assert len(m)==1
m[0].update(base,success_note=W,sync_note=f'{D} 盤後結算，同步寫入來源檔／removed_stocks／predictions'); S('2026-12-28',s)
N='settlement_checker 12-30 盤後輸出'
H={'2371':(25.65,0,0.2,'D0；收 25.65（+0.2%）；12-30 法人 -109 張（外資 -81、投信 -6），連買 3 天中斷，10 日 8 買 2 賣累計 +8,995 張；反轉 L2（賣超佔均量 1.9%），未達 L3/L4 出場標準；距停損 23.04 有 10.2% → 續抱、不加碼，12-31 若續賣升至 L3/L4 依規則處理'),
   '9933':(58.0,1,-0.34,'D1；收 58.0（+0.69%）；12-30 法人 +124 張（外資 +383、投信 0），真連買 7 天、10 日 9 買 1 賣累計 +3,486 張；反轉 L0；距停損 51.84 有 10.6%；買超連兩日縮小 → 續抱')}
for r in t['recommendations']+t['carry_over_recommendations']:
    c=r['stock_code']
    if c=='3029': r.update(base,close_price=184.5,change_percent=8.21,holding_days_label='D2/10',success_note=W,holding_days_note=N); continue
    cl,d,chg,st=H[c]; rp=r['recommend_price']
    r.update(close_price=cl,actual_close=cl,change_percent=chg,return_pct=round((cl-rp)/rp*100,2),result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=st,holding_days_note=N)
for r in t['opening_exits_today']: r['execution']='無法確認：my_holdings.yaml 仍顯示持有'
E=lambda c,n,why:dict(stock_code=c,stock_name=n,category='持倉（已決事項）',reason=why)
t['tomorrow_opening_exits']=[
 E('6770','力積電','鐵律① 收 47.9<停損 73.26；12-30 +1,865 張（外資 +1,227）、L0；已決不重評'),
 E('2337','旺宏','鐵律① 收 61.3<停損 147.6；12-30 +3,426 張（外資 +3,053）、L0；已決不重評'),
 E('2313','華通','鐵律① 收 186.0<停損 235.98；12-30 -7,016 張（外資 -6,529）佔均量 15.6%、L4、10 日累計約 -31K 張；已決不重評'),
 E('3090','日電貿','鐵律① 收 122.0<停損 256.5；12-30 +270 張（外資 +235）、L0；已決不重評'),
 E('1301','台塑','11-06 出場決議；收 60.2>停損 54.08（未觸發）；12-30 +580 張、10 日累計 -8,243 張（狀態不明）；已決不重評'),
 E('4938','和碩','11/12 已決維持；收 94.5>停損 76.5；12-30 +4,479 張（外資 -5,634、投信 +10,001）、真連買 10 天、L0'),
 E('2330','台積電零股','L3/L4 已決沿用；收 2,175；12-30 +1,622 張（外資 +127、投信 +275）、L0；yaml 無 stop_loss 欄位')]
t['pending_review']=[]; t['tomorrow_recommendations']=[]
ob=lambda c,n,s,why:dict(stock_code=c,stock_name=n,score=s,source='after_market',note=why)
t.setdefault('track_b_observations',[]).extend([
 ob('2615','萬海',91,'篩選①未過：當日時事 0 提及；真連買 9 天、外資近 5 日 +4,415 張、L0'),
 ob('2609','陽明',89,'篩選①未過：貨櫃僅在觀察區且點名→；真連買 10 天、外資近 5 日轉正 +4,021 張、L0'),
 ob('2454','聯發科',80,'法人現身門檻未過（不在 TOP50、乖離 +1.7%）；真連買 2 天；🔴ASIC↑'),
 ob('3703','欣陸',75,'篩選①未過：當日時事 0 提及；真連買 9 天'),
 ob('2344','華邦電',70,'篩選①未過：記憶體主題↓且點名↓；真連買 3 天、外資近 5 日約 +12K 張'),
 ob('2006','東和鋼鐵',64,'<70；題材僅🟢中度；真連買 5 天'),
 ob('2327','國巨*',None,'12-30 轉 L4（-1,473 張，佔均量 8.0%），排除'),
 ob('2317','鴻海',None,'12-30 轉 L4（-3,596 張，佔均量 14.9%），排除'),
 ob('3481','群創',None,'12-30 轉 L2（-1,040 張，佔均量 2.0%），連買中斷')])
t['phase']='after_market'
t['market_context'].update(taiex_close=39075.91,taiex_close_chg_pct=0.78,taiex_close_as_of=D,foreign_net_1230_bn=-164.41,trust_net_1230_bn=14.92,dealer_net_1230_bn=64.05,total_net_1230_bn=-85.44)
t['yesterday_verification']={'settled':['3029'],'results':[dict(stock_code=r['stock_code'],stock_name=r['stock_name'],result=r['result'],return_pct=r['return_pct'],close_price=r['close_price']) for r in t['recommendations']],
 'accuracy':dict(settled_today=1,success=1,fail=0,cumulative_pct=53.8,cumulative_success=435,cumulative_fail=373),'note':'holding 不計入勝率'}
t['after_market_review']={'t86_note':'12-30 T86 於 16:31 已可取得並寫入快取（初版，隔日可能修訂）',
 'taiex':'收 39,075.91（+301.47 點、+0.78%，TWSE FMTQIK）；三大法人 -85.44 億（外資 -164.41、投信 +14.92、自營 +64.05）',
 'settled':['3029 零壹 success +11.48%'],'origin_files_written':['tracking_2026-12-28.json'],'new_exit_decision':[],
 'not_recommended':'TOP50 買超 50 檔：持倉 5、5 日>10% 3、動能>100% 5、10 日累計為負或狀態不明 11、進入評分 26；另評觀察股 6 檔（4 檔反轉排除、2 檔評分）；通過全部門檻 0 檔',
 'flow_defects':'reversal_alert 10 日窗口計入 12-25 休市日，實際只涵蓋 9 個交易日（2409 友達累計正負因此相反）；待裁示：篩選①是否包含🟢中度'}
S(D,t); print('ok')
