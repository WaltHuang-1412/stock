import sys,yaml,json; sys.path.insert(0,'scripts')
import settlement_checker as sc
import reversal_alert as ra
d=yaml.safe_load(open('portfolio/my_holdings.yaml',encoding='utf-8'))
print('== 持倉停損比對')
held=[h for h in d['holdings'] if h.get('quantity')]
out={}
def series(c):
    s=sc.get_close_series(c); out[c]=s[-4:] if s else None; return s
for h in held:
    s=series(h['symbol'])
    if not s: print(h['symbol'],h['name'],'序列查詢失敗'); continue
    (day,c),(p2,c2)=s[-1],s[-3]
    sl=h.get('stop_loss')
    print(h['symbol'],h['name'],day,c,'停損',sl,('觸及' if sl and c<sl else '未觸發' if sl else '未設'),
          f"損益{(c/h['buy_price']-1)*100:.1f}% 2日{(c/c2-1)*100:.1f}%", h['quantity'])
print('== 追蹤序列')
for code in ['2501','2412','3045','3044','3023','9933','4904','2867','3661','2382']:
    s=series(code)
    if s: print(code,s[-4:], f"2日{(s[-1][1]/s[-3][1]-1)*100:.1f}%")
    else: print(code,'失敗')
json.dump(out,open('data/2026-12-17/_work/_px.json','w'),ensure_ascii=False,default=str)
dis,att=ra.fetch_twse_lists()
if not dis: dis,att=ra.fetch_twse_lists()
print('處置',sorted(dis)); print('注意',sorted(att))
