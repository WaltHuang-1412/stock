import time, datetime, sys
p = sys.argv[1]; end = time.time() + int(sys.argv[2])
while time.time() < end:
    s = open(p, encoding='utf-8', errors='replace').read()
    if 'READY' in s or 'TIMEOUT' in s:
        break
    time.sleep(10)
lines = open(p, encoding='utf-8', errors='replace').read().strip().splitlines()
print('\n'.join(l[:200] for l in lines[-4:]))
print(datetime.datetime.now().strftime('%H:%M:%S'))
