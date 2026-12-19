"""Broken glaze and eroded granite. X is screen-right, +Y depth, Z height.
Baked geometry is shared by the reflection, shadow and main cameras.
"""
from world import *
from functools import lru_cache
from scipy.interpolate import PchipInterpolator
from scipy import ndimage as ndi
import time
ROCK=0;GLAZE=1;BISQUE=2;BARK=3;NEEDLE=4;MOSS=5;NICK=6;CORAL=7
@lru_cache(None)
def lattice3d():
    r=np.random.default_rng(71437)
    return ndi.gaussian_filter(r.normal(size=(80,80,80)).astype('f'),.849,mode='wrap')*5.177
def fb(p,order=1):
    pts=np.asarray(p,dtype='f')
    return ndi.map_coordinates(lattice3d(),np.moveaxis(pts,-1,0),order=order,mode='grid-wrap')
def norm_grid(p,cylinder=False,sign=1.):
    y,x=np.gradient(p,axis=(0,1))
    if cylinder:
        x[:,-1]=x[:,0]=(p[:,1]-p[:,-2])*.5
    n=normal(np.cross(x,y))*sign
    return n
def triangles(f):
    return np.ascontiguousarray(f[:,[0,1,2,0,2,3]].reshape(-1,3) if f.shape[1]==4 else f,dtype='i')
class Data:
    def __init__(self):
        self.chunks=[];self.faces=[];self.total=0
    def push(self,p,n,uv,k,ao=1.,wind=0.,faces=None):
        grid=p.shape[:-1]
        a=np.empty((int(np.prod(grid)),11),'f')
        a[:,:3]=p.reshape(-1,3)
        a[:,3:6]=np.broadcast_to(n,p.shape).reshape(-1,3)
        a[:,6:8]=np.broadcast_to(uv,grid+(2,)).reshape(-1,2)
        for i,value in enumerate([k,ao,wind]):
            a[:,8+i]=np.broadcast_to(value,grid).ravel()
        self.chunks.append(a)
        self.faces.append(triangles(lattice(grid) if faces is None else faces)+self.total)
        self.total+=len(a)
    def add(self,v,f):
        self.chunks.append(v)
        self.faces.append(f+self.total)
        self.total+=len(v)
    def data(self):
        return np.ascontiguousarray(np.concatenate(self.chunks),'f'),np.ascontiguousarray(np.concatenate(self.faces),'i')
    def info(self):return self.total,sum(len(f) for f in self.faces)
# Outer contours are expressed as a broken profile, never a billboard.
SHAPES=[
 [(0,.091,.932),(.114,.0,.976),(.149,.029,.931),(.204,.051,.824),(.314,.047,.743),(.363,.004,.626),(.479,.041,.584),(.536,.053,.613),(.575,.082,.602),(.642,.098,.671),(.738,.145,.667),(.837,.251,.742),(.879,.392,.78),(.923,.587,.797),(.974,.751,.809),(1.,.826,.835)],
 [(0.,.017,.871),(.14,.079,.964),(.242,.092,.897),(.399,.177,.83),(.521,.311,.785),(.672,.427,.731),(.743,.467,.666),(.83,.441,.704),(.939,.414,.6),(1.,.409,.416)],
 [(0.,.114,.928),(.133,.064,.932),(.274,.073,.851),(.353,.1,.754),(.469,.269,.692),(.627,.29,.611),(.694,.377,.574),(.775,.349,.596),(.872,.292,.516),(.95,.267,.376),(1.,.271,.279)],
 [(0.,-.014,1.12),(.187,.07,.926),(.289,.118,.871),(.41,.243,.852),(.541,.392,.859),(.68,.541,.884),(.797,.612,.94),(.899,.733,.983),(.946,.828,1.),(1.,.967,.98)],
 [(0.,.053,1.),(.149,.09,.884),(.227,.179,.819),(.391,.19,.748),(.478,.157,.663),(.558,.186,.576),(.673,.19,.541),(.752,.204,.42),(.853,.181,.327),(.954,.096,.174),(1.,.069,.074)]]
def kiln_piece(data,center,w,h,shape=0,angle=0.,bend=.22,lean=.0,pitch=.0,flip=1,ink=0,seed=0,lod=1,thick=.087):
    rng=np.random.default_rng(seed)
    rngv=rng.uniform(0,60,3)
    path=np.array(SHAPES[shape])
    frame=rz(angle)@rx(pitch)@ry(lean)
    seg=[30,79,163,270][lod]
    cro=[14,34,74,116][lod]
    X=np.linspace(0.,1.,cro)
    Z=np.linspace(0.,1.,seg)
    grid=np.stack(np.meshgrid(X,Z),-1)
    t=grid[...,1]
    base=vc(center)
    profile=PchipInterpolator(path[:,0],path[:,1:3],extrapolate=True)
    def offset(q,lateral):
        s=q[...,1]
        u=q[...,0]
        left,right=np.moveaxis(profile(s),-1,0)
        r=xyz(u,s,0.)
        g=fb(r*vec3(4.9,13.7,0.)+rngv)+.61*fb(r*vec3(5.,42.1,0.)+rngv+13.)+.347*fb(r*vec3(8.,113.,0.)+rngv)
        n0=fb(r*vec3(2.04,3.1,.0)+rngv+31.8)
        x=left+(right-left)*u
        # Jagged fracture profile is rounded over only the last millimetres
        dev=(.016*g+.024*n0+.0141*np.sin(22.*s+seed))*np.clip((1.-s)*9.8,.0,1.)
        x+=dev*np.clip(np.maximum(.07,np.abs(u-.5)*2.),0.,1.)**1.6
        x=.5+flip*(x-.5)
        z=(s-.0982)*1.109
        xc=x-.503
        y=bend*(xc*xc*1.694+.066*xc-.11)+.114*(.766-z)**2-.073*z
        y+=.0037*fb(r*5.23+rngv+.81)
        # The unglazed fracture has non-uniform thickness
        y+=lateral*thick*(1.22-.472*z+.21*np.cos(5.84*x+1.238*z))
        return xyz(w*xc,w*y,h*z)@frame.T+base,x,z
    fr,x,z=offset(grid,0.)
    bk,xb,zb=offset(grid,1.)
    if seed==60221:uv=np.stack([.328+.763*x,-.037+1.312*z],axis=-1)
    elif ink==0:uv=np.stack([.409+.513*x,.072+.976*z],axis=-1)
    elif ink==1:uv=np.stack([.072+.392*x,.023+.953*z],axis=-1)
    elif ink==2:uv=np.stack([.347*x+.637,.133+.843*z],axis=-1)
    elif ink==3:uv=np.stack([.284+.536*x,.023+.923*z],axis=-1)
    else:uv=np.stack([.043+.516*x,.145+.862*z],axis=-1)
    wet=np.clip(.737+z*1.147,.71,1.)
    front_n=norm_grid(fr,sign=flip)
    back_n=norm_grid(bk,sign=-flip)
    data.push(fr,front_n,uv,GLAZE,wet,faces=lattice(fr.shape,flip))
    alt=np.stack([.317-.291*xb,.017+.914*zb],axis=-1)
    data.push(bk,back_n,alt,GLAZE,wet*.856,faces=lattice(bk.shape,-flip))
    endpoint=fr[-1].mean(0)
    def rim(p):
        return np.concatenate([p[0],p[1:,-1],p[-1,-2::-1],p[-2::-1,0],p[:1,0]])
    a=rim(fr)
    b=rim(bk)
    endn=(8 if lod<=1 else 13)
    f=np.linspace(-pi*.5,pi*.5,endn)
    f=.5+.5*np.sin(f)
    c=vc([0.,1.,0.])@frame.T
    m=a[None]+(b-a)[None]*f[:,None,None]
    n=norm_grid(m,True,-flip)
    s=fb(m/max(w,.1)*68.9+rngv)
    g=fb(m/max(w,.1)*206.7+rngv+.792)
    n2=(s+.73*g)
    v=np.minimum(1.,np.sin(f*pi)**.283*1.23)
    m+=n*((n2*.00181+.00274)*v[:,None]*w)[...,None]
    n=norm_grid(m,True,-flip)
    v=np.stack(np.meshgrid(np.linspace(0.,1.,len(a)),f),-1)
    ao=np.clip(.863+.127*s+.071*g,.607,1.13)
    data.push(m,n,v,BISQUE,ao,faces=lattice(m.shape,-flip))
    def anchor(z,x=.59):
        r,_,_=offset(np.array([[x,z],[x,z+.00001]]),.41)
        return r[0]
    return endpoint,anchor
def vec3(a,b,c):return vc([a,b,c])
def crag(data,center,w,h,seed,aspect=.841,lod=1,erode=1.,steep=0.,forest=.48,angle=None,bias=None):
    """Fissured, sloping crags modelled around a leaning spine."""
    rng=np.random.default_rng(seed)
    n,m=([16,32,58,95][lod],[17,39,84,128][lod])
    qt=rng.uniform(0.,pi*2) if angle is None else angle
    shift=rng.uniform(1.,64.,3)
    phase=rng.uniform(.0,6.28,12)
    a0=rng.uniform(-.062,.063)
    bend=rng.uniform(-.47,.47,2)
    if bias is not None:bend=vc(bias)
    th,r=np.meshgrid(np.linspace(0.,2*pi,m),np.linspace(.0,1.,n))
    u=np.cos(th);v=np.sin(th)
    k=rng.uniform(.661,.91)
    u=np.sign(u)*np.abs(u)**k;v=np.sign(v)*np.abs(v)**k
    t=1.-np.maximum(0.,(1.-r))**1.367
    t=np.where(r>.899,.951+((r-.899)/.101)*.049,t)
    zz=(t-.111)*1.12
    q=xyz(u,v,zz)
    # Tapered shoulders, strong vertical striation, broken caps
    a=fb(q*vec3(1.891,1.81,1.031)+shift)
    b=fb(q*vec3(5.64,4.79,2.336)+shift-3.653)
    c=fb(q*vec3(10.46,11.73,3.727)+shift)
    d=fb(q*vec3(23.1,26.1,10.8)+shift+3.942)
    e=fb(q*vec3(3.34,3.51,18.7)+shift-8.31)
    f=(.51+.48*np.sin(6.*th+.8*zz+phase[7])+.151*np.cos(8.*th+phase[0]+t*2.))
    tooth=1.-np.abs(np.sin(7.*th+.891*a+phase[8]+3.1*np.sin(t*1.73+phase[11])))
    r0=rng.uniform(.52,1.062)
    base=(1.-np.minimum(1.,t)**(1.43+steep*.953))**(.487-.074*steep)
    base*=1.-(r0-.274*steep)*.62*np.minimum(.92,t)**.59+.196*np.exp(-5.9*t)
    base*=1.+.157*np.sin(3.*th+phase[3])+.123*np.sin(5.*th+.61*zz+phase[2])+.069*np.sin(8.*th+phase[1])
    ripple=.157*a+.161*b+.086*c+.047*d+.042*e-.102*tooth
    radius=base*np.clip(1.+ripple*erode,.321,1.564)
    p=xyz(u*radius*.52,v*radius*.5*aspect,zz)
    lb=t*(1.-t)
    p[...,0]+=bend[0]*(t-.36)*.821+.079*np.sin(t*4.07+phase[3])+.083*lb*a
    p[...,1]+=bend[1]*(t-.41)*.91+.061*np.cos(t*3.89+phase[8])
    p[...,2]+=(.062*a+.043*b+.016*c+.029*e)*np.minimum(1.,base*1.96)*erode
    # Rolled cap, one shared vertex position for the summit
    p[-1]=p[-1].mean(axis=0)
    p*=vec3(w,w,h)
    if w>2.11:
        # Fractured shoulders, tilted strata and angular aretes
        shape0=p.copy()
        layer=fb(shape0*vec3(1.12,1.146,.463)+shift*.26)
        stripe=fb(shape0*vec3(3.661,3.83,.327)+shift*.97)
        crease=fb(shape0*vec3(.221,.238,2.41)+shift*.34)
        stratum=fb(shape0*vec3(.446,.476,.294)+shift*.83)
        top=np.minimum(1.,(1.-r)*24.)
        small=np.clip(.023*w,.049,.71)*top
        p[...,0]+=small*(.88*stripe+.47*layer+.741*stratum)
        p[...,1]+=small*(.743*crease+.51*stripe+.47*layer)
        p[...,2]+=small*(.76*layer+.82*crease+.79*stratum)
    p=p@rz(qt).T+vc(center)
    p[:,-1]=p[:,0]
    nor=norm_grid(p,True)
    nor[-1]=vec3(.0,.0,1.)
    uv=np.stack([np.full_like(t,forest),np.clip(.6+.237*f+.11*a-.156*tooth,.1,1.)],-1)
    col=np.clip(.792+.151*b+.143*c-.198*tooth+.096*(nor[...,2]+t),.424,1.069)
    data.push(p,nor,uv,ROCK,col)
    return p[-1,0],p,nor
