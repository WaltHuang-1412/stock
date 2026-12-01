# 退避後單次查詢（www.twse.com.tw 先前連線被拒，拉長間隔避免限流）
import time, datetime, requests, urllib3
urllib3.disable_warnings()
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
time.sleep(450)
try:
    r=requests.get('https://www.twse.com.tw/rwd/zh/fund/T86?date=20261201&selectType=ALL&response=json',headers=H,timeout=100,verify=False)
    try:
        j=r.json(); print(datetime.datetime.now().strftime('%H:%M:%S'), r.status_code, j.get('stat'), j.get('date'), len(j.get('data') or []))
    except Exception:
        print(datetime.datetime.now().strftime('%H:%M:%S'), 'non-json', r.status_code, r.text[:400])
except Exception as e:
    print(datetime.datetime.now().strftime('%H:%M:%S'), 'err', str(e)[:200])
