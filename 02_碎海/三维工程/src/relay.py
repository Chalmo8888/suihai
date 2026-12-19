"""Transfer a macro shot through the glaze into the suspended pigment.
The optical axis and the flight of the ceramic are solved in object space.
The Cycles stage lights the start of the move, the volume stage ends it.
"""
from negative_space import *
from morning import dawn,dive
import json
ROOM_PLATES=TMP/'film'/'Relay'
COUNT=32
def stem(n):
    return ROOM_PLATES/f'R{n:04d}'
def weight(u):
    return 1.-step(.037,COUNT/DUR[23],u)
def seconds(n):
    return filmframe()[2]+.00131*(1.-np.exp(-(n+1.)/3.58))
def bind(n):
    O,T,t,D,lens=filmframe()
    R0,B0,_=shard(t,0)
    R,B,_=shard(seconds(n),0)
    a,_,b=np.linalg.svd(R@np.linalg.inv(R0))
    Q=a@b
    return Q@O,B+Q@(T-B0)
def remap(n):
    # Current moving coordinates of every real fragment in the frame
    # that co-moves with the blue pine. Rows are sent as a std430 buffer.
    O,T,t,D,lens=filmframe()
    A,C=bind(n)
    t1=seconds(n)
    data,dt,impact,centers=sharddata()
    def rigid_set(t):
        a=(t-impact)/dt
        i=min(len(data)-2,max(0,int(a)))
        return blend(data[i],data[i+1],a-i).astype(float)
    M0=rigid_set(t);M1=rigid_set(t1)
    change=M1[:,:,:3]@np.linalg.inv(M0[:,:,:3])
    R=A.T@change@O
    off=A.T@(change@(T-M0[:,:,3])[:,:,None]+(M1[:,:,3]-C)[:,:,None])
    out=np.concatenate((R,off*SCALE),2)
    out[0,:,:]=np.eye(3,4)
    return np.ascontiguousarray(out,dtype='f')
def physical(n):
    q=dawn(23,(n+.5)/DUR[23])
    dive(q,None)
    axis,_=camera(q.eye,q.target,q.lens/18.,q.roll)
    A,C=bind(n)
    eye=C+A@q.eye/SCALE
    rot=A@axis
    t=seconds(n)
    d=q.f/SCALE
    f=eye-rot[:,2]*d
    ap=blend(2.8088+.0223*(n+1.),q.lens*.0005*SCALE/q.ap,step(.0,.133,q.u))
    g=dict(t=t,eye=eye.tolist(),rot=rot.tolist(),focus=f.tolist(),lens=q.lens,ap=ap,n=n)
    return g
def test():
    # Screen-space proof on all original 3D vertices, including edges of the foreground chip.
    db=dict(np.load(ART/'shards.npz'))
    p,_,_,_,ix,_=negatives()
    for n in [0,3,11,19,26,31]:
        g=physical(n)
        q=dawn(23,(n+.5)/DUR[23]);dive(q,None)
        axis,_=camera(q.eye,q.target,q.lens/18.,q.roll)
        cur=np.array([np.c_[r,x] for r,x,_ in (shard(g['t'],j) for j in range(len(db['count'])))])
        pw=np.einsum('nij,nj->ni',cur[ix,:,:3],db['p']-db['center'][ix])+cur[ix,:,3]
        cam=(pw-g['eye'])@g['rot']*SCALE
        T=remap(n)
        pu=np.einsum('nij,nj->ni',T[ix,:,:3],p)+T[ix,:,3]
        gl=(pu-q.eye)@axis
        keep=(cam[:,2]<-1.)&(abs(cam[:,0])<-.29*cam[:,2])&(abs(cam[:,1])<-.15*cam[:,2])
        def pix(d):
            return d[keep,:2]/(-d[keep,2,None])*(3840*q.lens/36.)
        delta=np.abs(pix(cam)-pix(gl))
        print('Register',n,keep.sum(),'vertices, worst error',round(delta.max(),6),'px at 4K')
        assert delta.max()<.01
def prepare():
    from wet import build
    ROOM_PLATES.mkdir(parents=True,exist_ok=True)
    data=[physical(n) for n in range(COUNT)]
    (ROOM_PLATES/'camera.json').write_text(json.dumps(data,indent=1))
    for g in data:
        path=stem(g['n'])
        f=path.with_suffix('.npz')
        if f.exists() or path.with_suffix('.ready').exists():continue
        build(g['t'],f,.82)
        print('Surface',g['n'],f.stat().st_size,flush=True)
if __name__=='__main__':
    test()
    if '--test' not in sys.argv:prepare()
