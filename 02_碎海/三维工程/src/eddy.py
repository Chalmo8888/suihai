"""Arc in shot 07. Foam is carried along a curvilinear strip, in metres,
centred on the older track of the ship. Subpixel bubbles are seeded at
the shoulders, travel with the current, stretch into strands and burst.
"""
from world import *
import time
from scipy import ndimage as ndi
from numba import njit
W,H=3072,256
FRAMES=25
SPAN=2.066
R=8.31
SPEED=.696*R/SPAN
DT=SPAN/(FRAMES-1)/3
FORMAT=(FRAMES,H,W,2)
X0=-49.
X1=9.
Y=2.106
def velocity(r):
    out=np.zeros((296,1292,2),'f')
    for k,m in [(1.31,.053),(2.92,.062),(7.61,.086),(16.,.061),(30.7,.049)]:
        v=ndi.gaussian_filter(r.standard_normal(out.shape[:2],dtype='f'),k,mode='wrap')
        du,dv=np.gradient(v)
        out[:,:,0]+=du*(m/du.std());out[:,:,1]-=dv*(m/dv.std())
    return out
@njit(cache=True,fastmath=True)
def advance(p,v,n,tm,h):
    w=v.shape[1];g=v.shape[0]
    for i in range(n):
        x,y,sx,sy,a,wet,edge,slip=p[i]
        if wet<.0034:continue
        # curl of a drifting stream function, sampled bilinearly.
        cx=25.87*(x+51.1-.153*tm)
        cy=25.87*(y+5.8+.073*tm)
        ix=int(cx);iy=int(cy)
        fx=cx-ix;fy=cy-iy
        x0=ix%w;x1=(ix+1)%w;y0=iy%g;y1=(iy+1)%g
        u=((1.-fx)*v[y0,x0,0]+fx*v[y0,x1,0])*(1.-fy)+((1.-fx)*v[y1,x0,0]+fx*v[y1,x1,0])*fy
        d=((1.-fx)*v[y0,x0,1]+fx*v[y0,x1,1])*(1.-fy)+((1.-fx)*v[y1,x0,1]+fx*v[y1,x1,1])*fy
        # Wind projected onto the travelling frame of the hull. Its
        # orientation rotates along the entire turn, not about the bow.
        th=.547-x/R
        u+=.041*cos(th)+.037*sin(th)
        d+=.037*cos(th)-.041*sin(th)
        d+=.12*sin(1.119*x+3.56*y-1.683*tm)+.161*sin(-.54*x+3.23*y+.714*tm)
        u+=.127*cos(y*2.17+.714*x+1.068*tm)
        shear=max(.0,min(1.,1.-a*1.22))
        p[i,0]=x+h*(sx+.562*u)/(1.+y/R)
        p[i,1]=y+h*(sy+.437*d+.112*shear*sin(11.15*x-4.39*tm+1.74*y))
        p[i,2]=sx*.963
        p[i,3]=sy*(.934-.037*shear)
        p[i,4]+=h
        p[i,5]=wet*(1.-slip*h)
@njit(cache=True,fastmath=True)
def deposit(p,n,t):
    image=np.zeros((H,W,2),np.float32)
    for i in range(n):
        x,y,sx,sy,a,wet,edge,slip=p[i]
        if wet<.0034:continue
        u=(x-X0)*W/(X1-X0)-.5
        b=(y+Y)*H/(2.*Y)-.5
        if not(.0<=u<W-1 and .0<=b<H-1):continue
        ix=int(u);iy=int(b);fx=u-ix;fy=b-iy
        intensity=wet*min(1.,.21+a*8.4)
        for dx in range(2):
            for dy in range(2):
                k=intensity*(fx if dx else 1.-fx)*(fy if dy else 1.-fy)
                image[iy+dy,ix+dx,0]+=k
                image[iy+dy,ix+dx,1]+=k*edge
    return image
def bake():
    seed=np.random.default_rng(178892)
    v=velocity(seed)
    pre=int(49./SPEED/DT)
    total=pre+(FRAMES-1)*3+1
    points=462
    p=np.zeros((total,points,8),'f')
    t=(np.arange(total)[:,None]-pre+seed.uniform(-.5,.5,p.shape[:2]))*DT
    B=t*SPEED
    ang=.547-B/R
    side=seed.choice([1.,-1.],B.shape)
    branch=seed.uniform(0.,1.,B.shape)
    # A moving pressure point near the bow sheds the outer, brighter
    # strands. The centre remains intermittently clear.
    hi=.41+.27*np.sin(2.11*B-1.16)+.23*np.cos(4.16*B+.41)+.11*np.sin(9.35*B)
    x=np.where(branch<.41,seed.normal(.276,.163,B.shape),np.where(branch<.69,seed.normal(-.61,.156,B.shape),seed.normal(-1.054,.15,B.shape)))
    y=np.where(branch<.41,seed.normal(.324,.046,B.shape),np.where(branch<.69,seed.normal(.269,.067,B.shape),np.abs(seed.normal(.121,.133,B.shape))))
    # Turning bow, slight off-axis slide relative to the water.
    p[:,:,0]=B+x
    p[:,:,1]=side*y+.045*np.cos(1.712*B)+.017*np.sin(3.259*B-.7)
    p[:,:,2]=seed.normal(-.187,.081,B.shape)+.161*np.sin(2.14*B)+.063*side
    p[:,:,3]=(side*np.where(branch<.41,.749,np.where(branch<.69,.27,-.147))+.126)*(.51+.47*hi)+seed.normal(.0,.239,B.shape)
    g=(.653+.57*hi+.111*np.sin(18.*B+7.39*side)+.024*np.sin(61.3*B))
    p[:,:,5]=seed.uniform(.15,1.31,B.shape)*g*(1.+.36*np.sin(B*6.99+side*1.61))
    p[:,:,6]=np.where(branch<.41,1.,.07)
    p[:,:,7]=seed.uniform(.027,.179,B.shape)+np.where(branch<.41,.047,.0)
    dest=np.empty(FORMAT,'u1')
    rows=p.reshape(-1,8)
    begin=time.monotonic()
    for i in range(total):
        n=(i+1)*points
        tm=(i-pre)*DT
        if i>=pre and (i-pre)%3==0:
            j=(i-pre)//3
            a=deposit(rows,n,tm)
            layer=ndi.gaussian_filter(a[:,:,0],(.667,.82))
            fine=ndi.gaussian_filter(a[:,:,1],(1.97,2.19))
            halo=ndi.gaussian_filter(layer,(4.56,6.931))
            broad=layer+.64*halo
            b=np.stack((1.-np.exp(-broad*.397),1.-np.exp(-fine*.781)),axis=2)
            dest[j]=np.clip(b*255.+.5,0.,255.).astype('u1')
            if j%4==0:print(j,round(time.monotonic()-begin,1),np.round(np.percentile(b[:,:,0],[37,65,80,90,95,99]),3),flush=True)
        advance(rows,v,n,tm,DT)
    np.save(ART/'eddy.npy',dest)
    print('Volume baked',dest.shape,time.monotonic()-begin)
if __name__=='__main__':bake()
