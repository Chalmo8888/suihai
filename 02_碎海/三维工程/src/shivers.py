"""Fracture the entire lathed shell, not a cloud of detached tiles.
A Voronoi network lives on an equal-meridian disk. Duplicate interior,
glazed outside and the barrel of the rim, seal their raw exposed edges.
The crack fronts start at the exact support point on the slate.
"""
from world import *
import scipy.spatial as sp
from scipy.spatial.transform import Rotation as Rot
import time
R,P=rigid(touchdown()[0])
HIT,STRIKE=touchdown()
TAB=np.linspace(0.,1.,60001)
ARC=profile(TAB,0)
ARC=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(ARC,axis=0),axis=1))]
ARC=ARC/ARC[-1]
def decode(st):
    radius=np.linalg.norm(st,axis=-1)
    v=np.interp(radius,ARC,TAB)
    u=.25+np.arctan2(st[...,1],st[...,0])/(2.*pi)
    return u,v
def on_disk(world):
    a=(world-P)@R
    v=profile(TAB)
    i=((v[:,0]-np.linalg.norm(a[:2]))**2+(v[:,1]-a[2])**2).argmin()
    return normal(a[:2])*ARC[i]
CP=on_disk(STRIKE)
def clip(poly,n,k):
    a=poly@n-k
    m=a<=0
    if m.all():return poly
    if not m.any():return []
    nxt=np.roll(m,-1)
    idx=np.flatnonzero(nxt!=m)
    q=np.roll(poly,-1,axis=0)
    ratio=a[idx]/(a[idx]-np.roll(a,-1)[idx])
    cross=poly[idx]+(q[idx]-poly[idx])*ratio[:,None]
    keep=np.arange(len(m))[m]
    key=np.concatenate([keep,idx+.5])
    return np.vstack([poly[m],cross])[np.argsort(key)]
def generate(n,seed,maxr=1.):
    rg=np.random.default_rng(seed)
    # Reserve several generous areas of the blue pine in the near side
    xy=[(.018,-.715),(-.32,-.795),(-.741,-.35),(-.1,-.278),(.446,-.718),(-.622,.114),(-.28,.36)]
    for i in range(2800):
        theta=rg.uniform(-pi,pi)
        r=np.sqrt(rg.uniform(.0,1.))
        d=vc((r*cos(theta),r*sin(theta)))
        if np.linalg.norm(d-CP)<.31:continue
        if np.linalg.norm(vc(xy)-d,axis=1).min()>.192:xy.append(d)
        if len(xy)>=n:break
    for i in range(60):
        r=rg.uniform(.075,.442)
        a=rg.uniform(-pi,pi)
        d=CP+vc([r*cos(a),r*sin(a)])
        if np.linalg.norm(d)<.995 and np.linalg.norm(vc(xy)-d,axis=1).min()>.044+.16*r:xy.append(d)
    for i in range(240):
        r=rg.uniform(.003,.194)
        a=rg.uniform(-pi,pi)
        d=CP+vc([r*cos(a),r*sin(a)])
        if np.linalg.norm(d)<.995 and np.linalg.norm(vc(xy)-d,axis=1).min()>.007+.23*r:xy.append(d)
    xy=vc(xy)
    tri=sp.Delaunay(xy)
    iv,vv=tri.vertex_neighbor_vertices
    th=np.arange(720)*pi/360.
    disk=np.stack([np.cos(th),np.sin(th)],axis=1)
    polys=[]
    for i,s in enumerate(xy):
        poly=disk.copy()
        for j in vv[iv[i]:iv[i+1]]:
            e=xy[j]
            poly=clip(poly,e-s,.5*((e@e)-(s@s)))
        mask=np.linalg.norm(np.roll(poly,-1,axis=0)-poly,axis=1)>1.e-8
        polys.append(poly[mask])
    return xy,polys
# non-affine warp shared by the two adjacent cut edges
def distort(xy):
    x,y=xy.T
    r=np.linalg.norm(xy,axis=-1)
    limit=np.clip((1.-r)*19.,0.,1.)[:,None]
    theta=x*3.86+y*6.32
    a1=xy*.0
    a1[:,0]+=.014*np.sin(x*13.78+y*6.7)+.0059*np.cos(y*25.7+x*19.4)+.0029*np.sin(62.2*y-x*55.)+.00084*np.cos(x*178.+y*232.)
    a1[:,1]+=.011*np.cos(y*18.72-x*9.5)+.0056*np.sin(y*22.3-x*25.8)+.0019*np.cos(85.*x+91.*y)+.00087*np.sin(y*219.-x*88.)
    return xy+a1*limit
def trim_points(s,poly,detail):
    # points along each edge use a canonical subdivision to keep neighboring
    # cells in register. Interior points cover the rim and the foot moulding.
    chunks=[];eps=1.e-7
    for a,b in zip(poly,np.roll(poly,-1,axis=0)):
        nn=int(max(1,np.ceil((np.linalg.norm(a-b)-1.e-8)/detail)))
        q=np.arange(nn,dtype=float)[:,None]/nn
        chunks.append(a+(b-a)*q)
    pts=np.vstack(chunks)
    c=len(pts)
    rr=np.linalg.norm(pts,axis=-1)
    lower=max(0.,(s@s)**.5-np.linalg.norm(pts-s,axis=1).max())
    upper=rr.max()
    # evaluate polar sample fans
    inside=[]
    pts2=poly
    edges=np.roll(pts2,-1,axis=0)-pts2
    normals=normal(np.stack([edges[:,1],-edges[:,0]],-1))
    dot=(pts2*normals).sum(1)
    RADIUS=np.arange(detail,1.,detail)
    foot=np.interp(np.linspace(3,14,37)/27.,TAB,ARC)
    radii=np.sort(np.r_[RADIUS[(RADIUS<foot.min()-.003)|(RADIUS>foot.max()+.003)],foot])
    for j,r in enumerate(radii[(radii>=lower-detail)&(radii<=upper+detail)]):
        n=max(6,round(2*pi*r/detail))
        a=(np.arange(n)+.5*(j%2))*2*pi/n
        q=r*np.stack([np.cos(a),np.sin(a)],axis=-1)
        q=q[(np.abs(q-s)<.58).all(axis=1)]
        q=q[np.all(q@normals.T<dot-min(.0034,detail*.28),axis=1)]
        if len(q)>0:inside.append(q)
    whole=np.vstack([pts,*inside])
    return whole,c
def part(s,poly,ii,detail=.012):
    pts,c=trim_points(s,poly,detail)
    tri=sp.Delaunay(pts).simplices
    a,b,d=[pts[tri[:,k]] for k in range(3)]
    det=(b[:,0]-a[:,0])*(d[:,1]-a[:,1])-(b[:,1]-a[:,1])*(d[:,0]-a[:,0])
    tri=tri[det>1e-11]
    n=len(pts)
    u,v=decode(distort(pts))
    out=thrown(u,v)
    ins=thrown(u,v,1)
    # unwrap across the rear angular seam for both faces
    u0=.25+atan2(s[1],s[0])/(2*pi)
    u+=np.round(u0-u)
    ids=np.arange(c)
    pieces=[out,ins]
    mats=[np.zeros(len(tri)*2,dtype=np.int16)]
    coords=[np.c_[u,out[:,2],np.zeros(n)],np.c_[u,ins[:,2],np.ones(n)]]
    visible=[tri[:,::-1],tri+n]
    # cracked walls, no duplicate shading island on the rolled rim
    stop=np.linalg.norm(pts[:c],axis=-1)>.999999
    defect=[]
    surface_id=0
    prev=ids.copy()
    tot=2*n
    for j in range(1,8):
        f=j/7.
        if j!=7:
            mid=.5*(out[:c]+ins[:c])
            lip=mid+(out[:c]-mid)*cos(pi*f)+vc([0.,0.,lipr])*sin(pi*f)
            p=out[:c]+(ins[:c]-out[:c])*f
            grain=np.sin(p[:,0]*872.+p[:,1]*1792.-p[:,2]*1541.+ii)
            noise=np.cos(p[:,0]*632.+p[:,1]*1284.+p[:,2]*321.+ii)
            p[:,0]+=.00064*grain;p[:,1]+=.00053*noise;p[:,2]+=.00058*noise*grain
            p[stop]=lip[stop]
            pieces.append(p);coords.append(np.c_[u[:c],p[:,2],np.full(c,float(f>.5))])
            this=ids+tot;tot+=c
        else:this=ids+n
        # Boundary CCW on external disk, initial outside faces down
        quad=np.stack([prev,np.roll(prev,-1),np.roll(this,-1),this],axis=-1)
        visible.extend([quad[:,[0,1,2]],quad[:,[2,3,0]]])
        side=(~(stop & np.roll(stop,-1))).astype(np.int16)
        mats+=[side,side]
        prev=this
    p=np.vstack(pieces)
    uv=np.vstack(coords)
    faces=np.vstack(visible)
    m=np.concatenate(mats)
    center=p[:2*n].mean(0)
    return p,faces,uv,m,center
def integrated(meshes):
    q=[];off=0;faces=[];mats=[];uvs=[];groups=[];centers=[];samples=[]
    for i,(p,f,uv,m,c) in enumerate(meshes):
        q.append(p);faces.append(f+off);off+=len(p)
        mats.append(m);uvs.append(uv);groups.append(len(p));centers.append(c)
        # deterministic convex support directions
        aa=np.arange(76,dtype=np.float64)
        z=(aa+.5)/38.-1
        d=xyz(np.sqrt(1.-z**2)*np.cos(aa*2.39996),np.sqrt(1.-z**2)*np.sin(aa*2.39996),z)
        pts=p[np.argmax(p@d.T,axis=0)]
        samples.append(pts-c)
    return dict(p=np.vstack(q).astype('f'),f=np.vstack(faces).astype('i'),mat=np.concatenate(mats),uv=np.vstack(uvs).astype('f'),count=np.array(groups),center=vc(centers),hull=vc(samples))
def bake(stuff):
    """Kick from a radial impulse, rigid spin, solve elastic contacts with slate;
    preserve the forward silhouette while clearing space for the fluid.
    """
    p,f,counts,centers,pts=[stuff[k] for k in ['p','f','count','center','hull']]
    N=len(centers);rng=np.random.default_rng(8859)
    init=centers@R.T+P
    V=init-STRIKE
    r=np.linalg.norm(V,axis=1,keepdims=True)
    length=np.max(np.linalg.norm(pts,axis=-1),axis=1,keepdims=True)
    small=1.-np.clip((length-.018)/.231,0.,1.)
    drift=normal(V+vc([.0001,0.,.014]))
    spread=(8.92+7.2*small)*rng.uniform(.62,1.31,(N,1))
    vel=drift*spread+rng.normal(0.,1.7,V.shape)
    vel[:,2]*=.75
    vel+=vc([.87,0.,-3.05])
    vel[:,2]+=rng.uniform(1.61,8.6,N)*np.exp(-r[:,0]*2.75)+rng.uniform(-1.,1.3,N)
    vel[0]=(-5.75,-6.2,2.7)
    vel[1]=(-7.75,-4.04,3.12)
    vel[2]=(-7.93,-.52,2.72)
    vel[4]=(5.25,-6.84,3.2)
    spin=(normal(rng.normal(size=(N,3)))+np.cross(drift,vc([0,0,1.]))*.53)*(rng.uniform(6.,23.,(N,1))*(1.+small*2.62))
    spin[0]=(-3.3,-4.5,-3.5);spin[1]=(7.41,-3.24,9.3);spin[2]=(-2.87,-4.68,6.39)
    # Information travels from point of impact up the bowl
    delay=r[:,0]*.0029
    dt=1./1600.
    position=init.copy();one=np.tile(R,(N,1,1))
    stepcount=362
    motion=[]
    for i in range(stepcount):
        t=dt*i
        motion.append(np.concatenate([one,position[:,:,None]],axis=2))
        if i==stepcount-1:break
        duration=np.clip(t+dt-delay,0.,dt)
        vel[:,2]-=gravity*duration
        position+=vel*duration[:,None]
        spin*=.99915
        one=Rot.from_rotvec(spin*duration[:,None]).as_matrix()@one
        # contact normal impulse about COM, first-order Coulomb friction
        q=pts@one.transpose(0,2,1)
        bot=q[np.arange(N),np.argmin(q[:,:,2],axis=1)]
        z=position[:,2]+bot[:,2]
        idx=(z<0)&(duration>0)
        if idx.any():
            position[idx,2]-=z[idx]
            velpt=vel[idx]+np.cross(spin[idx],bot[idx])
            inertia=np.maximum(.00003,(length[idx]*.485)**2)
            k=1.+np.sum(bot[idx,:2]**2,axis=1,keepdims=True)/inertia
            impulse=np.maximum(0.,-1.37*velpt[:,2:3])/k
            jump=vc([0.,0.,1.])*impulse
            jump[:,:2]-=normal(velpt[:,:2])*np.minimum(np.linalg.norm(velpt[:,:2],axis=1)[:,None]*.6,impulse*.38)
            vel[idx]+=jump
            spin[idx]+=.91*np.cross(bot[idx],jump)/inertia
            spin[idx]*=np.minimum(1.,125./np.maximum(np.linalg.norm(spin[idx],axis=1)[:,None],1.e-8))
            vel[idx,:2]*=.996
    return np.stack(motion).astype('f'),delay,dt
if __name__=='__main__':
    t=time.time()
    sites,pieces=generate(46,773)
    print('Contact',CP,'cells',len(sites))
    detail=.010
    allcells=[part(s,v,i,detail) for i,(s,v) in enumerate(zip(sites,pieces))]
    stuff=integrated(allcells)
    motion,delay,dt=bake(stuff)
    print('Duration',time.time()-t,'shapes',[(k,v.shape) for k,v in stuff.items()])
    print('count',len(allcells),'motion',motion.shape, np.max(np.linalg.norm(motion[-1,:,:,-1],axis=1)))
    np.savez(ART/'shards.npz',**stuff,motion=motion,dt=dt,delay=delay,impact=HIT,strike=STRIKE)
