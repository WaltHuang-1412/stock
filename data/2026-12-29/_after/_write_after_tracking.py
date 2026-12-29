import json
D='2026-12-29'; P=lambda d:f'data/tracking/tracking_{d}.json'
L=lambda d:json.load(open(P(d),encoding='utf-8'))
def S(d,t): json.dump(t,open(P(d),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
t=L(D)
WHY={
 '3023':'D10 收盤 323.5 ≥ 目標 320.2（settlement_checker 判定達標）；同日亦為 12-28 盤後定案的鐵律③ L4 開盤出場（12-28 賣超 -599 張佔前 5 日均量 17.6%）。依規定以 12-29 收盤 323.5 入帳（+9.11%；開盤價 302.5 計為 +2.02%）。出場當日法人轉買 +120 張（外資 +855、投信 -758），已決事項不重評',
 '2412':'鐵律③法人反轉 L4 出場（12-28 賣超 -1,837 張佔前 5 日均量 18.5%，12-28 盤後定案 12-29 開盤出場）；依規定以 12-29 收盤 172.0 入帳（-0.29%；開盤價 170.5 計為 -1.16%）。出場當日法人續賣 -1,272 張（外資 +2,565、投信 -4,335），仍為 L4（14.2%）',
}
#        rec_date      rp   close  res      days chg  open
X={'3023':('2026-12-14',296.5,323.5,'success',10,4.69,302.5,'信邦','達目標價（同日亦為鐵律③已決出場、D10 到期）'),
   '2412':('2026-12-23',172.5,172.0,'fail',3,1.78,170.5,'中華電','鐵律③法人反轉 L4（已決事項）')}
t['removed_stocks']=[]
for c,(rd,rp,cl,res,dd,chg,op,nm,by) in X.items():
    ret=round((cl-rp)/rp*100,2); oret=round((op-rp)/rp*100,2)
    key='success_note' if res=='success' else 'fail_reason'
    base=dict(result=res,actual_close=cl,settled_date=D,settled_price=cl,return_pct=ret,holding_days=dd)
    t['removed_stocks'].append(dict(stock_code=c,stock_name=nm,recommend_date=rd,recommend_price=rp,**base,open_price=op,open_return_pct=oret,removal_reason=WHY[c],settled_by=by))
    for r in t['carry_over_recommendations']:
        if r['stock_code']==c: r.update(base,close_price=cl,change_percent=chg,holding_days_label=f'D{dd}/10',**{key:WHY[c]},holding_days_note='settlement_checker 12-29 盤後輸出')
    s=L(rd); m=[r for r in s['recommendations'] if r['stock_code']==c and r['result']=='holding']; assert len(m)==1,(c,len(m))
    m[0].update(base,**{key:WHY[c]},sync_note=f'{D} 盤後結算，同步寫入來源檔／removed_stocks／predictions'); S(rd,s)
H={
 '3029':(170.5,1,3.96,'D1；收 170.5（+3.02%）；12-29 法人 +1,096 張（外資 +1,022、投信 -92），真連買 5 天、10 日 8 買 2 賣累計 +5,319 張；反轉 L0；距停損 157.23 有 7.8%；近 6 日週轉率 47.2%，接近注意門檻 → 續抱，收盤跌破 157.23 出場'),
 '9933':(58.2,0,1.04,'D0；收 58.2（+1.04%）；12-29 法人 +294 張（外資 +409、投信 0、自營 -115），真連買 6 天、10 日 9 買 1 賣累計 +3,846 張；反轉 L0；距停損 51.84 有 10.9%；買超縮小、已不在 TOP50 → 續抱，收盤跌破 51.84 出場'),
}
for r in t['recommendations']+[x for x in t['carry_over_recommendations'] if x['stock_code'] in H]:
    c,d,chg,st=H[r['stock_code']]; rp=r['recommend_price']
    r.update(close_price=c,actual_close=c,change_percent=chg,return_pct=round((c-rp)/rp*100,2),result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=st,holding_days_note='settlement_checker 12-29 盤後輸出')
for r in t['opening_exits_today']:
    if r['stock_code'] in X: r['execution']='已以 12-29 收盤價入帳結算'
    else: r['execution']='無法確認：my_holdings.yaml 仍顯示持有'
E=lambda c,n,why:dict(stock_code=c,stock_name=n,category='持倉（已決事項）',reason=why)
t['tomorrow_opening_exits']=[
 E('6770','力積電','鐵律① 收 47.9<停損 73.26；12-29 +12,764 張（外資 +9,356）、L0；已決不重評'),
 E('2337','旺宏','鐵律① 收 60.6<停損 147.6；12-29 +4,932 張（外資 +3,908）、L0；已決不重評'),
 E('2313','華通','鐵律① 收 190.0<停損 235.98；12-29 +8,359 張（外資 +3,488、投信 +3,366）、10 日累計約 -27K 張（狀態不明）；已決不重評'),
 E('3090','日電貿','鐵律① 收 122.0<停損 256.5；12-29 -216 張佔前 5 日均量 11.8%、L4；已決不重評'),
 E('1301','台塑','11-06 出場決議；收 59.8>停損 54.08（未觸發）；12-29 +3,727 張、10 日累計約 -15K 張（狀態不明）；已決不重評'),
 E('4938','和碩','11/12 已決維持；收 93.2>停損 76.5；12-29 +4,296 張（外資 -1,768、投信 +6,008）、真連買 9 天、L0'),
 E('2330','台積電零股','L3/L4 已決沿用；收 2,140；12-29 +992 張（外資 -655、投信 +693）、L0；yaml 無 stop_loss 欄位'),
]
t['pending_review']=[]; t['tomorrow_recommendations']=[]
ob=lambda c,n,s,why:dict(stock_code=c,stock_name=n,score=s,source='after_market',note=why)
t.setdefault('track_b_observations',[]).extend([
 ob('2317','鴻海',101,'外資近 5 日 -9,772 張（篩選②未過），投信 +30K 對作；真連買 9 天；12-30 若外資近 5 日轉正可重評'),
 ob('2454','聯發科',95,'Step 8 未過：真連買僅 1 天；🔴ASIC↑、光通訊↑ 點名，外資近 5 日 +2,177 張；連買達 3 天再評'),
 ob('2303','聯電',93,'外資近 5 日約 -42K 張（篩選②未過）；真連買 1 天；🔴成熟製程漲價↑'),
 ob('2327','國巨*',91,'篩選①未過：僅對應🟢中度「被動元件缺貨漲價」且點名→；真連買已滿 3 天；投信近 5 日 -5,846 張對作'),
 ob('2345','智邦',89,'法人現身門檻未過（不在 TOP50、乖離 +4.0%）；真連買 1 天'),
 ob('3481','群創',79,'篩選①未過：僅對應🟢中度「先進封裝」；真連買 3 天；面板族群歷史勝率 12.5%（16 筆）'),
 ob('1514','亞力',74,'法人現身門檻未過（不在 TOP50、乖離 +4.9%）；真連買 4 天但合計僅約 330 張'),
])
t['phase']='after_market'
t['market_context'].update(taiex_close=38774.44,taiex_close_chg_pct=2.39,taiex_close_as_of=D,foreign_net_1229_bn=224.44,trust_net_1229_bn=80.55,dealer_net_1229_bn=73.43,total_net_1229_bn=378.42)
t['yesterday_verification']={'settled':['3023','2412'],'results':[dict(stock_code=r['stock_code'],stock_name=r['stock_name'],result=r['result'],return_pct=r['return_pct'],close_price=r['settled_price']) for r in t['removed_stocks']]+[dict(stock_code=r['stock_code'],stock_name=r['stock_name'],result='holding',return_pct=r['return_pct'],close_price=r['close_price']) for r in t['recommendations']],
 'accuracy':dict(settled_today=2,success=1,fail=1,cumulative_pct=53.8,cumulative_success=434,cumulative_fail=373),'note':'holding 不計入勝率'}
t['after_market_review']={
 't86_note':'12-29 T86 於 16:31 已可取得並寫入快取（初版，隔日可能修訂）',
 'taiex':'收 38,774.44（+904.10 點、+2.39%，TWSE FMTQIK）；三大法人 +378.42 億（外資 +224.44、投信 +80.55、自營 +73.43）',
 'settled':['3023 信邦 success +9.11%（開盤價計 +2.02%）','2412 中華電 fail -0.29%（開盤價計 -1.16%）'],
 'origin_files_written':['tracking_2026-12-14.json','tracking_2026-12-23.json'],'new_exit_decision':[],
 'not_recommended':'TOP50 買超 50 檔：持倉 5、5 日>10% 4、動能>100% 5、10 日累計為負 5、進入評分 31；另評觀察股 4 檔；通過全部門檻 0 檔',
 'flow_defects':'無新增缺陷；待裁示：篩選①「催化對齊」是否包含🟢中度，今日直接決定 2327 國巨*、3481 群創 能否推薦'}
S(D,t); print('ok')
