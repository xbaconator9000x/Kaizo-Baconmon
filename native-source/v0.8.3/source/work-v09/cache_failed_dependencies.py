from pathlib import Path
import re,urllib.request,urllib.error,concurrent.futures,json
R=Path(__file__).parent.resolve();log=(R/'gradle-final.log').read_text();urls=set(re.findall(r'403 Forbidden: (https://[^)\s]+)',log));repo=R/'toolchain/maven-cache'
def fetch(u):
 rel=u.split('/dl/android/maven2/',1)[1] if '/dl/android/maven2/' in u else u.split('/maven2/',1)[1];p=repo/rel;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():return ('cached',rel)
 try:
  with urllib.request.urlopen(u,timeout=30) as f:data=f.read()
  p.write_bytes(data);return ('saved',rel,len(data))
 except urllib.error.HTTPError as e:
  if e.code==404:return ('absent',rel)
  return ('failed',rel,e.code)
 except Exception as e:return ('failed',rel,str(e))
requests=[]
for u in urls:
 if u.endswith('.pom'):requests.extend(u[:-4]+x for x in ['.pom','.module','.aar','.jar'])
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 results=list(pool.map(fetch,requests))
(R/'dependency-cache-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
