import json, math, os, statistics, time
from pathlib import Path
import httpx

BASE = os.getenv('BASE_URL','https://dummyjson.com')
PATHS = ['/docs/auth','/docs/users','/docs/products','/products/1','/products']
N = 5
out = []
with httpx.Client(base_url=BASE,timeout=5,follow_redirects=True) as c:
    try:
        c.get('/docs/auth').raise_for_status()
    except httpx.HTTPError as e:
        Path('performance.json').write_text(json.dumps({'status':'blocked','error':str(e),'successful_samples':0,'planned_samples':N*len(PATHS)},indent=2),encoding='utf-8')
        print('Blocked:',e)
        raise SystemExit(2)
    for path in PATHS:
        samples, failures = [], []
        for _ in range(N):
            start = time.perf_counter()
            try:
                r = c.get(path)
                r.raise_for_status()
                samples.append(round((time.perf_counter()-start)*1000,2))
            except httpx.HTTPError as e:
                failures.append(type(e).__name__)
            time.sleep(.25)
        ordered = sorted(samples)
        out.append({'path':path,'attempts':N,'success':len(samples),'errors':len(failures),
            'error_types':sorted(set(failures)), 'samples_ms':samples,
            'mean_ms':round(statistics.mean(samples),2) if samples else None,
            'median_ms':round(statistics.median(samples),2) if samples else None,
            'p95_ms':ordered[math.ceil(.95*len(ordered))-1] if samples else None,
            'max_ms':max(samples) if samples else None})
Path('performance.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out,indent=2))
