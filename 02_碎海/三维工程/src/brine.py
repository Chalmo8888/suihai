"""Deep-water dispersion, choppy short waves and low-frequency boat response.
Local coordinates in metres, right handed, Y downstage into the picture, Z up.
"""
from world import *
from scipy import fft as ft
import time
import moderngl as gl
from functools import lru_cache
from lens import uniforms
# A film of overlapping, noncommensurate wave scales
PERIODS=(62.361,10.731,2.037,.4037)
SLOPES=(.229,.202,.158,.104)
SETS=((512,512,384,256),(512,448,384,256))
def wave(a,w,A,phase,steep=1.):
    """Wave direction (degrees), wavelength in m, amplitude, offset, chop."""
    a=radians(a);return [cos(a),sin(a),pi*2./w,A,phase,steep]
SWELL=vc([
    wave(164.,24.17,.676,1.226,1.025),
    wave(-131.,14.36,.375,4.38,.874),
    wave(-114.,33.81,.32,5.6,.84),
    wave(148.,8.351,.212,.682,.915),
    wave(-104.,6.684,.105,1.94,.934),
    wave(-26.,11.72,.078,2.559,.75),
    wave(116.,15.03,.094,2.45,.77),
    wave(-177.,5.18,.052,.94,.74),
])
WIND=normal(vc([-1.,-.397]))
def swell(pos,t,amount=1.,deriv=False,bits=SWELL):
    q=vc(pos)
    w=bits
    direction=w[:,:2];k=w[:,2]
    om=np.sqrt(9.81*k)
    a=amount*w[:,3]
    theta=(q@direction.T)*k+w[:,4]-np.asarray(t)[...,None]*om
    ss=np.sin(theta);cc=np.cos(theta)
    dx=-(a*w[:,5]*ss)@direction
    z=cc@a
    if not deriv:return xyz(dx[...,0],dx[...,1],z)
    sx,sy=direction.T
    t=-a*k*w[:,5]*cc
    d1=xyz(1.+t@(sx*sx),t@(sx*sy),-(ss*a*k)@sx)
    d2=xyz(d1[...,1],1.+t@(sy*sy),-(ss*a*k)@sy)
    return xyz(dx[...,0],dx[...,1],z),d1,d2
def coeff(n,L,slope,i):
    """Angular, wind-aligned equilibrium spectrum with a finite capillary rolloff."""
    rng=np.random.default_rng(251763+i)
    kx=ft.rfftfreq(n,d=L/n)*2.*pi
    ky=ft.fftfreq(n,d=L/n)*2.*pi
    x,y=np.meshgrid(kx,ky)
    k=np.maximum(1.e-6,np.hypot(x,y))
    dir=np.clip((x*WIND[0]+y*WIND[1])/k,-1.,1.)
    shape=np.abs(dir)**(2.32-.41*i)
    k0=2*pi/[10.4,1.475,.267,.0485][i]
    k1=2*pi/[1.16,.219,.042,.0088][i]
    P=(k**(-3.93))*np.exp(-1.126*(k0/k)**3.11-(k/k1)**3.5)
    P*=shape+.032+.057*i
    # most of the energy travels downwind
    moving=np.clip(.5+.472*dir,.0,1.)
    def gn():return (rng.normal(size=k.shape)+1j*rng.normal(size=k.shape))/np.sqrt(2.)
    A=gn()*np.sqrt(P*moving);B=gn()*np.sqrt(P*(1.-moving))
    h=np.sqrt(.5)*slope/np.sqrt(np.sum(P*k*k))
    # Nyquist columns and origin have no complex counterpart
    pair=np.stack([A*h,B*h],axis=0)
    pair[:,:,0]=0;pair[:,:,-1]=0;pair[:,n//2,:]=0
    coeff=np.stack([1j*x/k,1j*y/k,np.ones_like(x)],axis=0)
    omega=np.sqrt((9.81+.000074*k*k)*k)
    return pair.astype('c8'),coeff.astype('c8'),omega.astype('f')
class Band:
    def __init__(self,i,n):
        self.L=PERIODS[i];self.i=i;self.n=n
        self.ab,self.ch,self.om=coeff(n,self.L,SLOPES[i],i)
    def amplitudes(self,t):
        # complex phase, narrow single precision FFT
        e=self.om*np.float32(t)
        z=np.cos(e)+1j*np.sin(e)
        return self.ab[0]*z.conj()+self.ab[1]*z
    def field(self,t):
        H=self.amplitudes(t)
        return ft.irfft2(self.ch*H,norm='forward',workers=3)
    def sample(self,pos,field):
        a=(pos*(self.n/self.L))
        p0=np.floor(a).astype('i')
        x,y=(p0%self.n).T
        u,v=(a-p0).T
        X=(x+1)%self.n;Y=(y+1)%self.n
        return (field[:,y,x]*(1-u)*(1-v)+field[:,Y,x]*(1-u)*v+field[:,y,X]*u*(1-v)+field[:,Y,X]*u*v).T
class Sea:
    def __init__(self,ctx=None,quality=1):
        self.ctx=ctx
        self.bands=[Band(i,n) for i,n in enumerate(SETS[0] if ctx else SETS[1]) if ctx or i<1]
        self.ts=[None]*len(self.bands)
        self.cp=[None]*len(self.bands)
        self.textures=[]
        if ctx:
            self.setup()
    def setup(self):
        ctx=self.ctx
        self.comp=ctx.compute_shader((SRC/'surface.comp').read_text())
        for b in self.bands:
            sz=(b.n,b.n)
            raw=ctx.texture_array((*sz,3),1,dtype='f4')
            D=ctx.texture(sz,4,dtype='f2')
            N=ctx.texture(sz,4,dtype='f2')
            self.textures.append((raw,D,N))
    def update(self,t,agitation):
        ag=np.asarray(agitation)
        for i,b in enumerate(self.bands):
            if self.ts[i]!=t:
                self.cp[i]=b.field(t)
                self.ts[i]=t
            if self.ctx:
                raw,D,N=self.textures[i]
                raw.write(self.cp[i])
                raw.use(0)
                D.bind_to_image(0,read=False,write=True);N.bind_to_image(1,read=False,write=True)
                uniforms(self.comp,raw=0,dims=b.n,factor=b.n/b.L,amount=float(ag[i]),curl=[1.136,1.08,.925,.68][i])
                self.comp.run(b.n//16,b.n//16)
                self.ctx.memory_barrier()
                D.build_mipmaps();N.build_mipmaps()
                for tex in [D,N]:
                    tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
                    tex.anisotropy=4.
        self.time=t;self.ag=ag
    def bind(self,start=0):
        for i,(raw,D,N) in enumerate(self.textures):
            D.use(start+i*2);N.use(start+i*2+1)
    def displacement(self,pos,weights=None,maxbands=2):
        amount=self.ag if weights is None else weights
        p=vc(pos);q=swell(p,self.time,amount[0])
        for i,b in enumerate(self.bands[:maxbands]):
            d=b.sample(p,self.cp[i])
            q+=d*amount[i]*vc([[1.136,1.136,1.],[1.08,1.08,1.]][i])
        return q
    def buoyancy(self,x,y,heading,length,calm=False):
        sx,sy=vc([cos(heading),sin(heading)])*length
        xx,yy=np.meshgrid(np.linspace(-.334,.334,15),np.linspace(-.093,.093,7))
        w=np.clip(1.-(xx/.393)**2-((yy)/.166)**2,.03,1.)
        w=w.ravel()/w.sum()
        pts=np.c_[x+sx*xx.ravel()-sy*yy.ravel(),y+sy*xx.ravel()+sx*yy.ravel()]
        base=pts.copy()
        for rep in range(6):
            d=self.displacement(base,maxbands=1)
            base=blend(base,pts-d[:,:2],.847)
        z=d[:,2]
        mid=z@w
        arm=(z-mid)
        roll=np.arctan2((arm*yy.ravel())@w,(yy.ravel()**2@w)*length)
        pitch=np.arctan2((arm*xx.ravel())@w,(xx.ravel()**2@w)*length)
        pad=np.sqrt((arm**2)@w)*.124
        h=mid+pad+length*(.049 if calm else .045)
        return vc([h,-pitch*.962,roll*.86])
if __name__=='__main__':
    sea=Sea();start=time.time()
    for j in range(72):
        sea.update(33.+j/30.,[1.,1.,1.,1.])
        pos=sea.buoyancy(j/30.*1.17,0.,0.,2.5)
        if j%14==0:print(j,pos,np.std(sea.cp[0][2]))
    print('elapsed',time.time()-start)
