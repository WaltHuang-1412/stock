# 等背景輪詢輸出出現 READY/TIMEOUT（不另打 TWSE）
import time, sys, datetime
p = sys.argv[1]
end = time.time() + int(sys.argv[2])
while time.time() < end:
    s = open(p, encoding='utf-8', errors='replace').read()
    if 'READY' in s or 'TIMEOUT' in s:
        break
    time.sleep(10)
print(open(p, encoding='utf-8', errors='replace').read()[-1500:])
print(datetime.datetime.now().strftime('%H:%M:%S'))
