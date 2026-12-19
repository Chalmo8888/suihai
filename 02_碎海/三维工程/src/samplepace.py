"""Measure exposure timing and image equivalence under alternative strip sizes."""
from expose import *
from daypace import Gate
from pace import cool_gate
def display(g,elapsed,hold):
    print('elapsed %0.3f work %0.3f'%(elapsed,elapsed-g.total+hold),'temp',g.minT,g.maxT,'level',round(g.level,3),'hot',g.warn,flush=True)
    for site in sorted({s[-1] for s in g.span}):
        a=np.array([[dt*1.e3,t] for dt,t,k in g.span if k==site])
        print('site',site,len(a),'ms',np.round(np.sum(a[:,0])),np.round(np.percentile(a[:,0],[50,90,100]),2),'temp',int(np.max(a[:,1])),flush=True)
    g.span.clear();g.minT=99;g.maxT=0;g.warn=0
def test(s=24,n=24,sizes=(4,8),shots=3):
    cool_gate(True,park=True)
    r=SeaStudio((3840,1920),2)
    r.cull=True;r.unsteady='required'
    r.guard=g=Gate(True)
    grab=lambda dt:take(s,(n+.5+dt)/DUR[s])
    start=monotonic()
    try:
        ref=None
        for sz in sizes:
            r.fog_stripes=sz
            a=monotonic();hold=g.total
            im=r.render(grab,shots,4,float(CUT[s]+n))
            print(tag(s,n),sz,flush=True)
            display(g,monotonic()-a,hold)
            if ref is not None:
                diff=np.count_nonzero(ref!=im)
                print('Compare',diff,flush=True)
                assert diff==0
            ref=im
            cool_gate(True,park=True)
    finally:r.ctx.release()
    print('Done',monotonic()-start,flush=True)
if __name__=='__main__':test(*map(int,sys.argv[1:]))
