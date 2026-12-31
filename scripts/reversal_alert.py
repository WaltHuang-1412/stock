#!/usr/bin/env python3
"""
法人反轉預警工具 v2.0（多層次預警）

功能：
- 四層預警系統：動能減弱 → 單日反轉 → 連續賣超 → 爆量賣超
- 整合籌碼動能分析，提前偵測「買超減速」
- 保護用戶避免買在法人出貨日

使用方式：
    python3 scripts/reversal_alert.py              # 掃描持股
    python3 scripts/reversal_alert.py 2330 2303    # 指定股票
    python3 scripts/reversal_alert.py --watchlist  # 掃描觀察清單

四層預警：
    Level 1: ⚠️ 動能減弱（買超減速>30%，還沒反轉）
    Level 2: ⚠️⚠️ 單日反轉（連買後突然賣，但累計仍正）
    Level 3: 🔴 連續賣超（連續2日賣超，累計轉負）
    Level 4: 🔴🔴 爆量賣超（單日賣超>20K）

教訓來源：
- 12/10：力積電連續狂買+50K → 隔日法人反轉-20K
- 01/21：聯電連續買超 → 今日法人-59K大舉出貨
- 01/22：凱基金 1/19 +35K → 1/21 反轉-2.5K（需要提前預警）

v2.0 更新（2026-01-22）：
- 🆕 整合籌碼動能分析
- 🆕 四層預警系統
- 🆕 提前偵測買超減速
"""

import sys
import io

# Windows 環境 stdout/stderr 編碼修正（避免中文/emoji 輸出時 cp950 報錯）
if sys.platform == 'win32' and __name__ == '__main__':
    try:
        if hasattr(sys.stdout, 'buffer'):
            sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        if hasattr(sys.stderr, 'buffer'):
            sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except Exception:
        pass

import requests
import sys
import os
from datetime import datetime, timedelta

# 取得日均成交量（用於比例門檻）
sys.path.insert(0, os.path.dirname(__file__))
try:
    from yahoo_finance_api import get_stock_info, get_history, get_shares_outstanding
    HAS_YAHOO = True
except ImportError:
    HAS_YAHOO = False

# 導入 TWSE 快取模組（避免重複 API 呼叫）
try:
    from twse_institutional_cache import get_institutional_data as cached_get_institutional, fetch_all_institutional
    HAS_CACHE = True
except ImportError:
    HAS_CACHE = False

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

# === 處置風險偵測 ===
_TWSE_LIST_CACHE = {'disposed': set(), 'attention': set(), 'fetched_at': None}

def fetch_twse_lists():
    """從 TWSE 抓取最新處置/注意股清單（快取1小時）"""
    import re as _re
    from datetime import datetime as _dt
    now = _dt.now()

    if _TWSE_LIST_CACHE['fetched_at']:
        if (now - _TWSE_LIST_CACHE['fetched_at']).total_seconds() < 3600:
            return _TWSE_LIST_CACHE['disposed'], _TWSE_LIST_CACHE['attention']

    # 優先使用官方資料模組（TWSE+TPEx；openapi 處置期間 + 注意股公告），失敗才退回舊的 HTML 解析
    try:
        import official_attention as _oa
        got = _oa.get_lists()
        if got:
            _TWSE_LIST_CACHE['disposed'], _TWSE_LIST_CACHE['attention'] = got[0], got[1]
            _TWSE_LIST_CACHE['fetched_at'] = now
            return got[0], got[1]
    except Exception:
        pass

    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    disposed_codes, attention_codes = set(), set()

    for url, target in [
        ('https://www.twse.com.tw/announcement/punish?response=html', 'disposed'),
        ('https://www.twse.com.tw/announcement/notice?response=html',  'attention'),
    ]:
        try:
            r = requests.get(url, headers=headers, timeout=10)
            if r.status_code == 200:
                # 從 <td> 欄位抓 4 位數字股票代碼
                codes = set(_re.findall(r'<td>\s*(\d{4})\s*</td>', r.text))
                if target == 'disposed':
                    disposed_codes = codes
                else:
                    attention_codes = codes
        except Exception:
            pass

    _TWSE_LIST_CACHE['disposed'] = disposed_codes
    _TWSE_LIST_CACHE['attention'] = attention_codes
    _TWSE_LIST_CACHE['fetched_at'] = now
    return disposed_codes, attention_codes


def check_disposition_risk(stock_code):
    """
    處置風險偵測（提前預警）

    TWSE 注意股標準（本函式已實作的款次，符合任一即當日達標）：
    - 近6日累積「漲跌」幅 > ±25%（漲、跌都算）
    - 近30日漲幅 > 100%
    - 近60日漲幅 > 130%
    - 近90日漲幅 > 160%
    - 當日週轉率 ≥ 10%（成交股數 / 流通股數）
    - 近6日累積週轉率 > 50%
    - 【輔助啟發式】當日量 ≥ 近60日均量 × 5（爆量預警，非官方固定門檻）

    尚未實作：本益比/淨值比綜合款、當沖比 60%（需另接資料源）。

    處置升級路徑（連續達標天數）：
    - 連續3個營業日達注意標準 → 處置
    - 或 連續5日 / 最近10日內6日 / 最近30日內12日 → 處置
    本函式計算「連續達標天數」與「還差幾天處置」倒數。

    註：歷史每日週轉率以「當前流通股數」近似（流通股數變動極少）。

    Returns:
        dict: risk_level / is_disposed / is_attention / 6d_pct / 30d_pct /
              60d_pct / 90d_pct / turnover_today / turnover_6d /
              attention_today / consecutive_attention / attention_in_10 /
              attention_in_30 / days_to_disposition / reasons / label
    """
    result = {
        'risk_level': 'clear',
        'is_disposed': False,
        'is_attention': False,
        '6d_pct': None,
        '30d_pct': None,
        '60d_pct': None,
        '90d_pct': None,
        'turnover_today': None,
        'turnover_6d': None,
        'attention_today': False,
        'consecutive_attention': 0,
        'attention_in_10': 0,
        'attention_in_30': 0,
        'days_to_disposition': None,
        'reasons': [],
        'label': '',
    }

    # Step 1：查 TWSE 官方清單（最準，但只在被列後才知道）
    try:
        disposed_codes, attention_codes = fetch_twse_lists()
        if stock_code in disposed_codes:
            result['is_disposed'] = True
            result['risk_level'] = 'disposed'
            result['reasons'].append('已在 TWSE 處置股清單')
        elif stock_code in attention_codes:
            result['is_attention'] = True
            result['risk_level'] = 'attention'
            result['reasons'].append('已在 TWSE 注意股清單')
    except Exception:
        pass

    # Step 2：自算注意股標準（不必等官網公告，提前預警）
    if HAS_YAHOO:
        try:
            # 需 90 日以上歷史，取 6mo（約 125 個交易日）
            hist = get_history(stock_code, period='6mo', interval='1d')
            if hist and hist.get('closes'):
                closes = [c for c in hist['closes'] if c is not None]
                vols_raw = hist.get('volumes') or []
                # volumes 與 closes 對齊：同步過濾 None（以 closes 為準長度）
                volumes = [v if v is not None else 0 for v in vols_raw]
                if len(volumes) < len(closes):
                    volumes = volumes + [0] * (len(closes) - len(volumes))

                shares = get_shares_outstanding(stock_code)

                def _pct(old, new):
                    return (new / old - 1) * 100 if old else None

                def _turnover(i):
                    """第 i 日週轉率(%)：成交股數 / 流通股數"""
                    if not shares or i < 0 or i >= len(volumes):
                        return None
                    return volumes[i] / shares * 100

                def _hit_attention(i):
                    """第 i 日是否達注意標準（價格 + 當日週轉率款）"""
                    if i < 0 or i >= len(closes):
                        return False
                    # 近6日 ±25%
                    if i >= 6:
                        p = _pct(closes[i - 6], closes[i])
                        if p is not None and abs(p) > 25:
                            return True
                    # 近30/60/90日 漲幅
                    for span, thr in ((30, 100), (60, 130), (90, 160)):
                        if i >= span:
                            p = _pct(closes[i - span], closes[i])
                            if p is not None and p > thr:
                                return True
                    # 當日週轉率 ≥ 10%
                    t = _turnover(i)
                    if t is not None and t >= 10:
                        return True
                    return False

                last = len(closes) - 1

                # --- 當日各項數據（供報告顯示）---
                if len(closes) >= 7:
                    p6 = _pct(closes[-7], closes[-1])
                    result['6d_pct'] = p6
                    if p6 is not None:
                        if abs(p6) > 25:
                            result['reasons'].append(f'近6日漲跌 {p6:+.1f}%（|幅| > 25%，已達注意標準）')
                        elif abs(p6) > 20:
                            result['reasons'].append(f'近6日漲跌 {p6:+.1f}%，接近 ±25% 門檻')
                            if result['risk_level'] == 'clear':
                                result['risk_level'] = 'watch'

                for span, thr, near, key in (
                    (30, 100, 85, '30d_pct'),
                    (60, 130, 110, '60d_pct'),
                    (90, 160, 140, '90d_pct'),
                ):
                    if len(closes) >= span + 1:
                        p = _pct(closes[-(span + 1)], closes[-1])
                        result[key] = p
                        if p is not None:
                            if p > thr:
                                result['reasons'].append(f'近{span}日漲幅 {p:.1f}% > {thr}%（已達注意標準）')
                            elif p > near:
                                result['reasons'].append(f'近{span}日漲幅 {p:.1f}%，接近 {thr}% 門檻')
                                if result['risk_level'] == 'clear':
                                    result['risk_level'] = 'watch'

                # 當日週轉率
                t_today = _turnover(last)
                result['turnover_today'] = t_today
                if t_today is not None:
                    if t_today >= 10:
                        result['reasons'].append(f'當日週轉率 {t_today:.1f}% ≥ 10%（已達注意標準）')
                    elif t_today >= 8:
                        result['reasons'].append(f'當日週轉率 {t_today:.1f}%，接近 10% 門檻')
                        if result['risk_level'] == 'clear':
                            result['risk_level'] = 'watch'

                # 近6日累積週轉率 > 50%
                if shares and len(volumes) >= 6:
                    t6 = sum(volumes[-6:]) / shares * 100
                    result['turnover_6d'] = t6
                    if t6 > 50:
                        result['reasons'].append(f'近6日累積週轉率 {t6:.1f}% > 50%（已達注意標準）')
                    elif t6 > 40:
                        result['reasons'].append(f'近6日累積週轉率 {t6:.1f}%，接近 50% 門檻')
                        if result['risk_level'] == 'clear':
                            result['risk_level'] = 'watch'

                # 【輔助啟發式】爆量：當日量 ≥ 近60日均量 × 5
                if len(volumes) >= 61:
                    avg60 = sum(volumes[-61:-1]) / 60
                    if avg60 > 0 and volumes[-1] >= avg60 * 5:
                        mult = volumes[-1] / avg60
                        result['reasons'].append(f'爆量：當日量為近60日均量 {mult:.1f} 倍（輔助預警，非官方門檻）')
                        if result['risk_level'] == 'clear':
                            result['risk_level'] = 'watch'

                # --- 連續達標天數 + 倒數計時 ---
                result['attention_today'] = _hit_attention(last)

                # 連續（從最新往回）
                consec = 0
                i = last
                while i >= 0 and _hit_attention(i):
                    consec += 1
                    i -= 1
                result['consecutive_attention'] = consec

                # 最近10 / 30 日達標次數
                result['attention_in_10'] = sum(
                    1 for j in range(max(0, last - 9), last + 1) if _hit_attention(j))
                result['attention_in_30'] = sum(
                    1 for j in range(max(0, last - 29), last + 1) if _hit_attention(j))

                # 若正在達標（或近期達標），計算「還差幾天處置」
                routes = []
                if consec >= 1:
                    routes.append(3 - consec)   # 連續3日
                    routes.append(5 - consec)   # 連續5日
                if result['attention_in_10'] >= 1:
                    routes.append(6 - result['attention_in_10'])   # 10日內6日
                if result['attention_in_30'] >= 1:
                    routes.append(12 - result['attention_in_30'])  # 30日內12日
                routes = [r for r in routes if r is not None and r >= 0]
                if routes:
                    dtd = min(routes)
                    result['days_to_disposition'] = dtd
                    if result['attention_today'] and result['risk_level'] not in ('disposed', 'attention'):
                        if dtd <= 1:
                            result['reasons'].append(f'⏳ 連續達標 {consec} 天，最快明日可能被處置！')
                            result['risk_level'] = 'warning'
                        else:
                            result['reasons'].append(f'⏳ 已達注意標準（連續{consec}天），若持續最快剩 {dtd} 個交易日處置')
                            if result['risk_level'] == 'clear':
                                result['risk_level'] = 'warning'
        except Exception:
            pass

    # Step 3：以官方注意股公告覆寫自算結果。
    # 自算只比對漲幅／週轉率，漏掉官方各款的附加條件，實測嚴重高估
    # （2026-10-12：1303 自算連續達標 15 天，官方近 30 日僅公告 1 次、未處置）。
    official = None
    try:
        import official_attention as _oa
        official = _oa.get_status(stock_code)
    except Exception:
        official = None

    if official:
        result['official'] = official
        dates = official['dates']
        result['attention_today'] = bool(dates and dates[-1] == official['as_of'])
        result['consecutive_attention'] = official['consecutive_1_8']
        result['attention_in_10'] = official['in10']
        result['attention_in_30'] = official['in30']
        result['days_to_disposition'] = official['days_to_disposition']
        # 去掉自算的倒數字樣；「已達注意標準」改註明是自算
        result['reasons'] = [
            r.replace('（已達注意標準）', '（自算達標，以官方公告為準）')
            for r in result['reasons'] if not r.startswith('⏳')
        ]
        if result['risk_level'] == 'warning':
            result['risk_level'] = 'watch'
        if result['risk_level'] in ('disposed',):
            pass
        elif official['official_warn']:
            result['risk_level'] = 'warning'
            result['reasons'].append(
                f"⏳ 官方預告：次一營業日再被公告注意即處置（近10日{official['in10']}次／近30日{official['in30']}次）")
        elif result['attention_today']:
            if result['risk_level'] not in ('attention',):
                result['risk_level'] = 'warning'
            dtd = official['days_to_disposition']
            tail = f"，若持續被公告最快剩 {dtd} 個營業日處置" if dtd else ''
            result['reasons'].append(
                f"官方已公告注意（近10日{official['in10']}次／近30日{official['in30']}次{tail}）")
        elif official['in30'] >= 1:
            result['reasons'].append(
                f"官方近30日曾公告注意 {official['in30']} 次（最近一次已脫離，非當前注意股）")
    elif result['risk_level'] == 'warning' or result['attention_today']:
        result['reasons'].append('⚠️ 官方注意股資料無法取得，上列倒數為自算估計，已知會高估')

    level_labels = {
        'disposed':  '🔴🔴 處置股（禁止進場）',
        'attention': '🔴 注意股（極高風險）',
        'warning':   '⚠️ 處置風險高（已達或接近觸發門檻）',
        'watch':     '🟡 接近注意門檻（留意追蹤）',
        'clear':     '',
    }
    result['label'] = level_labels.get(result['risk_level'], '')
    return result


def get_institutional_data(stock_code, date_str):
    """Get institutional trading data for a specific date（優先使用快取）"""
    if HAS_CACHE:
        return cached_get_institutional(stock_code, date_str)

    # fallback：直接呼叫 API（使用中文版 + 動態欄位對應）
    import warnings
    warnings.filterwarnings('ignore')

    url = f'https://www.twse.com.tw/rwd/zh/fund/T86?date={date_str}&selectType=ALL&response=json'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)',
        'Accept': 'application/json',
    }
    try:
        r = requests.get(url, headers=headers, timeout=15, verify=False)
        raw = r.json()
        if 'data' not in raw or not raw['data']:
            return None

        fields = raw.get('fields', [])
        field_map = {}
        for i, f in enumerate(fields):
            if '證券代號' in f:
                field_map['code'] = i
            elif '外陸資買賣超股數(不含外資自營商)' in f:
                field_map['foreign'] = i
            elif '投信買賣超股數' in f:
                field_map['trust'] = i
            elif '三大法人買賣超股數' in f:
                field_map['total'] = i

        idx_code = field_map.get('code', 0)
        idx_foreign = field_map.get('foreign', 4)
        idx_trust = field_map.get('trust', 10)
        idx_total = field_map.get('total', 18)

        for row in raw['data']:
            if row[idx_code].strip() == stock_code:
                return {
                    'date': date_str,
                    'foreign': int(row[idx_foreign].replace(',', '')) // 1000,
                    'trust': int(row[idx_trust].replace(',', '')) // 1000,
                    'total': int(row[idx_total].replace(',', '')) // 1000,
                }
    except Exception:
        pass
    return None

def get_trading_dates(days=10):
    """Get last N trading days (Mon-Fri, excluding exchange holidays)

    2026-12-31 修正：平日休市日（全市場查無 T86）不再佔用名額，否則休市後
    10 個交易日內窗口會少一天、累計正負可能相反（2409 友達 12-30 案例）。
    今天的 T86 可能尚未公布，仍照舊佔一格。
    """
    dates = []
    current = datetime.now()
    today = current.strftime('%Y%m%d')
    for _ in range(days * 3):
        if len(dates) >= days:
            break
        date_str = current.strftime('%Y%m%d')
        if current.weekday() < 5 and (
            date_str == today or not HAS_CACHE or fetch_all_institutional(date_str)
        ):
            dates.append(date_str)
        current -= timedelta(days=1)
    return dates

def calculate_momentum(data_list):
    """
    計算籌碼動能（整合自 chip_analysis.py）

    Returns:
        dict: 動能分析結果
    """
    if len(data_list) < 10:
        return None

    # 前5日 vs 近5日平均
    recent_5 = data_list[-5:]  # 最近5天
    previous_5 = data_list[-10:-5]  # 前5天

    recent_avg = sum(d['total'] for d in recent_5) / 5
    previous_avg = sum(d['total'] for d in previous_5) / 5

    # 計算動能變化率（v3.0：截斷極端值 ±500%，與 chip_analysis.py 一致）
    if previous_avg != 0:
        momentum_change = ((recent_avg - previous_avg) / abs(previous_avg)) * 100
        momentum_change = max(-500, min(500, momentum_change))
    else:
        if recent_avg > 1000:
            momentum_change = 200
        elif recent_avg < -1000:
            momentum_change = -200
        else:
            momentum_change = 0

    return {
        'recent_avg': recent_avg,
        'previous_avg': previous_avg,
        'change_pct': momentum_change
    }

def detect_reversal(stock_code, stock_name="", days=10):
    """
    偵測法人反轉訊號（v2.0 多層次預警）

    四層預警系統：
    Level 1: 動能減弱（買超減速>30%）
    Level 2: 單日反轉（連買後突然賣）
    Level 3: 連續賣超（連續2日賣超）
    Level 4: 爆量賣超（單日賣超>20K）

    Returns:
        dict: 反轉分析結果
    """
    dates = get_trading_dates(days)

    # 獲取法人數據
    data_list = []
    for date in dates[::-1]:  # oldest first
        data = get_institutional_data(stock_code, date)
        if data:
            data_list.append(data)

    # 處置風險偵測（不受籌碼數據限制，先跑）
    disp_risk = check_disposition_risk(stock_code)

    if len(data_list) < 3:
        return {
            'stock_code': stock_code,
            'stock_name': stock_name,
            'data': data_list,
            'alert_level': 'unknown',
            'alert_reason': f'❓ 數據不足：僅取得{len(data_list)}天數據（需≥3天）',
            'recommendation': '⚠️ 無法判斷籌碼狀態，請勿視為安全',
            'warning_level': -1,
            'avg_daily_volume': 0,
            'sell_ratio': 0,
            'disposition_risk': disp_risk,
        }

    # 分析反轉
    result = {
        'stock_code': stock_code,
        'stock_name': stock_name,
        'data': data_list,
        'alert_level': 'none',
        'alert_reason': '',
        'recommendation': '',
        'warning_level': 0,  # 0=安全, 1-4=四層預警
        'avg_daily_volume': 0,  # v3.0：日均量（張）
        'sell_ratio': 0,  # v3.0：賣超佔日均量%
        'disposition_risk': disp_risk,
    }

    # 計算籌碼動能（需要10天數據）
    momentum = None
    if len(data_list) >= 10:
        momentum = calculate_momentum(data_list)
        result['momentum'] = momentum

    # 基本統計
    early_data = data_list[:-2] if len(data_list) > 2 else data_list[:-1]
    recent_2 = data_list[-2:]  # 最近2日
    latest = data_list[-1]

    early_buy_days = sum(1 for d in early_data if d['total'] > 0)
    early_total = sum(d['total'] for d in early_data)
    recent_2_total = sum(d['total'] for d in recent_2)
    cumulative_total = sum(d['total'] for d in data_list)

    # 🆕 v3.0：取得日均成交量，用比例判斷門檻（大小型股公平）
    # 2026-08-28 修正：改用 avg_5day_volume（前5日真均量，不含今日）。
    # 舊版誤用 info['volume']（單一交易日量：盤中為未完成累計量、盤後為全日量），
    # 分子（T86 前一交易日賣超）與分母日期不對齊且分母盤中浮動，
    # 導致同一份賣超在盤前/盤中/盤後判出相反等級（v8.3.2/v8.3.3 分母效應）。
    avg_daily_volume = 0  # 日均量（張）
    if HAS_YAHOO:
        try:
            info = get_stock_info(stock_code)
            if info:
                vol = info.get('avg_5day_volume') or info.get('volume')
                if vol:
                    avg_daily_volume = vol // 1000  # 股→張
        except Exception:
            pass
    if avg_daily_volume <= 0:
        avg_daily_volume = 20000  # fallback: 2 萬張

    # 賣超佔日均量比例
    sell_ratio = abs(latest['total']) / avg_daily_volume * 100 if avg_daily_volume > 0 else 0
    result['avg_daily_volume'] = avg_daily_volume
    result['sell_ratio'] = sell_ratio

    # 🆕 四層預警判斷邏輯（v3.0：比例 + 絕對值雙重條件）

    # Level 4: 🔴🔴 爆量賣超（最高危）
    # v3.0：賣超佔日均量 >5% 或 絕對值 >50K 張
    if latest['total'] < 0 and (sell_ratio > 5 or abs(latest['total']) > 50000):
        result['alert_level'] = 'level4'
        result['warning_level'] = 4
        result['alert_reason'] = f"🔴🔴 Level 4：爆量賣超！今日賣超{latest['total']:+,}張（佔日均量{sell_ratio:.1f}%）"
        result['recommendation'] = '🔴🔴 極度危險！法人大舉出貨，建議立即出場'
        return result

    # Level 3: 🔴 連續賣超（高危）
    if all(d['total'] < 0 for d in recent_2) and cumulative_total < 0:
        result['alert_level'] = 'level3'
        result['warning_level'] = 3
        result['alert_reason'] = f"🔴 Level 3：連續賣超！近2日累計{recent_2_total:+,}張，累計轉負"
        result['recommendation'] = '🔴 確認反轉！建議減碼或出場'
        return result

    # Level 2: ⚠️⚠️ 單日反轉（警戒）
    # 條件：連買後反轉，且賣超佔日均量 >1.5% 或絕對值 >20K 張
    if early_buy_days >= len(early_data) * 0.6 and early_total > 0:
        if latest['total'] < 0 and (sell_ratio > 1.5 or abs(latest['total']) > 20000):
            result['alert_level'] = 'level2'
            result['warning_level'] = 2
            result['alert_reason'] = f"⚠️⚠️ Level 2：單日反轉！前期買超{early_total:+,}張，今日賣超{latest['total']:+,}張（佔日均量{sell_ratio:.1f}%）"
            result['recommendation'] = '⚠️⚠️ 法人翻臉！密切觀察明日，準備停損'
            return result

    # Level 1: ⚠️ 動能減弱（早期預警）
    # 條件：買超減速 >30%（不限制絕對量，小型股同樣適用）
    if momentum and early_buy_days >= len(early_data) * 0.5:
        if momentum['change_pct'] < -30:
            result['alert_level'] = 'level1'
            result['warning_level'] = 1
            result['alert_reason'] = f"⚠️ Level 1：買超減速{momentum['change_pct']:.1f}%！前5日{momentum['previous_avg']:+,.0f}張/日 → 近5日{momentum['recent_avg']:+,.0f}張/日"
            result['recommendation'] = '⚠️ 買超力道減弱！注意可能反轉，建議減碼或鎖利'
            return result

    # ✅ 籌碼健康
    if latest['total'] > 3000 and cumulative_total > 0:
        result['alert_level'] = 'safe'
        result['warning_level'] = 0

        # 加入動能判斷
        if momentum and momentum['change_pct'] > 50:
            result['alert_reason'] = f"✅ 加速買超！今日{latest['total']:+,}張，動能{momentum['change_pct']:+.1f}%"
            result['recommendation'] = '✅ 籌碼超健康！法人加速佈局，可續抱'
        elif momentum and momentum['change_pct'] > 0:
            result['alert_reason'] = f"✅ 持續買超！今日{latest['total']:+,}張，動能{momentum['change_pct']:+.1f}%"
            result['recommendation'] = '✅ 籌碼健康，法人穩定買超，可續抱'
        else:
            result['alert_reason'] = f"✅ 法人買超中。今日{latest['total']:+,}張"
            result['recommendation'] = '✅ 籌碼健康，可續抱'

        return result

    # 🟢 Level 0：中性（今日小賣/小買，但累計仍正，沒有危險訊號）
    if cumulative_total > 0:
        result['alert_level'] = 'level0'
        result['warning_level'] = 0
        if latest['total'] >= 0:
            result['alert_reason'] = f"🟢 Level 0（中性）：今日{latest['total']:+,}張（小量買超），累計{cumulative_total:+,}張"
            result['recommendation'] = '🟢 無危險訊號，累計仍正，可觀察'
        else:
            result['alert_reason'] = f"🟢 Level 0（中性）：今日{latest['total']:+,}張（小量賣超），累計{cumulative_total:+,}張仍正"
            result['recommendation'] = '🟢 小幅賣超但累計仍正，暫無反轉跡象'
        return result

    # ⚠️ 狀態不明：累計為負且不符合 Level 1-4
    result['alert_level'] = 'unknown'
    result['warning_level'] = -1
    result['alert_reason'] = f"❓ 狀態不明：今日{latest['total']:+,}張，累計{cumulative_total:+,}張（負），未匹配任何預警等級"
    result['recommendation'] = '⚠️ 累計為負但未觸發預警，需人工判斷'
    return result

def load_holdings():
    """Load holdings from portfolio file"""
    if not HAS_YAML:
        return []

    holdings_file = 'portfolio/my_holdings.yaml'
    if not os.path.exists(holdings_file):
        return []

    with open(holdings_file, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    holdings = []
    for h in data.get('holdings', []):
        if h.get('quantity', 0) > 0:  # Only active holdings
            holdings.append({
                'symbol': h['symbol'],
                'name': h['name']
            })
    return holdings

def main():
    print("=" * 60)
    print("🔔 法人反轉預警工具 v2.0（多層次預警）")
    print("=" * 60)

    # 解析參數
    args = sys.argv[1:]
    output_dir = None
    if '--output-dir' in args:
        idx = args.index('--output-dir')
        if idx + 1 < len(args):
            output_dir = args[idx + 1]
            args = args[:idx] + args[idx + 2:]

    # 決定掃描標的
    if args:
        if args[0] == '--watchlist':
            # TODO: 實作觀察清單
            stocks = []
        else:
            # 指定股票
            stocks = [{'symbol': s, 'name': ''} for s in args]
    else:
        # 掃描持股
        stocks = load_holdings()
        if not stocks:
            print("❌ 無持股資料，請指定股票代號")
            print("   用法: python3 scripts/reversal_alert.py 2330 2303")
            return

    print(f"\n掃描標的：{len(stocks)} 檔")
    print("-" * 60)

    # 四層預警分類（對應 CLAUDE.md Level 1-4）
    alerts = {
        'level4': [],  # 🔴🔴 爆量賣超（>5% 日均量 或 >50K張）
        'level3': [],  # 🔴 連續賣超（連續2日 + 累計轉負）
        'level2': [],  # ⚠️⚠️ 單日反轉（連買後賣，>1.5% 或 >20K張）
        'level1': [],  # ⚠️ 動能減弱（買超減速>30%）
        'safe': [],    # ✅ 籌碼健康
        'level0': [],  # 🟢 中性（小賣/小買，累計正，無危險）
        'unknown': []  # ❓ 狀態不明（數據不足或累計負但未觸發預警）
    }

    for stock in stocks:
        symbol = stock['symbol']
        name = stock.get('name', '')

        print(f"\n🔍 分析 {name}({symbol})...")
        result = detect_reversal(symbol, name, days=10)  # 使用10天數據

        if result:
            level = result['alert_level']
            if level in alerts:
                alerts[level].append(result)
            elif level == 'none':
                # 不應該再出現 none，但保險起見歸入 unknown
                alerts['unknown'].append(result)

            # 輸出詳細資訊
            print(f"   {result['alert_reason']}")
            print(f"   → {result['recommendation']}")
            # 處置風險額外標注
            dr = result.get('disposition_risk', {})
            if dr.get('risk_level') in ('disposed', 'attention', 'warning', 'watch'):
                print(f"   🚨 處置風險: {dr['label']}")
                for reason in dr.get('reasons', []):
                    print(f"      • {reason}")

    # 輸出總結
    print("\n" + "=" * 60)
    print("📊 法人反轉預警總結（v2.0 四層預警）")
    print("=" * 60)

    if alerts['level4']:
        print(f"\n🔴🔴 Level 4：爆量賣超（{len(alerts['level4'])}檔）- 立即出場：")
        for a in alerts['level4']:
            print(f"   • {a['stock_name']}({a['stock_code']}): {a['alert_reason']}")
            print(f"     → {a['recommendation']}")

    if alerts['level3']:
        print(f"\n🔴 Level 3：連續賣超（{len(alerts['level3'])}檔）- 確認反轉：")
        for a in alerts['level3']:
            print(f"   • {a['stock_name']}({a['stock_code']}): {a['alert_reason']}")
            print(f"     → {a['recommendation']}")

    if alerts['level2']:
        print(f"\n⚠️⚠️ Level 2：單日反轉（{len(alerts['level2'])}檔）- 密切觀察：")
        for a in alerts['level2']:
            print(f"   • {a['stock_name']}({a['stock_code']}): {a['alert_reason']}")
            print(f"     → {a['recommendation']}")

    if alerts['level1']:
        print(f"\n⚠️ Level 1：動能減弱（{len(alerts['level1'])}檔）- 早期預警：")
        for a in alerts['level1']:
            print(f"   • {a['stock_name']}({a['stock_code']}): {a['alert_reason']}")
            print(f"     → {a['recommendation']}")

    if alerts['safe']:
        print(f"\n✅ 籌碼健康（{len(alerts['safe'])}檔）：")
        for a in alerts['safe']:
            reason = a['alert_reason'].replace('✅ ', '')  # 移除emoji避免重複
            print(f"   • {a['stock_name']}({a['stock_code']}): {reason}")

    if alerts['level0']:
        print(f"\n🟢 中性（{len(alerts['level0'])}檔）：")
        for a in alerts['level0']:
            reason = a['alert_reason'].replace('🟢 ', '')
            print(f"   • {a['stock_name']}({a['stock_code']}): {reason}")

    if alerts['unknown']:
        print(f"\n❓ 狀態不明（{len(alerts['unknown'])}檔）— 不可視為Safe：")
        for a in alerts['unknown']:
            print(f"   • {a['stock_name']}({a['stock_code']}): {a['alert_reason']}")
            print(f"     → {a['recommendation']}")

    # 處置風險彙整
    all_results_flat = [a for level in alerts.values() for a in level]
    disposed_list  = [a for a in all_results_flat if a.get('disposition_risk', {}).get('is_disposed')]
    attention_list = [a for a in all_results_flat if a.get('disposition_risk', {}).get('is_attention')]
    warning_list   = [a for a in all_results_flat
                      if a.get('disposition_risk', {}).get('risk_level') in ('warning', 'watch')
                      and not a.get('disposition_risk', {}).get('is_disposed')
                      and not a.get('disposition_risk', {}).get('is_attention')]

    if disposed_list or attention_list or warning_list:
        print("\n" + "=" * 60)
        print("🚨 處置風險偵測結果")
        print("=" * 60)
        if disposed_list:
            print(f"\n🔴🔴 已處置（{len(disposed_list)}檔）— 禁止進場，流動性極低：")
            for a in disposed_list:
                dr = a['disposition_risk']
                print(f"   • {a['stock_name']}({a['stock_code']}): {', '.join(dr['reasons'])}")
        if attention_list:
            print(f"\n🔴 注意股（{len(attention_list)}檔）— 極高風險，可能升級處置：")
            for a in attention_list:
                dr = a['disposition_risk']
                print(f"   • {a['stock_name']}({a['stock_code']}): {', '.join(dr['reasons'])}")
        if warning_list:
            print(f"\n⚠️ 處置預警（{len(warning_list)}檔）— 接近或已達觸發門檻：")
            for a in warning_list:
                dr = a['disposition_risk']
                p6  = f"6日{dr['6d_pct']:+.1f}%" if dr.get('6d_pct') is not None else ''
                p30 = f"30日{dr['30d_pct']:+.1f}%" if dr.get('30d_pct') is not None else ''
                trn = f"週轉{dr['turnover_today']:.1f}%" if dr.get('turnover_today') is not None else ''
                pcts = ' / '.join(x for x in [p6, p30, trn] if x)
                cd = ''
                if dr.get('official') and dr.get('days_to_disposition') is not None:
                    cd = f" ⏳官方注意:近10日{dr['attention_in_10']}次/近30日{dr['attention_in_30']}次/最快剩{dr['days_to_disposition']}天處置"
                elif dr.get('attention_today') and dr.get('days_to_disposition') is not None:
                    cd = f" ⏳連{dr['consecutive_attention']}天/最快剩{dr['days_to_disposition']}天處置(自算)"
                print(f"   • {a['stock_name']}({a['stock_code']}): {pcts}  {dr['label']}{cd}")

    total_alerts = len(alerts['level4']) + len(alerts['level3']) + len(alerts['level2']) + len(alerts['level1'])
    total_unknown = len(alerts['unknown'])
    if total_alerts == 0 and total_unknown == 0:
        print("\n✅ 無反轉警示，籌碼狀況良好")
    elif total_alerts == 0 and total_unknown > 0:
        print(f"\n⚠️ {total_unknown} 檔狀態不明，無法確認安全，需人工判斷")
    else:
        print(f"\n⚠️ 共 {total_alerts} 檔有反轉風險，請注意！")
        print("\n💡 四層預警說明：")
        print("   Level 1 ⚠️：買超減速>30%（早期預警，考慮減碼）")
        print("   Level 2 ⚠️⚠️：連買後反轉，賣超>1.5%日均量或>20K張（準備停損）")
        print("   Level 3 🔴：連續2日賣超+累計轉負（確認反轉，建議出場）")
        print("   Level 4 🔴🔴：爆量賣超>5%日均量或>50K張（極度危險，立即出場）")

    # 儲存 JSON（供其他腳本讀取，格式與 preflight_check.py 預期一致）
    if output_dir:
        import json as _json
        from pathlib import Path as _Path
        from datetime import datetime as _datetime
        all_results = []
        for level_key, level_num in [('level4', 4), ('level3', 3), ('level2', 2), ('level1', 1), ('level0', 0), ('safe', 0), ('unknown', -1)]:
            for a in alerts[level_key]:
                all_results.append({
                    'stock_code': a.get('stock_code', ''),
                    'stock_name': a.get('stock_name', ''),
                    'level': level_num,
                    'alert_level': a.get('alert_level', ''),
                    'alert_reason': a.get('alert_reason', ''),
                    'recommendation': a.get('recommendation', ''),
                    'warning_level': a.get('warning_level', level_num),
                })
        out_path = _Path(output_dir) / 'reversal_alerts.json'
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, 'w', encoding='utf-8') as f:
            _json.dump(all_results, f, ensure_ascii=False, indent=2)
        print(f"\n💾 已儲存: {out_path}")

if __name__ == '__main__':
    main()
