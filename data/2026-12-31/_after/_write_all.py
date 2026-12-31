import json,re,subprocess,sys
D='2026-12-31'; A=f'data/{D}/_after/'; P=f'data/tracking/tracking_{D}.json'
J=lambda f:json.load(open(f,encoding='utf-8'))
S=lambda f,o,i=1:json.dump(o,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=i)
# ---- 評分表：代號 名稱|時事 法人 產業 技術 價位|加減|結論
R='''2634 漢翔|18 24 14 12 13|EPS +3、持股比 -3、5 日漲幅 -10|✅ 推薦（倉位 5%）
6285 啟碁|20 22 15 9 15|動能 +15、反轉 L1 -5、EPS +5、持股比 -3|❌ 外資近 5 日 -937 張；真連買 1 天；L1
2609 陽明|14 22 13 13 13|動能 +10、EPS +5|❌ 篩選①：題材僅🟢中度與觀察區（待裁示）
3045 台灣大|18 20 14 9 11|動能 +15、反轉 L1 -5|❌ 真連買 1 天；L1
3706 神達|12 14 14 9 13|動能 +15、反轉 L1 -5、營收 +5|❌ 外資近 5 日 -1,108 張；真連買 1 天；L1
2332 友訊|10 18 10 9 13|動能 +10、EPS +5|❌ 時事 0 提及；真連買 1 天
1319 東陽|8 18 10 10 13|動能 +15、反轉 L1 -5、EPS +3|❌ 時事 0 提及；真連買 1 天；L1
3005 神基|10 17 12 13 13|動能 +10、持股比 -3|❌ 外資近 5 日 -3,038 張
1504 東元|15 16 13 9 10|動能 +15、反轉 L1 -5、冷門型態 -3|❌ 真連買 1 天；L1
1795 美時|8 16 12 9 15|動能 +15、反轉 L1 -5、營收 +5、EPS -5|❌ 外資近 5 日 -457 張；真連買 1 天；L1
1513 中興電|17 16 14 9 13|動能 +10、5 日漲幅 -10|❌ <70；真連買 1 天
8926 台汽電|10 11 11 9 13|動能 +10、EPS +5|❌ <70；時事 0 提及
3702 大聯大|10 14 12 9 12|動能 +10、EPS +5、持股比 -3|❌ <70；外資近 5 日約 -36K 張
3035 智原†|18 6 14 6 11|動能 +15、反轉 L1 -5、EPS +5、持股比 -3|❌ <70
2885 元大金|12 10 14 9 6|動能 +15、反轉 L1 -5、EPS +5|❌ <70；外資近 5 日約 -26K 張
2451 創見|10 25 13 10 15|EPS +3、持股比 -3、5 日漲幅 -10|❌ <70；記憶體主題↓且點名↓
2323 中環|8 16 8 9 6|動能 +15、反轉 L1 -5、營收 +5、EPS +3|❌ <70
1229 聯華|10 17 10 10 11|EPS +5|❌ <70；外資近 5 日 -5,965 張
3596 智易|12 14 12 9 15|動能 +15、反轉 L1 -5、5 日漲幅 -10|❌ <70
2006 東和鋼鐵†|13 7 14 9 11|EPS +5|❌ <70；法人現身門檻未過
2312 金寶|8 16 10 9 10|動能 +15、反轉 L1 -5、5 日漲幅 -10|❌ <70
6282 康舒|8 12 11 9 10|無|❌ <70
2489 瑞軒|8 12 10 9 10|動能 +15、反轉 L1 -5、5 日漲幅 -10|❌ <70
2606 裕民†|16 6 12 9 13|EPS +3、持股比 -3、5 日漲幅 -10|❌ <70；外資近 5 日 -3,711 張
9945 潤泰新|8 13 10 9 10|動能 -10、EPS +5|❌ <70
1605 華新|13 13 13 9 12|動能 -10、EPS +5、5 日漲幅 -10|❌ <70；外資近 5 日 -2,682 張'''
eps={x.get('stock_code') or x.get('code'):x for x in []}
rows=[]
def tab(f,i,pat=r'([+-]?\d+)分'):
    o={}
    for l in open(A+f,encoding='utf-8'):
        c=[x.strip() for x in l.split('|')]
        if re.match(r'^\d{4}$',c[0]) and len(c)>i:
            m=re.match(pat,c[i]); o[c[0]]=int(m[1]) if m else 0
    return o
T={'EPS':tab('_eps.txt',6),'營收':tab('_rev_yoy.txt',4),'持股比':tab('_fr.txt',4)}; pos=tab('_pp.txt',6,r'(\d+)'); pos['2634']=13
pool=J(A+'_pool_summary.json'); ohlc={}
for l in list(open(A+'_ohlc_cand.txt',encoding='utf-8')):
    m=re.search(r'px \[(.+)\]',l)
    if m: x=list(map(float,m[1].split(','))); ohlc[l[:4]]=(x[-1]/x[-6]-1)*100
ohlc['2634']=(60.9/56.9-1)*100
for l in R.split('\n'):
    n,d,m,c=l.split('|'); code=n[:4]; d=list(map(int,d.split()))
    a=dict((k.strip(),int(v)) for k,v in re.findall(r'([^、]+?) ([+-]\d+)(?=、|$)',m))
    for k,t in T.items(): assert a.get(k,0)==t[code],(n,k,a.get(k),t[code])
    assert d[4]==pos[code],(n,pos[code])
    mo=float(pool[code]['mom']); assert a.get('動能',0)==(15 if mo<-30 else 10 if mo<0 else 0 if mo<=50 else -10),(n,mo)
    assert a.get('反轉 L1',0)==(-5 if pool[code]['lvl']==1 else 0),n
    assert a.get('5 日漲幅',0)==(-10 if ohlc[code]>5 else 0),(n,ohlc[code])
    neg=sum(v for v in a.values() if v<0); s=sum(d)+sum(v for v in a.values() if v>0)+max(neg,-20)
    assert ('<70' in c)==(s<70),(n,s,c); rows.append((s,n,d,m,c))
rows.sort(key=lambda r:-r[0]); print([(r[0],r[1]) for r in rows])
assert len(rows)==26
sc={r[1][:4]:r[0] for r in rows}
tb='\n'.join(f'| {n} | '+' | '.join(map(str,d))+f' | {m} | {s} | {c} |' for s,n,d,m,c in rows)
ma=[42043.09,40963.46,38886.28,38976.81,38633.29,38880.12,36814.39,37028.17,36102.06,36866.52,38267.23,38437.38,39520.69,38667.49,37271.13,38040.02,37870.34,38774.44,39075.91,38835.27]
assert len(ma)==20; M=sum(ma)/20; dev=(38835.27/M-1)*100; print('MA20',M,dev)
# ---- tracking
t=J(P); N='settlement_checker 12-31 盤後輸出'
H={'6139':(659.0,0,6.29,'D0；收 659.0（+6.29%），距目標 669.6 差 1.6%；法人 +1,167 張（投信 +2,894、外資 -1,811、自營 +84），真連買 10 天、10 日累計 +3,282 張；反轉 L0 → 續抱，1/4（D1）起以收盤判定'),
'9933':(59.5,2,2.59,'D2；收 59.5（+3.30%）；法人 +496 張（外資 +789、自營 -294、投信 0），真連買 8 天、10 日累計 +3,507 張；反轉 L0 → 續抱'),
'2371':(26.0,1,1.36,'D1；收 26.0（+1.56%）；法人 +2,077 張（外資 +2,072），昨日小賣後翻買，10 日 8 買 2 賣累計 +9,609 張；反轉由 L2 降回 L0 → 續抱')}
for r in t['recommendations']+t['carry_over_recommendations']:
    cl,d,chg,st=H[r['stock_code']]; rp=r['recommend_price']
    r.update(close_price=cl,actual_close=cl,change_percent=chg,return_pct=round((cl-rp)/rp*100,2),result='holding',holding_days=d,holding_days_label=f'D{d}/10',holding_status=st,holding_days_note=N)
for r in t['opening_exits_today']: r['execution']='無法確認：my_holdings.yaml 仍顯示持有'
E=lambda c,n,w:dict(stock_code=c,stock_name=n,category='持倉（已決事項）',reason=w)
t['tomorrow_opening_exits']=[
E('6770','力積電','鐵律① 收 47.75<停損 73.26；12-31 +1,424 張、L0；已決不重評'),
E('2337','旺宏','鐵律① 收 60.5<停損 147.6；12-31 -29 張、L0；已決不重評'),
E('2313','華通','鐵律① 收 183.0<停損 235.98；12-31 -2,369 張（佔均量 5.7%）、L4、10 日累計約 -29K 張；已決不重評'),
E('3090','日電貿','鐵律① 收 122.5<停損 256.5；12-31 +211 張、L0；已決不重評'),
E('1301','台塑','11-06 出場決議；收 58.9>停損 54.08（未觸發）；12-31 -3,481 張（佔均量 33.5%）轉 L4、10 日累計 -8,471 張，鐵律③亦成立；已決不重評'),
E('4938','和碩','11/12 已決維持；收 92.4>停損 76.5；12-31 +816 張（外資 -4,527、投信 +5,919）、真連買 10 天、L0'),
E('2330','台積電零股','L3/L4 已決沿用；收 2,150；12-31 -3,043 張（外資 -3,617、投信 +570）佔均量 17.6%、再度 L4；yaml 無 stop_loss 欄位')]
W='12-31 三大法人 +7,430 張（外資 +6,557、自營 +873、投信 0），平均排名 5.5；真連買 3 天、10 日 7 買 3 賣累計約 +14K 張、外資近 5 日 +6,179 張；反轉 L0；🟡軍工與無人機、美軍空襲古巴兩題材點名↑；11 月營收年增 +35.2%（回檔條件不符，不加分）；Q3 EPS 年增 +219%、毛利率季減 6.4pp（+3）；外資持股比週減 0.16%（12-28 資料，-3）；月線 +14.8%、季線 +11.2%。弱點：71 分接近門檻、買超近九成集中在今日單日、今日已漲 8.56%、軍工題材方向→、投信未買、本系統過去 5 次推漢翔 2 勝 3 敗'
t['tomorrow_recommendations']=[dict(stock_code='2634',stock_name='漢翔',for_date='2027-01-04',industry='軍工/航太（industry_chains: 軍工 tier_from_tracker 待審區）',recommend_price=60.9,target_price=65.77,stop_loss_pct=-10,stop_loss=round(60.9*.9,2),settlement_days=10,position='5%',track='A',score=sc['2634'],entry_rule='開盤高於 62.7（+3%）不追；1/4 盤前須用修訂後 T86 與最新新聞重評，未通過即取消',reason=W)]
t['pending_review']=[]; t['removed_stocks']=[]
ob=lambda c,n,w:dict(stock_code=c,stock_name=n,score=sc.get(c),source='after_market',note=w)
t['track_b_observations']+= [ob('2609','陽明','篩選①未過：題材僅🟢中度；真連買 10 天、外資近 5 日 +4,688 張、L0'),ob('6285','啟碁','外資近 5 日 -937 張；真連買 1 天；L1；🔴低軌衛星↑'),ob('3045','台灣大','真連買 1 天；L1；🔴資安↑'),
 ob('2615','萬海','12-31 轉 L4（-407 張，佔均量 9.6%），連買中斷，排除'),ob('2344','華邦電','12-31 轉 L4（-5,176 張，佔均量 11.2%），排除'),ob('2454','聯發科','12-31 轉 L2（-230 張），連買中斷')]
t['phase']='after_market'
t['market_context'].update(taiex_close=38835.27,taiex_close_chg_pct=-0.62,taiex_close_as_of=D,foreign_net_1231_bn=-214.71,trust_net_1231_bn=-18.74,dealer_net_1231_bn=19.31,total_net_1231_bn=-214.15,net_1231_unit='億元')
t['yesterday_verification']={'settled':[],'results':[{k:r[k] for k in('stock_code','stock_name','result','return_pct','close_price')} for r in t['recommendations']],'accuracy':dict(settled_today=0,success=0,fail=0,cumulative_pct=53.8,cumulative_success=435,cumulative_fail=373),'note':'holding 不計入勝率；今日無結算'}
t['after_market_review']={'t86_note':'12-31 T86 於 16:31 取得（初版，1/4 可能修訂）','settled':[],'origin_files_written':[],'new_exit_decision':[],
 'flow_defects':'price_position／營收回檔查詢對 2634 漢翔首次回傳無資料且未重試，手動重查後取得；待裁示：篩選①的🟢中度與方向→是否算對齊、2330 台積電零股「已決沿用」的實際意義'}
S(P,t)
# 公司簡介
F='data/company_profiles.json'; p=J(F)
if '2634' not in p: p['2634']=dict(name='漢翔',business='軍機與民航機製造維修、飛機零組件與發動機；營收以國防為主、民用航空次之，另有科技服務',source='聯合報 udn.com/news/story/7241/9558389、school.gugu.fund/blog/gugu_knowledge/6003440535（WebSearch 2026-12-31）',updated=D); S(F,p,2)
json.dump(dict(tb=tb,M=M,dev=dev),open(A+'_tb.json','w',encoding='utf-8'),ensure_ascii=False)
