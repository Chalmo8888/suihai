"""Schedule a heavy volume kernel in small intervals. Compare every film
pixel with a single draw, using identical geometry, noise and shutter."""
from expose import *
from pace import cool_gate
class Meter(Guard):
    def __init__(self):
        super().__init__()
        self.spans=[]
        self.thermals=[]
    def __call__(self):
        now=monotonic()
        delta=now-self.stamp
        if delta>=.017:
            self.spans.append(delta)
            self.thermals.append(temp())
        return super().__call__()
    def stats(self):
        return [np.percentile(self.spans,[50,90,100]).round(3).tolist(),np.percentile(self.thermals,[50,90,100]).round(1).tolist()]
def compare(frameids):
    cool_gate(True,park=True)
    r=SeaStudio((3840,1920),2)
    r.cull=True;r.unsteady='required'
    stats={i:[] for i in [1,4]}
    r.guard=Guard()
    active=0
    try:
        for index,s in enumerate(frameids):
            n={24:81,25:34,26:70,27:111,28:53,29:123}[s]
            grab=lambda dt:take(s,(n+.5+dt)/DUR[s])
            # Warm the texture pages once.
            if index==0:r.render(grab,1,1,float(CUT[s]+n))
            results={}
            for stripes in ([1,4] if index%2==0 else [4,1]):
                cool_gate(True,park=True)
                r.fog_stripes=stripes
                start=monotonic()
                r.guard=m=Meter()
                frame=r.render(grab,2,4,float(CUT[s]+n))
                t=monotonic()-start
                print('Gate',s,stripes,'wall %.2f work %.2f'%(t,t-m.total),'spans and T',*m.stats(),flush=True)
                stats[stripes].append(t)
                results[stripes]=frame
            diff=np.count_nonzero(results[1]!=results[4])
            print('Compare',tag(s,n),'different channels',diff,flush=True)
            assert diff==0
            active+=1
    finally:r.ctx.release()
    print('Passed',active, {j:round(sum(v),3) for j,v in stats.items()},flush=True)
if __name__=='__main__':compare([int(a) for a in sys.argv[1:]] or [25,26,27,28,29,24])
