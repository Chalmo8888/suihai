"""Compare complete floating-point shutter results with and without culling."""
from expose import *
from pace import cool_gate
def check(groups):
    cool_gate(force=True,park=True)
    studio=SeaStudio((3840,1920),2)
    studio.unsteady='required'
    studio.guard=guard=Guard()
    try:
        activeTimes=[0.,0.]
        worst=0.
        for s in groups:
            n=round(DUR[s]*{0:.81,1:.014,2:.58,3:.63,4:.41,5:.72,6:.48,7:.8,8:.64,9:.58,10:.95,
                             24:.16,25:.14,26:.559,27:.58,28:.53,29:.85,30:.433}[s])
            nT,nD=(2,4) if s in [2,3,10,25,27] else (1,5)
            grab=lambda dt:take(s,(n+.5+dt)/DUR[s])
            # Start with the same fully initialised resources, including
            # reflection maps. Interleave order to balance thermal effects.
            if s in [groups[0],24]:
                studio.cull=True
                studio.render(grab,1,2,float(CUT[s]+n))
            result={}
            bias={}
            active={}
            for j in ([0,1] if s%2 else [1,0]):
                start=monotonic()
                pause=guard.total
                studio.cull=bool(j)
                d=studio.render(grab,nT,nD,float(CUT[s]+n))
                t=monotonic()-start
                bias[j]=t
                active[j]=t-(guard.total-pause)
                activeTimes[j]+=active[j]
                result[j]=d.copy()
            changed=np.count_nonzero(result[0]!=result[1])
            maxErr=mean=0.
            if changed:
                E=np.abs(result[0].astype('f')-result[1])
                maxErr=float(np.max(E))
                mean=float(np.mean(E))
                print('Non-identical',s,'peak',maxErr,'at',np.unravel_index(np.argmax(E),E.shape),'rms',(E**2).mean()**.5,'mean',mean)
                worst=max(worst,maxErr)
            print('CHECK',tag(s,n),'particles',studio.breakers.peak,'changed channels',changed,'wall',round(bias[0],2),round(bias[1],2),'work',round(active[0],3),round(active[1],3),temp(),flush=True)
        print('TOTAL ACTIVE',activeTimes,'speedup',round(activeTimes[0]/activeTimes[1],3),'maxError',worst,flush=True)
        assert worst==.0
    finally:studio.ctx.release()
if __name__=='__main__':
    check(list(map(int,sys.argv[1:])) or list(range(11))+list(range(24,31)))
