"""A windswept Chinese pine in four levels of detail. Every visible pad grows
from a branch. The close form includes taper, cambium roll, root flares and
clusters of individual needle sprays; no cards or cutout pictures.
"""
from terrain import *
MAIN=[
 [0.,.0,-.079,.094],[.051,.0,.064,.073],[.143,-.009,.184,.069],[.171,.021,.267,.062],
 [.144,.0,.336,.056],[.096,-.013,.392,.051],[.049,-.013,.464,.047],[-.063,.014,.504,.04],
 [-.123,.045,.546,.033],[-.155,.054,.617,.029],[-.141,.072,.662,.026],[-.18,.066,.707,.024],
 [-.143,.069,.756,.022],[-.17,.039,.837,.019],[-.106,.011,.876,.016],[-.126,.006,.939,.012],
 [-.086,.033,.964,.007],[-.127,.041,.999,.0036]]
ARM=[
 [.057,-.011,.436,.042],[-.047,-.056,.471,.038],[-.139,-.038,.457,.032],[-.218,-.019,.504,.029],
 [-.289,-.036,.489,.026],[-.363,-.079,.506,.024],[-.432,-.08,.467,.021],[-.528,-.059,.453,.019],
 [-.661,-.018,.482,.017],[-.731,-.023,.477,.017],[-.789,-.043,.499,.014],[-.861,-.068,.473,.012],
 [-.989,.021,.412,.01],[-1.084,.013,.439,.007],[-1.176,.014,.433,.004]]
# Origin, tip, horizontal radius, depth, pad height
LAYERS=[
 (0,16,(-.141,.0,1.02),.282,.184,.117),
 (0,14,(.11,.067,.929),.248,.182,.093),
 (0,14,(-.359,-.03,.96),.314,.164,.091),
 (0,13,(-.327,.24,.886),.187,.151,.096),
 (0,11,(-.052,-.18,.883),.219,.221,.089),
 (0,11,(.247,.008,.851),.188,.114,.079),
 (0,10,(-.61,.059,.825),.316,.189,.089),
 (0,10,(-.399,-.11,.853),.251,.117,.092),
 (0,9,(-.302,.03,.752),.177,.123,.082),
 (0,9,(.081,.017,.744),.172,.143,.081),
 (0,8,(.177,-.077,.611),.157,.109,.08),
 (0,6,(.361,.081,.503),.208,.146,.077),
 (0,5,(-.091,.244,.593),.154,.123,.059),
 (0,4,(.027,-.157,.339),.171,.128,.078),
 (0,3,(-.224,-.111,.231),.178,.159,.083),
 (1,6,(-.533,-.033,.653),.287,.183,.082),
 (1,7,(-.719,-.106,.596),.219,.171,.079),
 (1,9,(-.878,.027,.566),.238,.131,.081),
 (1,10,(-1.02,.044,.502),.189,.142,.066),
 (1,12,(-1.129,-.012,.437),.174,.124,.069),
 (1,13,(-1.245,.05,.421),.132,.104,.053),
 (1,8,(-.926,-.166,.368),.142,.104,.057),
 (1,9,(-.668,.189,.414),.148,.132,.061),
 (1,3,(-.285,-.202,.541),.111,.094,.052),
]
def cylinder(data,path,rng,lod,rough=1.,wood=1):
    # Hermite trunk with a planar frame transported along its centreline
    prof=vc(path)
    extra=[1,2,3,8 if wood and np.max(prof[:,3])>.03 else 5][lod]
    nr=([5,7,11,17] if wood else [3,4,6,7])[lod]
    if wood and np.max(prof[:,3])>.049:nr=[6,13,23,55][lod]
    seq=hermite(np.linspace(0.,1.,(len(prof)-1)*extra+1),prof)
    a=seq[:,:3];r=np.maximum(.00032,seq[:,3])
    d=normal(np.gradient(a,axis=0))
    direction=np.eye(3)[np.argmin(np.abs(d.mean(0)))]
    frames=[]
    for n in d:
        direction=normal(direction-n*np.dot(n,direction))
        frames.append(direction)
    u=vc(frames);v=np.cross(d,u)
    l=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(a,axis=0),axis=1))]
    s=np.linspace(0.,2.*pi,nr+1)[None,:]
    psi=s+(.348*np.sin(3.*l)+l*.417)[:,None]
    outward=np.cos(psi)[...,None]*u[:,None]+np.sin(psi)[...,None]*v[:,None]
    radius=r[:,None]*(1.+rough*(.091*np.sin(s*5.+7.2*l[:,None])+.066*np.cos(3.*s-3.1*l[:,None])+.04*np.sin(11.*s+3.8*l[:,None])))
    radius*=1.+rough*rng.uniform(-.048,.048,radius.shape)
    if nr>20:
        grooved=.883*fb(outward*3.033+a[:,None]*9.163)+.611*fb(outward*7.11+a[:,None]*15.11)
        radius*=np.clip(1.+.074*grooved,.713,1.319)
    radius[:,-1]=radius[:,0]
    p=a[:,None]+outward*radius[...,None]
    n=norm_grid(p,True)
    uv=np.stack(np.broadcast_arrays(s/(pi*2.),l[:,None]/max(.086,r.max()*5.81)),-1)
    ao=np.clip(.851+.127*np.sin(3.*s+1.671*l[:,None])+(.139*np.sin(8.*s-2.*l[:,None]))+.19*a[:,2,None],.56,1.267)
    wind=np.clip(a[:,2]-.031,0,1.)**1.26*.0079
    data.push(p,n,uv,BARK,ao,wind[:,None])
def woodsprays(data,starts,tips,r,rng):
    dr=normal(tips-starts)
    a=np.broadcast_to(vc([0.,-1.,.32]),dr.shape)
    t=normal(np.cross(dr,a))
    v=normal(np.cross(t,dr))
    u=np.linspace(.0,pi*2,4)[:-1]
    n=np.cos(u)[None,:,None]*t[:,None,:]+np.sin(u)[None,:,None]*v[:,None,:]
    base=starts[:,None]+n*r[...,None,None]
    end=tips[:,None]+n*(.34*r[...,None,None])
    trunk=np.concatenate([base,end],1)
    n=np.concatenate([n,n],1)
    f=np.array([[0,1,3],[1,4,3],[1,2,4],[2,5,4],[2,0,5],[0,3,5]],dtype='i')
    f=(f[None]+np.arange(len(base),dtype='i')[:,None,None]*6).reshape(-1,3)
    uv=trunk[...,:2]*11.57
    data.push(trunk,n,uv,BARK,.813,.0068*np.maximum(0.,trunk[...,2]-.03)**1.26,faces=f)
def foliage(data,pads,lod,rng):
    origins,radii=[],[]
    for (p,w,d,h) in pads:
        n=max(3,int([8,14,24,34][lod]*(w/.25)**.68))
        a=(np.arange(n)+.56)*2.39996+rng.uniform(-.31,.31,n)
        r=np.sqrt(np.linspace(.02,.916,n))*rng.uniform(.76,1.137,n)
        z=.281-.537*r**1.48+rng.normal(0.,.114,n)
        q=p+xyz(w*np.cos(a)*r,d*np.sin(a)*r,h*z)
        sz=rng.uniform(.73,1.213,n)*(.949-.24*r)
        m=1./np.sqrt(n)
        radius=xyz(w*1.81*m*sz,d*1.731*m*sz,h*.453*sz)
        origins.append(q);radii.append(radius)
    centers=np.concatenate(origins)
    radii=np.concatenate(radii)
    N=len(centers)
    # Connect each crown to its own secondary branch
    if lod>=1:
        starts=np.concatenate([np.tile((q[0]+vc([0.,0.,-.043]))[None],(len(q),1)) for q in origins])
        woodsprays(data,starts,centers,radii[:,0]*.037,rng)
    # Dense, cut-edged foliage pads under the individual sprays
    u,v=np.meshgrid(np.linspace(0,pi*2,[6,7,9,10][lod]),np.linspace(-1.527,1.531,[3,4,6,7][lod]))
    unit=xyz(np.cos(u)*np.cos(v),np.sin(u)*np.cos(v),np.sin(v)).reshape(-1,3)
    dots=rng.uniform(.66,1.21,(N,len(unit),1))
    p=centers[:,None]+radii[:,None]*unit[None]*dots*(.827 if lod>1 else .961)
    n=normal((unit[None]/radii[:,None])*dots+6.2*rng.normal(size=p.shape))
    f=triangles(lattice(u.shape))
    f=(f[None]+np.arange(N)[:,None,None]*len(unit)).reshape(-1,3)
    mask=np.broadcast_to(rng.random((N,1)),p.shape[:2])
    shade=rng.uniform(.21,.94,p.shape[:2])
    wind=.0068*np.maximum(0.,p[...,2]-.03)**1.26+.0026
    uv=np.stack([mask,shade],-1)
    data.push(p,n,uv,NEEDLE,(.738+.278*n[...,2])*(.625+.414*shade),wind,faces=f)
    if lod==0:return
    # Small conifer shoots, oriented upward and outward. Each carries a fan
    # of geometric needles with bright tips; the outline stays airy close up.
    count=[0,3,11,23][lod]
    rays=[0,5,11,22][lod]
    ci=np.repeat(np.arange(N),count)
    d=normal(rng.normal(size=(len(ci),3)))
    d[:,2]=np.clip(d[:,2]+.233,-.823,1.)
    q=centers[ci]+d*radii[ci]*rng.uniform(.48,.961,(len(ci),1))
    n=normal(d+vc([.0,.0,.394]))
    ls=np.cbrt(np.prod(radii[ci],axis=1))*rng.uniform(.47,1.123,len(ci))
    uv1=rng.random(len(ci))
    origin=np.repeat(q,rays,axis=0)
    tgt=np.repeat(n,rays,axis=0)
    k=rng.normal(size=tgt.shape)
    k=normal(k+tgt*1.29+vc([0.,0.,.671]))
    scale=np.repeat(ls,rays)*rng.uniform(.61,1.193,len(k))
    span=normal(np.cross(k,rng.normal(size=k.shape)))*scale[:,None]*[0,.206,.119,.061][lod]
    tl=origin+k*scale[:,None]
    blade=np.stack([origin-span,origin+span,tl],1)
    sd=rng.uniform(.219,.965,len(blade))
    uv=np.stack([np.repeat(uv1,rays),sd],-1)
    h=np.clip(.791+.31*k[:,2],.424,1.3)
    wind=.0068*np.maximum(0.,origin[:,2]-.03)**1.26
    data.push(blade,normal(k+tgt*.697)[:,None],uv[:,None],NEEDLE,h[:,None]*vc([.461,.476,1.29]),wind[:,None]+vc([.002,.002,.0062]),faces=np.arange(len(blade)*3,dtype='i').reshape(-1,3))
def pine_mesh(lod=2,seed=0):
    data=Data()
    rng=np.random.default_rng(4433+seed)
    main=vc(MAIN);arm=vc(ARM)
    if seed:
        main[:,0]+=.052*np.sin(main[:,2]*9.+seed)*main[:,2]
        arm[:,2]+=.091*np.sin(arm[:,0]*4.+seed)*np.minimum(1.,np.abs(arm[:,0]))
    for p in [main,arm]:cylinder(data,p,rng,lod)
    if lod>=1:
        for j in range(10):
            angle=j*2.399+rng.uniform(-.314,.314)
            x,y=cos(angle),sin(angle)
            scale=rng.uniform(.663,1.013)
            root=[[.036,.0,.106,.033],[x*.061,y*.061,.043,.032],[x*.121,y*.118,.011+.033*x,.019],[x*.159+.013,y*.132,-.074+.052*x,.012],[x*.166+.023,y*.157,-.143+.051*x,.0017]]
            cylinder(data,vc(root)*scale,rng,lod,wood=0)
    pads=[]
    startlist=[];tiplist=[];radlist=[]
    for j,(b,k,c,w,d,h) in enumerate(LAYERS):
        if lod==0 and j in (3,4,7,8,9,12,13,22,23):continue
        if seed and j>4 and ((j+seed*3)%13==0):continue
        origin=(main,arm)[b][k,:3]
        tip=vc(c)
        if seed:tip+=.067*vc((cos(seed+j*1.44),.75*sin(seed+j*1.069),sin(seed+j*.749)))
        pads.append((tip,w,d,h))
        goal=tip-vec3(0.,0.,h*.33)
        length=np.linalg.norm(goal-origin)
        r=min(.018,.005+.024*length)
        t=np.linspace(.0,1.,6)
        path=origin+(goal-origin)*t[:,None]
        path[:,2]-=.177*length*np.sin(t*pi)
        path[1:-1]+=rng.normal(size=(4,3))*(.025*length+.006)
        cylinder(data,np.c_[path,r*(1.-.771*t)],rng,max(lod-1,0),rough=.764,wood=0)
        if lod>=1:
            for i in range(6):
                a=i*2.399
                end=tip+vec3(.73*w*cos(a),.714*d*sin(a),0.)
                startlist.append(path[4]);tiplist.append(end);radlist.append(.003)
    if startlist:woodsprays(data,vc(startlist),vc(tiplist),vc(radlist),rng)
    foliage(data,pads,lod,rng)
    return data.data()
@lru_cache(None)
def prototype(lod,seed):
    return pine_mesh(lod,seed)
def plant(data,point,size,lod=1,twist=0.,lean=0.,stretch=1.,flip=1,seed=0):
    v,f=prototype(lod,seed)
    p=v.copy()
    T=rz(twist)@ry(lean)@np.diag([flip*stretch,1.,1.])
    p[:,:3]=p[:,:3]@(T.T*size)+point
    p[:,3:6]=normal(p[:,3:6]@np.linalg.inv(T))
    p[:,10]*=size
    data.add(p,f if flip>0 else f[:,::-1])
if __name__=='__main__':
    for i in range(4):
        t=time.time()
        v,f=prototype(i,0)
        print(i,len(v),len(f),np.isfinite(v).all(),round(time.time()-t,2))
