"""Airborne lenses shared by the Cycles rig and the Alembic archive."""
from timeline import *
@lru_cache(None)
def emission():
    n=420
    rng=np.random.default_rng(225)
    ti=rng.uniform(-.031,.13,n)
    wave=rng.normal(0.,.197,n)
    base=xyz(.963+ti*4.33,.144+wave,4.331+ti*1.68-26.*ti*ti)
    vs=xyz(rng.normal(4.864,1.02,n),wave*1.6+rng.normal(0,.68,n),rng.uniform(.94,3.89,n)-52.*ti)
    r=rng.uniform(.05,1,n)**3*.0105+.0025
    r[::57]*=2.45
    return ti,base,vs,r
@lru_cache(None)
def macro_clearance():
    """Minimum separation over the *whole* moving macro take, including
    fractional exposures. Since all lenses follow the same gravity, their
    relative trajectory is a straight line. A lens that clips the central
    drop's clearance zone must stay out of the casting for this whole shot.
    """
    ti,base,vs,r=emission()
    a,b=TP[4:6]
    def offset(t):
        tau=t-ti
        x=base+vs*tau[:,None]
        x[:,2]-=.5*gravity*tau**2
        return x-lenslet(t)
    start=offset(a)
    delta=offset(b)-start
    closest=np.clip(-np.sum(start*delta,axis=1)/np.maximum(1.e-20,np.sum(delta**2,axis=1)),0.,1.)
    return np.linalg.norm(start+closest[:,None]*delta,axis=1)>.079
def spray_lenses(t):
    ti,base,vs,r0=emission()
    tau=t-ti
    X=base+vs*tau[:,None]
    X[:,2]-=.5*gravity*tau*tau
    r=r0*np.clip(tau/.011,0.,1.)
    keep=macro_clearance() if TP[4]<=t<TP[5] else (np.linalg.norm(X-lenslet(t),axis=1)>.079)
    on=(X[:,2]>.006)&(r>.0015)&keep
    return X,vs,r,on
