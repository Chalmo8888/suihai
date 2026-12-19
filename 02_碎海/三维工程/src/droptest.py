"""Project the water lenses and check for emergent or vanishing specks."""
from timeline import *
from lagoon import camera
import av,cv2
cv2.setNumThreads(2)
def advance():
    n=420
    rng=np.random.default_rng(225)
    ti=rng.uniform(-.031,.13,n)
    wave=rng.normal(0.,.197,n)
    base=xyz(.963+ti*4.33,.144+wave,4.331+ti*1.68-26.*ti*ti)
    vs=xyz(rng.normal(4.864,1.02,n),wave*1.6+rng.normal(0,.68,n),rng.uniform(.94,3.89,n)-52.*ti)
    r=rng.uniform(.05,1,n)**3*.0105+.0025
    r[::57]*=2.45
    return ti,base,vs,r
def projection(s,n,w=1920):
    u=(n+.5)/DUR[s]
    t=timefield(s,u)
    C,at,lens,fstop,F,roll=studio_cam(s,u)
    A,_=camera(C,at,lens/18.,roll)
    def screen(X):
        x,y,z=((X-C)@A).T
        return np.array([w*(.5-x/z*lens/36.),w*(.25+y/z*lens/36.),-w*lens/(36.*z)]).T
    return t,screen
def points(n):
    t,screen=projection(15,n)
    ti,base,vs,r=advance()
    tau=t-ti
    X=base+vs*tau[:,None]
    X[:,2]-=.5*gravity*tau*tau
    r*=np.clip(tau/.011,0.,1.)
    target=lenslet(t)
    d=np.linalg.norm(X-target,axis=1)
    on=(X[:,2]>.006)&(r>.0015)&(d>.079)
    p=screen(target)
    q=screen(X)
    return p,q,r,d,on
def analyze():
    old=None
    for n in range(84):
        p,q,r,d,on=points(n)
        if n%8==0:print(n,'center',p[:2].round(1),'radius',round(.0345*p[2],1))
        if old is not None:
            for j in np.flatnonzero(on!=old):
                if np.linalg.norm(p[:2]-q[j,:2])<max(368,p[2]*.068):
                    print('switch',n,'id',j,'show',int(on[j]),'xy',q[j,:2].round(1),'rel',(q[j,:2]-p[:2]).round(1),'r',round(q[j,2]*r[j],2),'d',round(d[j],5))
        old=on
def crops(file,suffix,first=30,last=83):
    proof=PRE/'droplet'
    proof.mkdir(exist_ok=True)
    with av.open(str(file)) as c:
        stream=c.streams.video[0]
        stream.thread_count=3
        for n,f in enumerate(c.decode(stream)):
            if n<first:continue
            if n>last:break
            p=points(n)[0]
            x,y=np.round(p[:2]).astype('i')
            q=f.to_ndarray(format='bgr24')
            if q.shape[1]!=1920:q=cv2.resize(q,(1920,960),interpolation=cv2.INTER_AREA)
            if suffix.startswith('full'):
                box=q
            else:box=q[y-242:y+166,x-272:x+272]
            writecv(proof/(suffix+f'_{n:04d}.jpg'),box,[cv2.IMWRITE_JPEG_QUALITY,98])


def verify_paths():
    from beads import macro_clearance,spray_lenses
    original=np.stack([points(i)[4] for i in range(DUR[15])])
    keep=macro_clearance()
    assert np.array_equal(np.logical_and.reduce(original),keep)
    assert np.array_equal(np.flatnonzero(np.any(original!=keep,axis=0)),[11,105,127,157,216,312,341])
    ti,base,vs,rad=advance()
    count=0
    for shot in ROOM:
        for n in range(DUR[shot]):
            t=timefield(shot,(n+.5)/DUR[shot])
            tau=t-ti
            pos=base+vs*tau[:,None]
            pos[:,2]-=.5*gravity*tau*tau
            r=rad*np.clip(tau/.011,0.,1.)
            mask=(pos[:,2]>.006)&(r>.0015)&(np.linalg.norm(pos-lenslet(t),axis=1)>.079)
            X,V,R,on=spray_lenses(t)
            assert np.array_equal(X,pos) and np.array_equal(V,vs) and np.array_equal(R,r)
            if shot==15:
                assert np.array_equal(keep,on) and not on[127] and on.sum()==409
                assert np.linalg.norm(X[on]-lenslet(t),axis=1).min()>.079
            else:
                assert np.array_equal(mask,on)
            count+=1
    print('Physical trajectories validated on',count,'exposures including full macro, unchanged outside P15')
    print('P15 switching after correction 0 of',keep.size,'lenses. Kept',keep.sum())
    print('Old switching frames',np.flatnonzero(np.any(original[1:]!=original[:-1],axis=1))+1)
    return True

if __name__=='__main__':
    verify_paths()
    preview=ROOT/'样片'/'碎海　瓷裂水生　修订版.mp4'
    if preview.exists():crops(preview,'new',0,83)
    if '--reference' in sys.argv:analyze()
