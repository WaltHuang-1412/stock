import requests, urllib3, time
urllib3.disable_warnings()
H={'User-Agent':'Mozilla/5.0','Accept':'application/json'}
for name,url in [('T86','https://www.twse.com.tw/rwd/zh/fund/T86?date=20261201&selectType=ALL&response=json'),('BFI82U','https://www.twse.com.tw/rwd/zh/fund/BFI82U?dayDate=20261201&type=day&response=json'),('FMTQIK','https://www.twse.com.tw/rwd/zh/afterTrading/FMTQIK?date=20261201&response=json')]:
    t=time.time()
    try:
        j=requests.get(url,headers=H,timeout=90,verify=False).json()
        print(name, round(time.time()-t,1),'s', j.get('stat'), j.get('date'), len(j.get('data') or []))
        if name=='BFI82U':
            for r in j.get('data') or []: print(r)
        if name=='FMTQIK':
            for r in (j.get('data') or [])[-3:]: print(r)
    except Exception as e:
        print(name, 'fail', round(time.time()-t,1), e)
    time.sleep(5)
