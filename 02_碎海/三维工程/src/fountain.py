"""Transient miniature-scale crown under the suspended vessel.

Sample a continuous column at launch, with a varying velocity profile along
the crest and strands near the leading edge. Recover two-sided closed surfaces
from particle mass so a jet can stretch, pinch thin and break into drops.
"""
from world import *
from take import take,DUR
from wet import laplac,splat,ndi,marching_cubes
from numba import njit
from functools import lru_cache
import time
CACHE=SIM/'fountain'
@lru_cache(None)
def source():
    rng=np.random.default_rng(27787)
    ns,nh=1571,155
    a,v=np.meshgrid(np.linspace(-pi,pi,ns,endpoint=False),np.linspace(.0,1.,nh))
    A=a.flatten();H=v.flatten()
    def noise(u,v):
        b=ndi.gaussian_filter(rng.normal(size=a.shape),[v,u],mode='wrap').ravel()
        return b/b.std()
    ca=np.cos(A);sa=np.sin(A)
    d=xyz(ca,sa,0.)
    side=xyz(-sa,ca,0.)
    zs=noise(33,99)
    rough=noise(8,17)
    vein=noise(3.6,29)
    fine=noise(3.2,3.6)
    level=.48*np.sin(5.*A+.39)+.35*np.sin(11.*A+2.7)+.19*np.sin(21.*A-.13)
    density=.82+.17*zs+.15*rough+.23*vein+.156*fine
    rim=np.exp(-((H-.988)/.064)**2)
    # A folded curtain, thrown outward as the crest passes the hull
    rear=np.clip(.862+sa,0.,1.)
    left=np.exp(-((ca+.872)/.33)**2)
    right=np.exp(-((ca-.946)/.199)**2)
    edge=.907+.102*np.sin(7.*A+1.24)+.117*np.sin(11.*A+3.796)+.072*np.sin(16.*A+2.85)
    shoulder=.47+.39*left+.33*right+.081*np.sin(5.*A+.36)
    openness=np.minimum(1.,np.maximum(0.,(sa+.844)*2.62))
    active=(.24+.86*shoulder)*openness*(.861+.201*rear)
    phase=(.033-.011*level)+.016*zs
    width=.28+.09*level+.023*vein+.029*rough
    r=1.062+.09*level+.024*rough+.019*fine+.48*width*(H-.5)
    base=xyz(1.526+1.21*ca*r,.301+.699*sa*r,.686+.13*level+.087*zs+.097*H+.034*rough)
    # The outward front undergoes aerodynamic breakup first
    speed=active*edge*(4.394+.427*zs+.247*rough+.169*vein)*(.427+.669*H)
    vel=d*((.452+.137*rough+.351*level+.071*vein)*(1.+.16*rear)+1.305*H*H)[:,None]
    vel+=side*(.32*zs+.071*rough+.095*vein)[:,None]
    vel+=xyz(-.731,.043,speed)
    vel+=rng.normal(size=base.shape)*(.009+.041*rim[:,None])
    return base,vel,d,side,phase,H,A,active,density,rim,rough,fine,vein
def mass(time):
    base,vel,d,side,phase,H,A,active,density,rim,rough,fine,vein=source()
    t=time-27.874-phase-(1.-H)*.211
    stem=np.clip(t/.05,.0,1.)
    age=np.maximum(0.,t)
    pos=base+age[:,None]*vel
    pos[:,2]-=7.893*age*age
    pos+=d*(.086*np.sin(9.*A+6.*H+time)*np.sin(5.*age))[:,None]
    pos[:,0]-=.431*age*age
    pos[:,2]+=.027*np.sin(A*37.+H*6.118)+.014*vein
    # Drain into the bead on the leading rim as the membrane stretches
    level=.514+.558*age+.127*H-.234*rim
    keep=(density*stem>level)&(active>.44)&(pos[:,2]>-.356)
    return np.ascontiguousarray(pos[keep],dtype='f')
@njit(cache=True)
def normals(v,f):
    q=np.zeros_like(v)
    for i,j,k in f:
        x,y,z=v[j,0]-v[i,0],v[j,1]-v[i,1],v[j,2]-v[i,2]
        a,b,c=v[k,0]-v[i,0],v[k,1]-v[i,1],v[k,2]-v[i,2]
        for m in (i,j,k):
            q[m,0]+=y*c-b*z
            q[m,1]+=z*a-c*x
            q[m,2]+=x*b-a*y
    return q
def fluid(time,dx=.016):
    p=mass(time)
    if len(p)<1200:return np.zeros((4,6),'f'),np.array([[0,1,2]],'i')
    # Use a stationary lattice, aligned across all subframes
    pos=p/dx
    lo=np.floor(pos.min(axis=0))-5.
    dims=np.ceil(pos.max(axis=0)-lo).astype('i')+6
    dens=np.zeros(dims,'f')
    splat(pos-lo,dens)
    G=ndi.gaussian_filter(dens,1.16,truncate=2.8)
    threshold=(dx/.017)**2*.317
    if G.max()<=threshold:return np.zeros((4,6),'f'),np.array([[0,1,2]],'i')
    v,f,n,_=marching_cubes(G,threshold,allow_degenerate=False,gradient_direction='descent')
    v=laplac(v.copy(),f.copy(),9)
    q=normal(normals(v,f))
    q=normal(laplac(q.copy(),f,6))
    return np.ascontiguousarray(np.c_[(v+lo)*dx,q],dtype='f'),np.ascontiguousarray(f,dtype='i')
def prepare(s,j,dx=.0125,name='l'):
    field=CACHE/f'{name}{s:02d}_{j:04d}.npz'
    if field.exists():return field
    q=take(s,(j+.5)/DUR[s])
    t=time.time()
    p,f=fluid(q.tm,dx)
    CACHE.mkdir(exist_ok=True,parents=True)
    np.savez(field.with_suffix('.tmp.npz'),p=p,f=f)
    os.replace(field.with_suffix('.tmp.npz'),field)
    print(field.name,round(q.tm,4),len(p),len(f),round(time.time()-t,2),flush=True)
    return field
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser()
    a.add_argument('s',type=int,nargs='*')
    a.add_argument('--frames',type=int,nargs='+')
    a.add_argument('--dx',type=float,default=.0125)
    a.add_argument('--name',default='l')
    p=a.parse_args()
    for s in p.s or (9,10):
        for j in p.frames or range(int(DUR[s])):
            prepare(s,j,p.dx,p.name)
