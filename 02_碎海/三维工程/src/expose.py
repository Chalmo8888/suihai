"""Offline high-resolution exposure of geometrically modelled ocean shots.
The negative is packed to a ten bit ProRes 422 HQ cut on the last frame of
each shot. Missing cuts and unfinished negatives are resumable.
"""
from lagoon import *
from take import take
import finish
from timeline import tag,FPS
import traceback,shutil
from time import monotonic
# Number of temporal samples and spatial sub-samples per shutter
BUDGET={
 0:(10,13),1:(14,8),2:(18,8),3:(17,9),4:(14,9),5:(14,8),6:(16,8),
 7:(11,8),8:(17,8),9:(14,13),10:(12,9),23:(9,10),24:(6,8),25:(7,11),
 26:(6,10),27:(8,8),28:(8,10),29:(6,8),30:(4,6),31:(4,6)}
class Guard:
    """Pace this context only. Keep an even duty cycle across NVML polls."""
    def __init__(self):
        self.stamp=monotonic()
        self.total=0.
        self.bias=0.
    def __call__(self):
        now=monotonic()
        delta=now-self.stamp
        if delta<.017:return
        t=temp()
        # The temperature sample refreshes roughly twice a second. A short
        # memory and a lower duty cycle on wake avoid alternating hot and
        # cold batches. None of this affects the shutter or the scene clock.
        if t>=84:
            from pace import cool_gate
            self.bias=min(1.1,self.bias+.32)
            cool_gate(force=True,park=True)
        elif t:
            work=min(.142,delta)
            if t<=79:self.bias=max(.0,self.bias-.124*work)
            factor=1.37 if t<68 else 1.68 if t<72 else 1.87 if t<75 else 2.08 if t<78 else 2.35 if t<80 else 2.72 if t<82 else 3.26
            time.sleep((factor+self.bias)*work)
        self.stamp=monotonic()
        self.total+=self.stamp-now
def valid(s):
    p=finish.path(s)
    return p.exists() and finish.probe(p)==(finish.W,finish.H,DUR[s],24)
def frameok(s,n):
    p=finish.framefile(s,n)
    return p.exists() and p.stat().st_size==finish.W*finish.H*6
def run(args):
    start=monotonic()
    clock=time.strftime
    reshoots=getattr(args,'reshoots',())
    shots=[s for s in (args.shots or SEA) if s in SEA and (s in reshoots or not valid(s))]
    folder=TMP/'film'/'Zephyr'
    folder.mkdir(exist_ok=True,parents=True)
    if not shots:return
    from pace import cool_gate
    cool_gate(force=True,park=True)
    guard=Guard()
    studio=SeaStudio((finish.W,finish.H),args.quality)
    studio.guard=guard
    studio.cull=True
    studio.fog_stripes=8
    studio.air_bounds=True
    studio.unsteady='required'
    try:
        for s in shots:
            if 24<=s<30 and args.quality==2:
                from daypace import Gate
                if not isinstance(studio.guard,Gate):
                    studio.guard=guard=Gate()
            sec=monotonic()
            nT,nD=BUDGET[s]
            if args.temporal:nT=args.temporal
            if args.lens:nD=args.lens
            print('BEGIN',s,SHOT[s][0],nT,nD,'temperature',temp(),flush=True)
            for n in range(DUR[s]):
                if (folder/'hold').exists():
                    print('HOLD',flush=True);return
                if frameok(s,n):
                    if n==DUR[s]-1:finish.seal(s)
                    continue
                if shutil.disk_usage(ROOT).free<14*1024**3:raise RuntimeError('E: storage below the render reserve')
                a=monotonic()
                ts=CUT[s]+n
                def grab(dt):
                    return take(s,(n+.5+dt)/DUR[s])
                if s==31 and n>=229:
                    from titlepage import Title
                    if not hasattr(studio,'title'):
                        studio.title=Title(studio)
                        studio.values=dict(res=studio.size)
                    rgb=studio.title.expose(studio.post.out,(n+.5)/FPS,ts)[::-1]
                    guard()
                else:
                    rgb=studio.render(grab,int(nT),int(nD),float(ts))
                test=rgb[::15,::15].astype('f')
                assert np.isfinite(test).all() and test.max()<=1.001 and test.min()>=-.001,tag(s,n)
                if s not in (0,31) and test.max()<.082:raise RuntimeError('unexpected dark frame')
                finish.storeframe(rgb,s,n)
                now=monotonic()
                print(clock('%H:%M:%S'),tag(s,n),'%.2fs elapsed %.1f hold %.1f'%(now-a,now-start,guard.total),'T',temp(),flush=True)
                if n%8==6:guard()
                if args.single:return
            assert valid(s)
            print('SEALED',s,round(monotonic()-sec,1),flush=True)
    finally:
        studio.ctx.release()
    print('READY',shots,round(monotonic()-start,1),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('shots',nargs='*',type=int)
    p.add_argument('--quality',type=int,default=2)
    p.add_argument('--temporal',type=int)
    p.add_argument('--lens',type=int)
    p.add_argument('--single',action='store_true')
    sys.exit(run(p.parse_args()))
