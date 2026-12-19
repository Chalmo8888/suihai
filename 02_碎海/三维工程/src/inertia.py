"""Cache damped 6DOF buoyancy. The camera has an independent, heavier response."""
from brine import *
from take import take,DUR,height
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation
import argparse
def raw(s,u,o):
    q=take(s,u)
    q.stabilise=False
    q.place(o)
    angle=Rotation.from_matrix(q.rot).as_euler('ZYX')
    return np.r_[q.pos,angle,q.eye,q.target,q.lens,q.roll,q.focus]
def smooth(path,sigma):
    k=round(4*sigma)
    xp=np.arange(1,k+1)[:,None]
    p=np.r_[path[0]+(path[0]-path[2])*.5*xp[::-1],path,path[-1]+(path[-1]-path[-3])*.5*xp]
    return gaussian_filter1d(p,sigma,axis=0)[k:-k]
def save(shots):
    o=Sea()
    result={}
    for s in shots:
        clock=time.time()
        count=int(DUR[s])
        u=np.linspace(0.,1.,count*2+1)
        p=np.array([raw(s,x,o) for x in u])
        p[:,3:6]=np.unwrap(p[:,3:6],axis=0)
        k=p.copy()
        k[:,2]=smooth(p[:,[2]],1.914)[:,0]
        k[:,4]=smooth(p[:,[4]],2.153)[:,0]
        k[:,5]=smooth(p[:,[5]],3.131)[:,0]
        k[:,5]*=.912
        # Track the roll of the swell, without chasing each capillary peak
        st=.8 if s==0 else 1.92 if s>=9 else 4.676
        for j in (8,11):
            k[:,j]=smooth(p[:,[j]],st)[:,0]
        # Do not round off the accelerating, almost vertical matching cut
        if s==10:k[:,8]=p[:,8]
        if s==0:k=p.copy()
        vel=np.diff(p[::2],axis=0)
        dif=np.abs(np.diff(vel,axis=0)).max(axis=0)
        gain=np.abs(p-k)
        result[s]=k
        print('P%02d'%(s),'max deviation',np.round(gain[:,[2,4,5,8]].max(axis=0),3),'bank',np.round(np.degrees(np.abs(k[:,5]).max()),2),'s',round(time.time()-clock,1),flush=True)
    if 9 in result and 10 in result:
        # The lens never cuts in the suspended portion.
        inter=(result[9][-1]+result[10][0])*.5
        for d,i in [(result[9][::-1],1),(result[10],-1)]:
            d[:11]+=(1.-np.linspace(0.,1.,11))[:,None]**2*(inter-d[0])
    archive=ART/'gimbal.npz'
    old={}
    if archive.exists():
        with np.load(archive) as q:old={x:q[x] for x in q}
    old.update({str(s):v for s,v in result.items()})
    np.savez(archive,**old)
@lru_cache(None)
def trackdata(s):
    with np.load(ART/'gimbal.npz') as q:
        p=q[str(s)]
    return CubicSpline(np.linspace(0.,1.,len(p)),p)
def stabilised(q,ocean):
    pose=trackdata(q.s)(q.u)
    q.pos=pose[:3]
    q.rot=rz(pose[3])@ry(pose[4])@rx(pose[5])
    q.eye=pose[6:9];q.target=pose[9:12]
    q.f=np.linalg.norm(q.eye-q.pos)
    if q.s==0:q.f=pose[14]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('s',nargs='*',type=int)
    a=p.parse_args()
    save(a.s or range(11))
