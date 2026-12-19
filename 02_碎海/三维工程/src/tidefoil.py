"""Burnishing the closing title.
The 23 authored paths provide the flow clock and tangent. A second eikonal
pass runs over the contour and minute breaks in the india-ink silhouette.
Its fibres start real, moving flakes of gold leaf with depth and rotation.
"""
from brush import *
from world import readcv
import cv2
from scipy import ndimage as ndi
from skimage.graph import MCP_Geometric
cv2.setNumThreads(2)
def bake():
    rng=np.random.default_rng(81742447)
    ink=1.-readcv(ART/'lettering.png',0)[::-1]/255.
    h,w=ink.shape
    assert h==887 and w==1774
    inside=(ink>.42)
    y,x=np.mgrid[:h,:w].astype('f')
    y=(y+.5)/h;x=(x+.5)/w
    def noise(n):
        a=rng.standard_normal((n,2*n),dtype='f')
        return cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
    mask=np.asarray(inside,np.uint8)
    d1=cv2.distanceTransform(mask,cv2.DIST_L2,5)
    d0=cv2.distanceTransform(1-mask,cv2.DIST_L2,5)
    sd=d1-d0
    top=cv2.GaussianBlur(sd,(0,0),sigmaX=3.3)
    dy,dx=np.gradient(top)
    origin=np.zeros_like(mask)
    vel=np.zeros((h,w,2),'f')
    for ii,st in enumerate(STONE+SEA):
        dots=trajectory(st,216)
        ds=np.gradient(dots[:,:2],axis=0)
        ds[:,1]*=-1.
        ds/=np.maximum(1e-3,np.linalg.norm(ds,axis=1,keepdims=True))
        for j,(px,py,r,t) in enumerate(dots):
            if j%4:continue
            ix=int(px);iy=h-1-int(py)
            vr=round(.62*r)
            cv2.circle(origin,(ix,iy),max(1,vr),255,-1)
            cv2.circle(vel,(ix,iy),max(2,int(r*1.13)+4),tuple(float(g) for g in ds[j]),-1)
    clock=np.load(ART/'timetable.npy').astype('f')[:,:,1]
    def blur(v,sigma):return cv2.GaussianBlur(v,(0,0),sigmaX=sigma)
    bright=(clock<8.)&(ink>.01)
    nn=ndi.distance_transform_edt(~bright,return_distances=False,return_indices=True)
    time=np.clip((clock[tuple(nn)]-CLOSE[0][0])/(CLOSE[-1][1]-CLOSE[0][0]),.0,1.)
    vel=blur(vel,3.8)
    vx,vy=vel[:,:,0],vel[:,:,1]
    vnorm=np.maximum(.001,np.hypot(vx,vy))
    vx/=vnorm;vy/=vnorm
    # Edge unevenness, residual flow and the exposed threads of dry brush.
    g1=noise(13);g2=noise(43);g3=noise(128);grain=noise(287)
    cost=np.clip(.94+.357*g1+.381*g2+.417*g3+.367*grain,.061,2.89)
    cost*=1.+1.3*(1.-ink)
    paths=MCP_Geometric(cost)
    seeds=np.array(np.where((inside)&(d1<1.89))).T[::11]
    bleed,_=paths.find_costs(seeds)
    strength=np.minimum(1.,bleed/41.)
    # A narrower incandescent vein travels along the grain, then the powder
    # coalesces into a hammered metal surface. It never moves the lettering.
    fuel=.57*time+.334*x+.096*(1.-y)
    fuel+=.026*g1+.014*g2+.008*g3+.0037*grain
    fuel+=.029*np.sin(11.*y+5.*x+.6*g1)
    # Let the terminal sweep of 海 carry the last glint out to the right.
    fuel+=.078*np.clip((x-.85)/.138,0.,1.)
    lo,hi=np.percentile(fuel[inside],[.22,99.92])
    fuel=np.clip((fuel-lo)/(hi-lo),-.028,1.044)
    tau=7.709+fuel*1.196+.096*strength
    tau=blur(tau.astype('f'),.641)
    rough=.38*g2+.46*g3+.49*grain
    extra=np.stack([tau-7.5,np.clip(sd,-307.,71.),strength,rough],axis=2).astype('f2')
    np.save(ART/'aurum.npy',extra)
    # Sample emission from the edges and the broken grain. The support has
    # fixed material coordinates, so there is no popping at 24 frames/sec.
    profile=(.047+.873*np.exp(-((sd-.7)/4.66)**2)+.08*strength)*ink
    count=24621
    ids=rng.choice(ink.size,count,p=(profile/profile.sum()).ravel(),replace=True)
    iy,ix=np.unravel_index(ids,ink.shape)
    idx=iy,ix
    nx,ny=-dx[idx],-dy[idx]
    norm=np.maximum(.01,np.hypot(nx,ny))
    nx/=norm;ny/=norm
    type1=rng.uniform(size=count)
    near=rng.uniform(-.5,.5,count)
    wide=(type1>.847)
    vx0=vx[idx];vy0=vy[idx]
    # An impulse from the nearest split pushes the foil off the paper;
    # the brush's sweep carries it sideways.
    mag=rng.exponential(.59,count)+.27
    mag=np.minimum(mag,2.76)*(.27+.87*wide)
    sy=(ny*rng.uniform(.11,1.94,count)+vy0*.781)*mag+.173*rng.normal(size=count)
    sx=(nx*rng.uniform(.11,1.89,count)+vx0*.847)*mag+.178*rng.normal(size=count)
    event=tau[idx]+rng.uniform(-.106,.087,count)
    uvx=(ix+rng.random(count))/w
    uvy=(iy+rng.random(count))/h
    # Interleave a few caustic glints anchored at specific turns of the brush.
    q=rng.random(count)
    shines=[(367,186),(80,583),(230,426),(591,90),(481,219),(612,494),(602,692),
            (813,442),(1068,248),(952,435),(976,687),(1277,112),(1247,272),(1449,219),(1134,624),
            (1419,381),(1277,781),(1566,461),(1548,663),(1673,710)]
    for j,(rx,ry) in enumerate(shines):
        i=j
        px=rx;py=h-1-ry
        if not inside[py,px]:py,px=nn[:,py,px]
        uvx[i]=(px+.5)/w;uvy[i]=(py+.5)/h
        event[i]=tau[py,px]-.046
        near[i]=.003
        sx[i]=sy[i]=.0
        type1[i]=-1.-rng.uniform(.0,.99)
    flecks=np.stack([uvx,uvy,event,type1,sx,sy,near,q],1).astype('f')
    np.save(ART/'leaf.npy',flecks)
    print('Gold clock',np.percentile(tau[inside],[0,2,25,50,75,98,100]),'particles',flecks.shape)
if __name__=='__main__':bake()
