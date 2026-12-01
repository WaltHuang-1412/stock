import time, datetime, requests, urllib3
urllib3.disable_warnings()
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
for name,u in [('BFI82U','https://www.twse.com.tw/rwd/zh/fund/BFI82U?dayDate=20261201&type=day&response=json'),
               ('T86-半導體','https://www.twse.com.tw/rwd/zh/fund/T86?date=20261201&selectType=24&response=json')]:
    t=time.time()
    try:
        r=requests.get(u,headers=H,timeout=60,verify=False)
        try:
            j=r.json(); print(name, round(time.time()-t,1), r.status_code, j.get('stat'), j.get('date'), len(j.get('data') or []))
        except Exception:
            print(name, 'non-json', r.status_code, r.text[:300])
    except Exception as e:
        print(name,'err',round(time.time()-t,1),str(e)[:160])
    time.sleep(20)
print(datetime.datetime.now().strftime('%H:%M:%S'))
