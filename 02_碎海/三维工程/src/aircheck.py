"""Shader regression. The bounded path must retain every stored pixel."""
from samplepace import *
def compare(jobs):
    from coast import Ridges
    cool_gate(True,park=True)
    r=SeaStudio((3840,1920),2)
    r.cull=True;r.unsteady='required'
    r.guard=g=Gate(True)
    r.fog_stripes=8
    r.land=l=Ridges(r,src,r.quality)
    l.veil=original=r.program(QUAD,l.dawn+src('drizzle.frag'))
    fast=r.program(QUAD,'#define AIR_BOUNDS\n'+l.dawn+src('drizzle.frag'))
    a=monotonic()
    try:
        first=True;dur={0:[],1:[]};worst=0
        for s,n in jobs:
            grab=lambda dt:take(s,(n+.5+dt)/DUR[s])
            if first:r.render(grab,1,1,float(CUT[s]+n))
            which=(0,1) if len(dur[0])%2==0 else (1,0)
            images={}
            for k in which:
                l.veil=(original,fast)[k]
                g.span.clear();g.maxT=0;g.minT=99;g.warn=0
                hold=g.total;tick=monotonic()
                images[k]=r.render(grab,2,4,float(CUT[s]+n))
                t=monotonic()-tick
                m=[e[0] for e in g.span if e[2].startswith('mist') or e[2].startswith('exposure')]
                print(tag(s,n),k,'wall %.3fs active %.3fs fog %.3fs T %d/%d slow %d'%(t,t-g.total+hold,sum(m),g.minT,g.maxT,g.warn),flush=True)
                dur[k].append(sum(m))
            diff=float(np.max(np.abs(images[0].astype('f')-images[1].astype('f'))))
            err=np.count_nonzero(images[0]!=images[1])
            print('Difference',err,'max',diff,flush=True)
            worst=max(worst,diff)
            first=False
    finally:r.ctx.release()
    print('Total fog seconds',round(sum(dur[0]),3),round(sum(dur[1]),3),'worst',worst,flush=True)
    print('Done',monotonic()-a,flush=True)
    assert worst==0.
if __name__=='__main__':
    jobs=[(24,24),(24,81),(25,34),(26,70),(27,111),(28,53),(29,123)]
    compare(jobs[:int(sys.argv[1])] if len(sys.argv)>1 else jobs)
