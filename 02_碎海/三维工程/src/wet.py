"""Reconstruct a smooth triangulated free surface, lens droplets and hero pose."""
from world import *
import json,time,shutil
from drop import samples
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from numba import njit
@njit(cache=True)
def splat(pos,grid):
    for i in range(len(pos)):
        x,y,z=pos[i]
        a,b,c=int(x),int(y),int(z)
        if 2<=a<grid.shape[0]-2 and 2<=b<grid.shape[1]-2 and 2<=c<grid.shape[2]-2:
            f=x-a;g=y-b;h=z-c
            for j in range(2):
                for k in range(2):
                    for l in range(2):
                        grid[a+j,b+k,c+l]+=(f if j else 1.-f)*(g if k else 1.-g)*(h if l else 1.-h)
@njit(cache=True)
def gather(pos,grid):
    v=np.zeros(len(pos),np.float32)
    for i in range(len(pos)):
        x,y,z=pos[i]
        a,b,c=int(x),int(y),int(z)
        if 0<=a<grid.shape[0]-1 and 0<=b<grid.shape[1]-1 and 0<=c<grid.shape[2]-1:
            f=x-a;g=y-b;h=z-c
            for j in range(2):
                for k in range(2):
                    for l in range(2):
                        v[i]+=(f if j else 1.-f)*(g if k else 1.-g)*(h if l else 1.-h)*grid[a+j,b+k,c+l]
    return v
@njit(cache=True)
def laplac(p,f,count):
    deg=np.zeros((len(p),1),dtype=np.float32)
    sums=np.zeros_like(p)
    for i,j,k in f:
        deg[i,0]+=2
        deg[j,0]+=2
        deg[k,0]+=2
    for j in range(len(p)):
        deg[j,0]=max(deg[j,0],.1)
    for it in range(count):
        sums[:]=0.
        for i,j,k in f:
            for ax in range(3):
                x=p[i,ax];y=p[j,ax];z=p[k,ax]
                sums[i,ax]+=y+z
                sums[j,ax]+=z+x
                sums[k,ax]+=x+y
        beta=.51 if it%3!=2 else -.36
        for i in range(len(p)):
            for ax in range(3):
                p[i,ax]+=beta*(sums[i,ax]/deg[i,0]-p[i,ax])
    return p
def droplets(w,dens,dx,air):
    i=np.arange(len(w),dtype=np.uint32)
    x=((i*2654435761)^((i*1664525+1013904223)>>9))
    y=((x>>11)&65535).astype('f')/65535.
    # Separate from the main implicit surface at the vanishing thickness.
    amount=np.clip((.305-dens)*7.1,0,1)
    amount*=np.clip((w[:,2]-.005)*160.,0.,1.)
    # fine offshoots, large hero lenslets
    a=(amount>.016)&(dens>.0001)&(y<air)
    size=dx*(.19+.48*(y[a]/air)**1.89)*np.sqrt(amount[a])
    return np.c_[w[a],size].astype('f')
def boatxy(t):
    # world position relative to the moving mass of water
    if t<0:
        return np.array([-.125+.88*(t+.22),.108-.287*(t+.22)])
    return np.array([.0686+t*1.865,.045-.311*t])
def sample_top(p,xy):
    r2=((p[:,:2]-xy.astype('f'))**2).sum(1)
    q=p[r2<.059**2,2]
    if len(q)<6:return -1.
    return np.percentile(q,98.91)
def boatgeom(a,t):
    r,p=rigid(min(0.,t))
    xy=boatxy(t)+p[:2]
    if t>0:xy+=vc((.154,.08))*t
    z=sample_top(a,xy)
    dz=vc([sample_top(a,xy+q)-sample_top(a,xy-q) for q in [vc([.057,0]),vc([0,.057])]])/.114
    return np.array([*xy,z+.0115,*np.clip(dz,-.768,.768),-.52-.65*t])
def wt(t,tag='pearl',quality=1.,show=True):
    c=time.time()
    info=json.loads((SIM/tag/'splash.json').read_text())
    dx=info['dx'];impact=info['hit']
    a=samples(tag,t,cubic=True)
    pose=boatgeom(a[::2],t)
    after=step(impact+.009,impact+.101,t)
    # At late times the exterior spray is represented by analytic lenslets
    # rather than expanding the entire volume around the most distant drop.
    h=dx*(.66+.18*after)/quality
    pmin=a.min(0);pmax=a.max(0)
    cut1=np.maximum(pmin,vc([-1.31,-1.86,0.]));cut2=np.minimum(pmax,vc([3.38,2.02,5.4]))
    if t<impact+.008:
        cut1=pmin;cut2=pmax
    ori=np.floor(cut1/h)*h-6*h
    shape=np.ceil((cut2-ori)/h).astype('i')+7
    if np.prod(shape)>37000000:
        h*=float(np.prod(shape)/37000000)**(1/3)
        shape=np.ceil((cut2-ori)/h).astype('i')+7
    pos=((a-ori)/h).astype('f')
    grid=np.zeros(shape,dtype='f')
    splat(pos,grid)
    grid*=(dx/h)**3
    w=max(.73,np.sqrt(max(.14,(.856*dx/h)**2-.148)))
    ndi.gaussian_filter(grid,w,truncate=3.15,output=grid)
    rho=gather(pos,grid)
    droplets_data=droplets(a,rho,dx,blend(.96,.172,after))
    th=.222+.027*after
    vertices,faces,_,_=marching_cubes(grid,level=th,gradient_direction='ascent',method='lorensen')
    # normals winding diagnostic: outward positive
    v=np.ascontiguousarray(vertices,dtype='f')
    f=np.ascontiguousarray(faces,dtype='i')
    laplac(v,f,6 if after<.16 else 4)
    v=v*h+ori
    if t>impact:v[:,2]=np.maximum(-.0007,v[:,2])
    ix=np.arange(0,len(f),11)
    aa,bb,cc=[v[f[ix,k]] for k in range(3)]
    volume=np.einsum('ij,ij->',aa,np.cross(bb,cc))*11./6
    if volume<0:f=f[:,::-1].copy()
    if show:print(f'{t:+.6f} vol {volume:+.3f} res {shape} m={len(v)}/{len(f)} sp={len(droplets_data)} pose {np.round(pose[:3],3)} [{time.time()-c:.2f}s]',flush=True)
    return dict(p=v.astype('f'),f=f,halo=droplets_data,boat=pose)
def build(t,name=None,q=1.):
    z=wt(t,quality=q)
    if name is not None:
        path=SIM/name
        path.parent.mkdir(parents=True,exist_ok=True)
        tmp=path.with_suffix('.part')
        with tmp.open('wb') as f:np.savez(f,**z)
        os.replace(tmp,path)
    return z
if __name__=='__main__':
    args=sys.argv[1:]
    for item in args:
        t=float(item)
        build(t,f'checks/F{round(t*10000):05d}.npz')
