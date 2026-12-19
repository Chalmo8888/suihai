"""Moving-water wake for the paper boat after dawn.

At each point in time work in coordinates attached to the waterline's
centre, with axes fixed in the *sea*. x points aft along the course, y
to port. No field rotates when the boat yaws. Carry both the fluid's
free surface and the potential's material time derivative from the last
exposure. For uniform velocity and forcing each mode advances exactly.

A small additional Galilean translation by the incident swell approximates
orbital advection. It changes slowly compared with the capillary modes.
All simulation input consists of trajectories and 3D swell parameters.
"""
from timeline import *
import time
from scipy import fft,ndimage
from brine import swell
from morning import dawn
DATA=SIM/'wake'
SETS=(25,27,28,29,30)
STEP=72
NX=16*STEP;NY=8*STEP
def base(s):return 30 if s==31 else s
def axes(s):
    s=base(s)
    a=dawn(s,0.);b=dawn(s,1.)
    d=normal(vc([b.x-a.x,b.y-a.y]))
    L=dawn(s,.5).L
    return np.array([*d,L,1.])
def file(s,n):
    return DATA/f'W{s:02d}_{n:04d}.npy'
def path(s):
    # Extend the approach into the frame for a moving initial condition.
    # The abscissa is the same nondimensional time used by the wave solver.
    delay=152
    ids=[(s,n) for n in range(int(DUR[s]))]
    if s==30:ids+=[(31,n) for n in range(DUR[31])]
    rows=[]
    for i,n in ids:
        q=dawn(i,(n+.5)/DUR[i])
        rows.append([q.x,q.y,q.tm,q.L,q.heading])
    rows=np.array(rows)
    initial=rows[0]
    extension=initial+(np.arange(-delay,0)[:,None]*(rows[1]-initial))
    # Constant bearing during approach. A gentle continuous turn into shot.
    extension[:,4]=initial[4]+(rows[1,4]-initial[4])*(np.linspace(-.5,0.,delay))*32.
    P=np.concatenate((extension,rows),axis=0)
    x,y,t,L,heading=P.T
    d=t[1]-t[0]
    assert np.max(np.abs(np.diff(t)-d))<.00001
    ahead=xyz(np.cos(heading),np.sin(heading),np.zeros_like(x))[:,:2]
    left=np.stack([-ahead[:,1],ahead[:,0]],1)
    center=P[:,:2]
    def at(r,side=.0,dt=.0):
        return swell(center+(ahead*r+left*side)*L[:,None],t+dt,.083*dawn(s,.2).strength)
    fore=at(.309)[:,2];mid=at(0.)[:,2];aft=at(-.309)[:,2]
    diff=at(.0,.099)[:,2]-at(.0,-.099)[:,2]
    vel=(at(.0,.0,.02)[:,:2]-at(.0,.0,-.02)[:,:2])/.04
    # The hull heaves and pitches at a slightly slower rate than the
    # surface underneath it. Reconstruct the unbalanced pressure response.
    def residual(z,secs):
        return (z-ndimage.gaussian_filter1d(z,secs/d,mode='reflect'))/L
    push=np.clip(14.*residual(fore,.283)+4.9*(fore+aft-2.*mid)/L,-.37,.37)
    release=np.clip(13.*residual(aft,.242)+3.8*(fore+aft-2.*mid)/L,-.31,.31)
    trim=np.clip(4.31*diff/L+11.*residual(diff,.246),-.163,.163)
    centerload=np.clip(13.6*residual(mid,.219),-.26,.26)
    movement=axes(s)
    course=movement[:2];side=vc([-course[1],course[0]])
    axes2=np.stack([-course,side],1)
    orbit=vel@axes2*d/movement[2]
    loads=np.stack((push,release,trim,centerload),1)
    return delay,ids,P,d,loads,orbit
class Field:
    def __init__(self,fr,dt):
        dx=1./STEP
        self.k=(fft.rfftfreq(NX,d=dx)*2.*pi)[None,:].astype('f')
        self.m=(fft.fftfreq(NY,d=dx)*2.*pi)[:,None].astype('f')
        K=np.hypot(self.k,self.m)
        # Length is one reference hull, time is sqrt(L/g).
        rad=.069+.00169*K+.0000179*K*K
        omega=K*(1.+.0000091*K*K)
        gain=1j*fr*self.k
        denom=omega+gain*gain+2.*gain*rad
        denom[0,0]=1.
        self.L=-K/denom
        self.V=gain
        w=np.sqrt(np.maximum(1.e-8,omega-rad*rad))
        b=np.sin(w*dt)/w;c=np.cos(w*dt)
        conv=np.exp((-rad-gain)*dt)
        # Exact response of a damped second order oscillator over the step.
        self.m00=conv*(c+rad*b);self.m01=conv*b
        self.m10=-conv*(omega*b);self.m11=conv*(c-rad*b)
        self.g0=1.-self.m00-self.m01*self.V
        self.g1=self.V-self.m10-self.m11*self.V
        self.pressure=np.zeros((NY,NX),'f')
        self.xx,self.yy=np.meshgrid(np.arange(-64,64,dtype='f')/STEP,np.arange(-50,50,dtype='f')/STEP)
        self.prev=None
        self.curvature=K*K
        self.clip=np.s_[NY//2-2*STEP:NY//2+2*STEP,NX//2-STEP:NX//2+7*STEP]
    def evolve(self,yaw,width,load,motion):
        # Use the same longitudinal folds as the model. Pressure is highest
        # between the corners of the hexagonal foot, and recedes at the tips.
        co=cos(yaw)/width;si=sin(yaw)/width
        X=(self.xx*co-self.yy*si)
        Y=(self.xx*si+self.yy*co)
        bow,stern,trim,mid=load
        Y=Y+.031*trim*(1.+.76*X)+.0045*mid
        H=np.clip(1.-(X/.419)**2,0.,1.)**1.55
        R=(.026+.053*H)*np.clip(1.+trim*Y*7.4,.84,1.17)
        a=np.exp(-.5*((X+.287)/.061)**2-.5*(Y/.0404)**2)
        b=np.exp(-.5*((X-.249)/.089)**2-.5*(Y/.0483)**2)
        main=H*np.exp(-.5*(Y/R)**2)*(1.+mid+(stern-bow)*1.17*X)
        q=.0104*width*(main+.337*(1.+bow)*a+.227*(1.+stern)*b)
        self.pressure[NY//2-50:NY//2+50,NX//2-64:NX//2+64]=q
        forced=self.L*fft.rfft2(self.pressure,workers=2)
        if self.prev is None:
            self.h=forced;self.v=self.V*forced
        else:
            shift=np.exp((-1j*motion[0])*self.k)*np.exp((-1j*motion[1])*self.m)
            p=(self.prev+forced)*.5
            h=self.h;v=self.v
            self.h=shift*(self.m00*h+self.m01*v)+self.g0*p
            self.v=shift*(self.m10*h+self.m11*v)+self.g1*p
        self.prev=forced
    def maps(self):
        def surface(z):
            return fft.irfft2(z,workers=2)[self.clip]
        return np.stack((surface(self.h),surface((1j*self.k)*self.h),surface((1j*self.m)*self.h),surface(self.curvature*self.h)),-1)
def bake(s):
    delay,ids,P,d,loads,orbit=path(s)
    d0=axes(s)
    L=d0[2]
    direction=np.arctan2(d0[1],d0[0])
    speed=np.linalg.norm(P[-1,:2]-P[delay,:2])/(P[-1,2]-P[delay,2])
    froude=speed/np.sqrt(9.81*L)
    dt=d*np.sqrt(9.81/L)
    print('START',s,'Fr',round(froude,5),'dt',round(dt,5),'frames',len(ids),'pre-roll',delay,flush=True)
    c=time.monotonic()
    f=Field(froude,dt)
    for j,(_,_,t,length,angle) in enumerate(P):
        # Scatter from ambient water motion and the previous pressure field.
        f.evolve(angle-direction,length/L,loads[j],orbit[j]*.821)
        if j<delay:continue
        shot,n=ids[j-delay]
        maps=f.maps()
        assert np.isfinite(maps).all()
        path0=file(shot,n)
        tmp=path0.with_suffix('.part')
        with tmp.open('wb') as a:np.save(a,maps.astype('f2'))
        os.replace(tmp,path0)
        if n%36==0 or j==len(P)-1:
            m=np.abs(maps[:,:,:3]).max((0,1))
            print(tag(shot,n),np.round(m,5),round(time.monotonic()-c,2),flush=True)
    print('BAKED',s,len(ids),round(time.monotonic()-c,2),flush=True)
if __name__=='__main__':
    DATA.mkdir(parents=True,exist_ok=True)
    for s in map(int,sys.argv[1:] or SETS):
        assert s in SETS
        bake(s)

def editor_heights(p,st,n):
    """Geometry for the interactive copy. Skip sub-vertex refraction."""
    s=st.s
    if s not in (*SETS,31):return 0.
    d=axes(s)
    A=d[:2]
    B=vc([-A[1],A[0]])
    x,y=((p-st.pos[:2])@np.stack((-A,B),1)/d[2]).T
    a=np.load(file(s,n),mmap_mode='r')
    def fade(a,b,x):
        v=np.clip((x-a)/(b-a),0.,1.)
        return v*v*(3.-2.*v)
    mask=fade(-.916,-.468,x)*fade(6.27,1.863,x)*fade(1.985,1.46,abs(y))
    h=ndimage.map_coordinates(a[:,:,0].astype('f'),[(y+2.)*STEP,(x+1.)*STEP],order=1)
    return h*mask*d[2]*.967
