"""Free-surface water solver for the throw. GPU PBF constraints,
kinematic collision SDF of the vessel and slate, then offline reconstruction.
All calibrations in units of the physical bowl radius, never playback seconds.
"""
from world import *
import moderngl as gl
from scipy.spatial import cKDTree
import time, argparse
from pace import pace,temp
def sdf_inner():
    q=profile(np.linspace(.0001,1,16384),1)
    n=normal(np.diff(q,axis=0))[:,::-1]*vc([1.,-1.])
    n=np.vstack([n,n[-1]])
    grid=np.arange(768,dtype='f')
    coords=np.stack(np.meshgrid((grid+.5)*(1.42/768),(grid+.5)*(1.42/768)-.219),-1)
    d,idx=cKDTree(q).query(coords,workers=5)
    norm=n[idx];delta=coords-q[idx]
    f=np.sum(delta*norm,axis=-1)
    sgn=np.sign(f)
    # Blend to a rounded rim SDF, keep inside initially and let overflow escape
    return np.ascontiguousarray(np.concatenate((norm,f[...,None],d[...,None]),-1).astype('f'))
def pool(dx,depth=.703):
    r=np.arange(-.966,.967,dx)
    pts=[]
    rr=np.arange(.155,depth+.131,dx)
    x,y=np.meshgrid(r,r)
    for i,z in enumerate(rr):
        # jittered strata, crest behind the hero
        h=depth+.049*np.sin(6*x-5*y)+.021*np.cos(11*x+9*y)+.013*np.cos(17*x-14*y)+.009*np.cos(25*x+31*y)+.057*x
        rad=np.interp(z,*profile(np.linspace(0.,1.,512),1)[:,::-1].T)
        m=(z<h)&(x*x+y*y<(rad-dx*.46)**2)
        pts.append(xyz(x[m],y[m],z))
    p=np.vstack(pts)
    rng=np.random.default_rng(57)
    p+=rng.normal(0.,dx*.019,p.shape)
    return p
def init(dx,t0,dep):
    q=pool(dx,dep)
    T,p=rigid(t0)
    # swell from the high seas and stir imparted by the spin of the bowl
    x,y,z=q.T
    v=xyz(.63+1.66*y+.17*z+.36*np.sin(6*y),-1.65*x+.14*np.cos(7*x),.33*np.cos(6*x-5*y)*z)
    order=np.lexsort((q[:,1],np.floor(q[:,0]/(.095)),np.floor(q[:,2]/.095)))
    a=np.zeros((len(q),8),dtype='f');a[:,:3]=q[order]@T.T+p
    a[:,4:7]=v[order]
    return a
def make(ctx,stage):
    shader="#version 450\n#define PHASE "+str(stage)+"\n"+(SRC/'pool.comp').read_text(encoding='utf8')
    return ctx.compute_shader(shader)
def run(tag,dx=.023,dt=.0015,niter=3,t0=-.31,t1=.54,every=1,depth=.703):
    dest=SIM/tag
    dest.mkdir(exist_ok=True)
    orig=init(dx,t0,depth)
    N=len(orig)
    ctx=gl.create_standalone_context(require=450)
    buf=[]
    HS=1<<22
    G=(N+127)//128
    impact,x=touchdown()
    print(ctx.info['GL_RENDERER'],tag,N,'dx',dx,'dt',dt,'impact',impact,flush=True)
    def ss(idx,sz=None,dat=None):
        obj=ctx.buffer(reserve=sz) if dat is None else ctx.buffer(dat)
        buf.append(obj);obj.bind_to_storage_buffer(idx)
        return obj
    p=ss(0,dat=orig)
    predicted=ss(1,16*N)
    tmp=ss(2,16*N)
    heads=ss(3,4*HS)
    links=ss(4,4*N)
    corr=ss(5,16*N)
    out=ss(6,16*N)
    prof=sdf_inner()
    surface=ctx.texture((768,768),4,prof,dtype='f4')
    surface.repeat_x=False;surface.repeat_y=False
    surface.use(0)
    stages=[make(ctx,i) for i in range(7)]
    def push(k,val):
        for sh in stages:
            if k in sh:sh[k].value=val
    for k,v in dict(N=N,invDx=1./dx,dx=dx,dt=dt,mask=HS-1,sdfTex=0,hit=impact).items():push(k,v)
    tsteps=np.arange(round(t0/dt),round(t1/dt)+1)
    info=dict(dx=dx,dt=dt,count=N,start=int(tsteps[0]),end=int(tsteps[-1]),every=every,hit=impact,dep=depth)
    import json
    (dest/'splash.json').write_text(json.dumps(info))
    start=time.time()
    for j,tick in enumerate(tsteps):
        t=dt*tick
        # collision geometry lets go progressively at the start of fragmentation
        T,loc=rigid(min(t,impact))
        push('time',t);push('rc',tuple(loc))
        push('T',tuple(T.T.flatten()))
        def stage(i):
            stages[i].run(G)
            ctx.memory_barrier()
        steps=1 if t<.336 else 3 if t<.383 else 2
        push('dt',dt/steps)
        for sub in range(steps):
            push('time',t+dt*((sub+1)/steps-1))
            stage(0)
            for i in range(niter):
                heads.clear(chunk=b'\xff\xff\xff\xff')
                stage(1)
                stage(2)
                stage(3)
                stage(6)
            stage(4)
            stage(5)
            pace()
        if j%every==0 or j==len(tsteps)-1:
            snap=np.frombuffer(out.read(),dtype='f').reshape(-1,4)
            # quantize at 1/8192, calibrated relative to the mass center
            offset=np.round(np.median(snap[::13,:3],axis=0)*4)/4
            q=np.clip(np.round((snap[:,:3]-offset)*6144),-32767,32767).astype('<i2')
            with open(dest/f'{tick:05d}.raw','wb') as fh:
                offset.astype('<f4').tofile(fh);q.tofile(fh)
            if j%25==0 or j==len(tsteps)-1:
                v=np.nanpercentile(snap[:,3],[0,50,99,100])
                print(f'{j:03d} {t:+.4f} /{time.time()-start:6.2f}s',np.round(snap[:,:3].min(0),2),np.round(snap[:,:3].max(0),2),'v',np.round(v,2),'T',temp(),flush=True)
    ctx.release()
def read(tag,tick):
    fn=SIM/tag/f'{tick:05d}.raw'
    with fn.open('rb') as f:
        off=np.fromfile(f,dtype='<f4',count=3)
        pts=np.fromfile(f,dtype='<i2').reshape(-1,3).astype('f')/6144.
        return pts+off
def samples(tag,t,cubic=False):
    import json
    info=json.loads((SIM/tag/'splash.json').read_text())
    start,end,every=info['start'],info['end'],info['every']
    f=(t/info['dt']-start)/every
    i=int(np.floor(f));s=f-i
    def get(k):
        return read(tag,max(start,min(end,start+every*k)))
    a,b=get(i),get(i+1)
    if not cubic:return a+(b-a)*s
    l,r=get(i-1),get(i+2)
    return a+.5*s*(b-l+s*(2*l-5*a+4*b-r+s*(3*(a-b)+r-l)))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('tag')
    parser.add_argument('--dx',type=float,default=.023)
    parser.add_argument('--dt',type=float,default=.0015)
    parser.add_argument('--niter',type=int,default=3)
    parser.add_argument('--t0',type=float,default=-.31)
    parser.add_argument('--t1',type=float,default=.54)
    parser.add_argument('--every',type=int,default=1)
    parser.add_argument('--depth',type=float,default=.703)
    run(**vars(parser.parse_args()))
