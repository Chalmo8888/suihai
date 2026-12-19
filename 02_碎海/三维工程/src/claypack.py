"""Offline interchange of the *same* PBF solution, with a lighter display
surface, for the interactive Blender project. The renderer uses wet.py
at full resolution. One cache sample per exposed film frame, without retiming.
"""
from timeline import *
import time,shutil,argparse
CACHE=TMP/'abc'
FILE=DCC/'缓存'/'碗中水.abc'
FIRST=int(CUT[11])
COUNT=int(CUT[23]-FIRST)
def film_index(frame):
    g=FIRST+frame-1
    s=int(np.searchsorted(CUT,g,side='right'))-1
    assert s in ROOM
    n=g-int(CUT[s])
    t=timefield(s,(n+.5)/DUR[s])
    return s,n,t
def entry(f):return CACHE/f'R{f:04d}.npz'
def sample_file(f,force=False):
    from wet import wt
    import fast_simplification as fs
    s,n,t=film_index(f)
    path=entry(f)
    if path.exists() and not force:return
    if shutil.disk_usage(ROOT).free<15*1024**3:raise OSError('Render reserve')
    start=time.monotonic()
    a=wt(t,quality=.82 if s==22 else .69 if s in (13,17) else 1.,show=False)
    p,i=fs.simplify(a['p'],a['f'],target_reduction=.812,agg=7.28)
    vr=p.astype('f')
    assert len(i)>0 and len(vr)>0 and np.isfinite(vr).all()
    assert i.min()>=0 and i.max()<len(vr)
    halo=a['halo'];halo=halo[halo[:,3]>=.0068]
    base=path.with_suffix('.part')
    with base.open('wb') as fh:
        np.savez(fh,p=vr,f=i.astype('i'),halo=halo)
    os.replace(base,path)
    print(time.strftime('%H:%M:%S'),f,tag(s,n),len(p),len(i),len(halo),round(time.monotonic()-start,2),flush=True)
def batch():
    CACHE.mkdir(exist_ok=True)
    a=argparse.ArgumentParser()
    a.add_argument('indices',type=int,nargs='*')
    a.add_argument('--redo',action='store_true')
    a.add_argument('--start',type=int,default=1)
    a.add_argument('--last',type=int,default=COUNT)
    req=a.parse_args()
    for f in req.indices or range(req.start,req.last+1):
        if (CACHE/'hold').exists():break
        sample_file(f,req.redo)
    print('CACHED',len(list(CACHE.glob('R*.npz'))),COUNT)
if __name__=='__main__':batch()
