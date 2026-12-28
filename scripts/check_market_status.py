#!/usr/bin/env python3
"""
市場狀態判斷器（動態版）

動態查詢 TWSE / Yahoo Finance 判斷台股與美股是否為交易日，
不再依賴靜態 holidays.json。

輸出（stdout）：
  full     — 台股開市，執行完整盤前分析
  snapshot — 台股休市，但上次台股交易日後美股有新交易日，執行假日快照
  skip     — 台股休市且美股也沒有新交易日，跳過

用法：
  python scripts/check_market_status.py              # 用今天日期
  python scripts/check_market_status.py --date 2026-05-01
  python scripts/check_market_status.py --mode intraday
"""

import sys
import io
import json
import argparse
import warnings
import requests
from datetime import datetime, timedelta
from pathlib import Path
from urllib3.exceptions import InsecureRequestWarning

warnings.filterwarnings("ignore", category=InsecureRequestWarning)

PROJECT_DIR = Path(__file__).resolve().parent.parent
CACHE_DIR = PROJECT_DIR / "data" / "cache"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}


def _is_weekend(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return dt.weekday() >= 5


_holiday_cache = {}  # year -> set of holiday date strings


def _check_twse_holiday_schedule(date_str):
    """
    查 TWSE 官方假日行事曆，確認是否為休市日。
    回傳 True=假日（休市）、False=非假日（開市）、None=查詢失敗
    """
    year = date_str[:4]
    if year not in _holiday_cache:
        url = (f"https://www.twse.com.tw/rwd/zh/holidaySchedule/holidaySchedule"
               f"?response=json&date={year}0101")  # 2026-12-25 修：queryYear 參數被 TWSE 忽略（年底起一律回次年行事曆）
        try:
            resp = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'},
                                timeout=10, verify=False)
            if resp.status_code == 200:
                data = json.loads(resp.content.decode('utf-8'))
                all_rows = data.get('data', [])
                # 行事曆混有「開始交易日／最後交易日」，這些日子有開市，不可當休市
                # （2026-12-28 修：否則 2027-01-04 會被判休市，整天排程無聲跳過）
                rows = {row[0] for row in all_rows
                        if not row[1].strip().endswith(('開始交易日', '最後交易日'))}
                # 回傳年度必須與查詢年度一致，否則視為查詢失敗（不得拿別年行事曆判定開市）
                if not rows or not any(d.startswith(year) for d in rows):
                    print(f"[WARN] TWSE 假日 API 回傳年度不符（查 {year}，得 {data.get('queryYear')}）", file=sys.stderr)
                    return None
                _holiday_cache[year] = rows
            else:
                return None
        except Exception as e:
            print(f"[WARN] TWSE 假日 API 查詢失敗: {e}", file=sys.stderr)
            return None
    return date_str in _holiday_cache[year]


def _check_twse_t86(date_compact):
    """來源 1：查 TWSE T86 法人資料（有資料=開市）"""
    url = f"https://www.twse.com.tw/rwd/en/fund/T86?date={date_compact}&selectType=ALL&response=json"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15, verify=False)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("data") and len(data["data"]) > 0:
                return True   # 有資料 = 確定開市
            return False      # API 正常回傳但沒資料 = 確定休市
    except Exception as e:
        print(f"[WARN] T86 查詢失敗: {e}", file=sys.stderr)
    return None  # API 失敗 = 不確定


def _check_twse_mis(date_str):
    """來源 2：查 TWSE MIS 即時行情（日期吻合=開市）"""
    # 用台積電 2330 當探針
    url = "https://mis.twse.com.tw/stock/api/getStockInfo.jsp?ex_ch=tse_2330.tw&json=1&delay=0"
    try:
        resp = requests.get(url, headers={
            'User-Agent': 'Mozilla/5.0',
            'Referer': 'https://mis.twse.com.tw/stock/index.jsp'
        }, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            msgs = data.get("msgArray", [])
            if msgs:
                trade_date = msgs[0].get("d", "")  # 格式: 20260502
                target_compact = date_str.replace("-", "")
                # 日期吻合就是交易日（盤前 z="-" 也算，只要日期對就確定開市）
                return trade_date == target_compact
    except Exception as e:
        print(f"[WARN] MIS 查詢失敗: {e}", file=sys.stderr)
    return None  # API 失敗 = 不確定


def is_tw_trading_day(date_str):
    """
    多來源交叉驗證台股是否為交易日。

    判斷優先順序：
      1. 週末 → 直接休市
      2. 未來日期 → 非週末假設開市（TWSE 還沒資料）
      3. 本地 T86 快取 → 有快取 = 確定開市
      4. TWSE T86 API 有資料 → 確定開市
      5. T86 無資料（含盤前未更新）→ MIS 即時行情交叉確認
      6. MIS 確認 → 採用 MIS 結果
      7. 兩個都失敗 → 非週末假設開市（保守策略）
    """
    if _is_weekend(date_str):
        return False

    # 未來日期：T86 必然無資料，但官方假日行事曆已公布 → 先查行事曆
    # （2026-09-24 修：原本未來日期一律回 True，查 09-25 中秋節被判「開市」）
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    if dt.date() > datetime.now().date():
        return not _check_twse_holiday_schedule(date_str)

    # 本地快取（需確認有實際資料，空檔案不算）
    date_compact = date_str.replace("-", "")
    cache_file = CACHE_DIR / f"twse_t86_{date_compact}.json"
    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding='utf-8'))
            if cached.get('stocks') and len(cached['stocks']) > 0:
                return True
        except Exception:
            pass

    # 來源 1：T86（有資料=確定開市；無資料不代表休市，盤前尚未更新）
    t86_result = _check_twse_t86(date_compact)
    if t86_result is True:
        return True

    # T86 無資料 → 查 TWSE 官方假日行事曆（最可靠，不受盤前時間影響）
    print(f"[INFO] T86 無資料，查 TWSE 假日行事曆", file=sys.stderr)
    holiday_result = _check_twse_holiday_schedule(date_str)
    if holiday_result is not None:
        if holiday_result:
            print(f"[INFO] {date_str} 在 TWSE 假日清單中，判定休市", file=sys.stderr)
        return not holiday_result  # 假日=False（休市），非假日=True（開市）

    # 假日 API 失敗 → fallback 到 MIS 即時行情
    print(f"[WARN] 假日 API 失敗，改查 MIS 即時行情", file=sys.stderr)
    mis_result = _check_twse_mis(date_str)
    if mis_result is not None:
        return mis_result

    print(f"[WARN] 所有來源都失敗，{date_str} 預設為開市", file=sys.stderr)
    return True


def is_us_trading_day(date_str):
    """查詢 Yahoo Finance ^GSPC (S&P 500) 判斷美股是否為交易日"""
    if _is_weekend(date_str):
        return False

    dt = datetime.strptime(date_str, "%Y-%m-%d")
    # Yahoo Finance chart API：查該日前後 3 天範圍，看有沒有該日的 timestamp
    period1 = int((dt - timedelta(days=1)).timestamp())
    period2 = int((dt + timedelta(days=1)).timestamp())
    url = (
        f"https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC"
        f"?period1={period1}&period2={period2}&interval=1d"
    )
    try:
        resp = requests.get(url, headers=HEADERS, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            result = data.get("chart", {}).get("result")
            if result and result[0].get("timestamp"):
                timestamps = result[0]["timestamp"]
                # 檢查是否有當天的 timestamp
                target_date = dt.date()
                for ts in timestamps:
                    ts_date = datetime.utcfromtimestamp(ts).date()
                    if ts_date == target_date:
                        return True
                return False
    except Exception as e:
        print(f"[WARN] Yahoo Finance API 查詢失敗: {e}", file=sys.stderr)

    # API 失敗時：非週末就假設開市
    print(f"[WARN] 無法確認美股 {date_str} 是否開市，預設為開市", file=sys.stderr)
    return True


def find_previous_tw_trading_day(date_str):
    """往前找上一個台股交易日"""
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    for i in range(1, 30):
        prev = dt - timedelta(days=i)
        prev_str = prev.strftime("%Y-%m-%d")
        if is_tw_trading_day(prev_str):
            return prev_str
    return None


def has_us_trading_days_since(last_tw_day, target_date):
    """
    檢查 last_tw_day (含) 到 target_date (不含) 之間，
    美股是否有至少一個交易日。
    """
    start = datetime.strptime(last_tw_day, "%Y-%m-%d")
    end = datetime.strptime(target_date, "%Y-%m-%d")

    dt = start
    while dt < end:
        date_str = dt.strftime("%Y-%m-%d")
        if is_us_trading_day(date_str):
            return True
        dt += timedelta(days=1)
    return False


def check_market_status(date_str, mode="before_market"):
    """
    判斷指定日期的市場狀態。

    mode:
      before_market — 盤前：區分 full / snapshot / skip
      intraday      — 盤中：只判斷 full / skip
      after_market   — 盤後：只判斷 full / skip
    """
    tw_open = is_tw_trading_day(date_str)

    if tw_open:
        return "full"

    # 台股休市
    if mode in ("intraday", "after_market"):
        return "skip"

    # 盤前模式：檢查美股是否有新交易日
    last_tw_day = find_previous_tw_trading_day(date_str)
    if not last_tw_day:
        return "skip"

    if has_us_trading_days_since(last_tw_day, date_str):
        return "snapshot"

    return "skip"


def main():
    if sys.platform == "win32":
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="市場狀態判斷器（動態版）")
    parser.add_argument("--date", default=None, help="目標日期 (YYYY-MM-DD)，預設今天")
    parser.add_argument("--mode", default="before_market",
                        choices=["before_market", "intraday", "after_market"],
                        help="分析模式（預設 before_market）")
    parser.add_argument("--verbose", action="store_true", help="輸出詳細資訊到 stderr")
    args = parser.parse_args()

    date_str = args.date or datetime.now().strftime("%Y-%m-%d")

    tw_open = is_tw_trading_day(date_str)
    result = check_market_status(date_str, args.mode)

    if args.verbose:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        print(f"日期: {date_str} ({weekday_names[dt.weekday()]})", file=sys.stderr)
        print(f"模式: {args.mode}", file=sys.stderr)
        print(f"台股: {'開市' if tw_open else '休市'}", file=sys.stderr)

        if not tw_open and args.mode == "before_market":
            last_tw = find_previous_tw_trading_day(date_str)
            has_us = has_us_trading_days_since(last_tw, date_str) if last_tw else False
            print(f"上一台股交易日: {last_tw}", file=sys.stderr)
            print(f"期間美股有交易: {'是' if has_us else '否'}", file=sys.stderr)

        print(f"結果: {result}", file=sys.stderr)

    # stdout 只輸出結果
    print(result)


if __name__ == "__main__":
    main()
