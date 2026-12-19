"""Selected CC0 assets from Poly Haven, with checksums."""
from pathlib import Path
import json,sys,hashlib,urllib.request as u,time,concurrent.futures as cf
root=Path(__file__).resolve().parents[2]
dest=root/'三维工程/assets'
cache=root/'工作区/cache'
def get(url):
    assert url.startswith(('https://api.polyhaven.com/','https://dl.polyhaven.org/'))
    for i in range(3):
        try:
            with u.urlopen(u.Request(url,headers={'User-Agent':'SeaInShards / 1.0 (private 3D animation project)'}),timeout=50) as f:
                return f.read()
        except Exception:
            if i==2:raise
            time.sleep(3+i*5)
def meta(path):
    p=cache/(path.replace('/','_').replace('?','_')+'.json')
    if not p.exists():p.write_bytes(get('https://api.polyhaven.com/'+path))
    return json.loads(p.read_bytes())
def fetch(req):
    name,channel,res,fmt=req
    try:
        record=meta('files/'+name)[channel][res][fmt]
        f=dest/f'{name}_{channel}_{res}.{fmt}'
        if not f.exists() or hashlib.md5(f.read_bytes()).hexdigest()!=record['md5']:
            data=get(record['url'])
            assert hashlib.md5(data).hexdigest()==record['md5']
            f.write_bytes(data)
        print(f.name,'OK')
    except Exception as e:print(req,e)
if __name__=='__main__':
    q=[]
    for tok in sys.argv[1:]:
        if tok=='catalog':
            for kind in ['hdris','textures']:meta('assets?t='+kind)
            continue
        name,channels,res,fmt=tok.split(':')
        meta('files/'+name)
        q.extend((name,ch,res,fmt) for ch in channels.split(','))
    with cf.ThreadPoolExecutor(max_workers=3) as th:list(th.map(fetch,q))
