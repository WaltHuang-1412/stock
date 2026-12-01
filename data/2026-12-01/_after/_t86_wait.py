import requests, urllib3, time, datetime
urllib3.disable_warnings()
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
for i in range(30):
    try:
        j=requests.get('https://www.twse.com.tw/rwd/zh/fund/T86?date=20261201&selectType=ALL&response=json',headers=H,timeout=90,verify=False).json()
        n=len(j.get('data') or [])
        if j.get('date')=='20261201' and n>10000:
            print('READY', datetime.datetime.now().strftime('%H:%M:%S'), n); raise SystemExit(0)
        print(datetime.datetime.now().strftime('%H:%M:%S'), j.get('stat'), n, flush=True)
    except SystemExit: raise
    except Exception as e:
        print(datetime.datetime.now().strftime('%H:%M:%S'), 'err', e, flush=True)
    time.sleep(120)
print('TIMEOUT'); raise SystemExit(1)
