from concurrent.futures import ThreadPoolExecutor
import time,urllib.request,statistics,os
def read(i):
    t=time.perf_counter()
    try:
        with urllib.request.urlopen(os.getenv('SHOP_URL','http://127.0.0.1:18336'),timeout=12) as r:
            assert b'Field notebook' in r.read()
        return (time.perf_counter()-t)*1000
    except Exception: return None
print('clients,attempts,errors,mean_ms,p95_ms,ok_per_second')
for n in (1,4,8):
    start=time.perf_counter()
    with ThreadPoolExecutor(n) as pool:
        a=sorted(x for x in pool.map(read,range(48)) if x is not None)
    print(n,48,48-len(a),round(statistics.mean(a),1) if a else '-',round(a[int(.95*len(a))],1) if a else '-',round(len(a)/(time.perf_counter()-start),2),sep=',',flush=True)
