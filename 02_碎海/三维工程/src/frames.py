"""Feeder for the director's view and production frames."""
from timeline import *
from wet import build
import time,json
def work(opts):
    path=TMP/'film'/opts['tag']
    t0=time.time()
    for j,(s,n) in enumerate(opts['frames']):
        stem=path/tag(s,n)
        if (path/'halt').exists():break
        if any(stem.with_suffix(sfx).exists() for sfx in ['.npz','.ok','.ready','.exr']):continue
        tick=time.time()
        while len(list(path.glob('*.npz')))>=7:
            if time.time()-tick>750:raise RuntimeError('Consumer timeout')
            if (path/'halt').exists():return
            time.sleep(.21)
        t=timefield(s,(n+.5)/DUR[s])
        q=opts.get('quality',1.)
        if s==22:q*=.82
        # for shots under the foot the water cannot be seen; no need to mesh its finest details
        if s in (13,17):q*=.69
        build(t,stem.with_suffix('.npz'),q)
    print('meshing finished',time.time()-t0,flush=True)
if __name__=='__main__':
    opts=json.loads(Path(sys.argv[-1]).read_text(encoding='utf8'))
    work(opts)
