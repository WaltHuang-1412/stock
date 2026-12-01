"""收尾比對（唯讀）：追蹤股距目標/停損、2日累計（基準 11-26 收盤）、持倉停損"""
import json, sys, yaml
sys.path.insert(0, 'scripts')
import settlement_checker as sc
I = 'data/2026-12-01/_intraday'
res = json.load(open(I + '/final_prices.json', encoding='utf-8'))
base = {}
def two(c):
    s = {str(d)[:10]: v for d, v in sc.get_close_series(c)}
    base[c] = s.get('2026-11-27'), s.get('2026-11-30')
    return round((res[c]['price'] / s['2026-11-27'] - 1) * 100, 2)
t = json.load(open('data/tracking/tracking_2026-12-01.json', encoding='utf-8'))
print('--- 追蹤股')
for r in t['recommendations'] + t['carry_over_recommendations']:
    c = r['stock_code']; p = res[c]; x = p['price']; r2 = two(c); res[c]['two_day'] = r2
    print(c, r['stock_name'], r['recommend_price'], x, f"損益{(x/r['recommend_price']-1)*100:+.1f}% 今日{p['chg']:+}% 距目標{(r['target_price']/x-1)*100:.1f}% 距停損{(x-r['stop_loss'])/x*100:.1f}% 停損{r['stop_loss']} 開{p['open']} 高{p['high']} 低{p['low']} 2日{r2:+}% 基準{base[c]} 昨{p['prev']}")
print('--- 持倉')
d = yaml.safe_load(open('portfolio/my_holdings.yaml', encoding='utf-8'))
for h in d['holdings']:
    if not h.get('quantity'):
        continue
    c = h['symbol']; p = res[c]; x = p['price']; s = h.get('stop_loss'); r2 = two(c); res[c]['two_day'] = r2
    print(c, h['name'], h['quantity'], h['buy_price'], x, s, (f"{(x/s-1)*100:+.1f}% {'觸及' if x < s else '未觸發'}" if s else '無停損欄'), f"成本損益{(x/h['buy_price']-1)*100:+.1f}% 今日{p['chg']:+}% 2日{r2:+}% 停利{d.get('strategy',{}).get('take_profit_percent')}")
t0 = res['t00']; print('TAIEX', t0)
json.dump(res, open(I + '/final_prices.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
