"""Doubled paper folded from cut panels, hem, creases, loose fibres and water lenses."""
from world import *
from functools import lru_cache
def basis(v):
    ax=np.eye(3)[np.argmin(np.abs(v))]
    w=normal(np.cross(v,ax))
    return w,np.cross(v,w)
def normalize_rows(q):return normal(np.asarray(q))
def panels():
    out=[]
    for v,sgn,k in foldpattern():
        n=normal(np.cross(v[1]-v[0],v[2]-v[0]))
        if k==0 and sgn!=0 and sgn*n[1]<0:v=v[::-1]
        if k==1 and n[2]<0:v=v[::-1]
        if k==2 and sgn*n[1]<0:v=v[::-1]
        if sgn==0 and n[2]>0:v=v[::-1]
        n=normal(np.cross(v[1]-v[0],v[2]-v[0]))
        out.append((v,sgn,k,n))
    return out
def dome(rx=1.,ry=1.,rz=1.,u=16,v=10):
    th,ph=np.meshgrid(np.linspace(0.,2*pi,u+1),np.linspace(-pi*.5+.002,pi*.5-.002,v+1))
    n=xyz(np.cos(th)*np.cos(ph),np.sin(th)*np.cos(ph),np.sin(ph))
    f=lattice(th.shape)
    return n.reshape(-1,3),f
def boatmesh(full=1):
    rng=np.random.default_rng(440)
    rows=[];idx=[];count=0
    def emit(p,n,uv,typ,face):
        nonlocal count
        p=p.reshape(-1,3)
        n=np.broadcast_to(n,p.shape)
        if uv is None:uv=p[:,[0,2]]
        m=np.broadcast_to(typ,(len(p),1))
        rows.append(np.c_[p,n,uv,m])
        f=face
        if f.shape[-1]==4:f=face[:,[0,1,2,0,2,3]].reshape(-1,3)
        idx.append(f.astype('i')+count)
        count+=len(p)
    def edge(a,b,rad,typ=3,segments=5,rings=7):
        d=normal(b-a)
        U,V=basis(d)
        t=np.linspace(0.,1.,segments+1)[:,None,None]
        th=np.linspace(0.,2*pi,rings+1)[None,:,None]
        n=np.cos(th)*U+np.sin(th)*V
        n=np.broadcast_to(n,(segments+1,rings+1,3))
        p=a+t*(b-a)+n*rad
        emit(p,n.reshape(-1,3),None,typ,lattice(p.shape,-1))
    for panel,s,k,n in panels():
        a,b=basis(n)
        thickness=.00071 if k==0 else .00039
        V=panel
        # fine rolled cut edges
        for x,y in zip(V,np.roll(V,-1,axis=0)):
            edge(x,y,thickness*1.10,3,rings=6)
        for facing in [-1,1]:
            p=V+n*thickness*facing
            f=np.array([[0,i,i+1] for i in range(1,len(p)-1)])
            if facing<0:f=f[:,::-1]
            emit(p,n*facing,p[:,[0,2]],k,f)
    # visible geometric overlap of the folded prow (both sides)
    for s in (-1,1):
        z1=vc([-.32,0.,-.076]);z2=vc([.32,0.,-.076])
        p=vc([[-.35,0.,-.052],[-.196,.137*s,.095],[-.02,.147*s,.068],[-.099,.09*s,-.034]])
        q=vc([[.0,.155*s,.091],[.181,.135*s,.099],[.288,.031*s,-.052],[.096,.075*s,-.08]])
        # fine fold under the centre flap
        for d in ():
            n=normal(np.cross(d[1]-d[0],d[2]-d[0]))
            if n[1]*s<0:n*=-1
            emit(d,n,None,1,np.array([[0,1,2],[2,3,0]]))
    # small irregular bristles the rim catches in backlight
    if full:
        for panel,s,k,n in panels():
            if k==1 or not s:continue
            for x,y in zip(panel,np.roll(panel,-1,axis=0)):
                if min(x[2],y[2])<.037:continue
                for i in range(round(np.linalg.norm(y-x)*736)):
                    a=x+(y-x)*rng.uniform(0.,1.)+n*rng.normal()*.00029
                    l=rng.uniform(.00022,.00191)
                    d=rng.normal(size=3);d[2]=abs(d[2])+.25
                    b=a+l*normal(d)
                    edge(a,b,rng.uniform(.000012,.000068),4,1,3)
    ids=sum(len(f) for f in idx)
    # round beads adhering to exposed facets.
    if full:
        for panel,sgn,k,n in panels():
            if sgn==0:continue
            for tri in range(1,len(panel)-1):
                a,b,c=panel[0],panel[tri],panel[tri+1]
                area=np.linalg.norm(np.cross(b-a,c-a))*.5
                drops=int(area*(803. if k!=1 else 300.))
                d=normal(np.cross(b-a,c-a))
                if d[1]*sgn<0:d=-d
                u,v=basis(d)
                j=0
                for j in range(drops):
                    w=rng.dirichlet([1.17,1.41,1.02]);l=w@vc([a,b,c])
                    if l[2]<-.03 or (abs(l[0]-.315)<.037 and abs(l[2]-.071)<.075):continue
                    radius=.00054+.00495*rng.random()**5
                    x=rng.uniform(.83,1.08);y=rng.uniform(.97,1.26)
                    src,f=dome(u=12 if radius>.002 else 7,v=7 if radius>.002 else 4)
                    N=src@vc([u,v,d])
                    q=l+d*(.001+radius*.145)+(src*vc([x,y,.648]))@vc([u,v,d])*radius
                    emit(q,N,None,6,f)
        # scene-scale sliding bead placed independently by the vertex shader
        vN=normal(vc([.429,-.839,-.335]))
        u,v=basis(vN)
        for i in range(124):
            x=rng.uniform(.215,.429);z=rng.uniform(.008,.148)
            if z>.099+(x-.2)*.185 or abs(x-(.299+.23*z))<.021:continue
            y=(.429*(x-.319)-.335*(z+.077))/.839
            if y>=-.004:continue
            radius=.00028+.00231*rng.random()**4
            q,f=dome(u=18,v=12)
            p=vc([x,y,z])+vN*(.001+radius*.149)
            s=vc([.931,1.079,.71])
            emit(p+(q*s)@vc([u,v,vN])*radius,normal((q/s)@vc([u,v,vN])),None,6,f)
        vv,ff=dome(u=128,v=96)
        emit(vv,vv,None,7,ff)
    return np.vstack(rows).astype('f'),np.vstack(idx).astype('i'),ids
if __name__=='__main__':
    p,f,d=boatmesh()
    print(p.shape,f.shape,d)
    for v,s,k,n in panels():
        if s==-1 and k==0:print(v.round(3).tolist(),n.round(3))
