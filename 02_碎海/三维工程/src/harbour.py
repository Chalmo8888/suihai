"""Transfer of the paper boat from the open sea into the tumbling bowl.
The two film stages share the same physical folds. Match those first, then
roll onto the actual crane move whilst already in the room. Units here are
boat lengths. Blender room units are 10 times larger.
"""
from timeline import *
from brine import Sea
from take import take
from lagoon import camera
import json
from scipy.spatial.transform import Rotation
HOME=TMP/'film'/'Harbour'
FIRST=45
CLEAR=66
END=int(DUR[10])
def surface(n,check=False):
    return (HOME/'check' if check else HOME)/f'H{n:04d}'
def tint(n):
    return step(FIRST-.23,CLEAR+.06,n)
def pose(n):
    t=float(TP[0]+(TP[1]-TP[0])*(n-END+.5)/DUR[11])
    p=hero(t)
    C=p[:3]-vc([0,0,.0022])
    Q=ry(-p[3]*.68)@rx(p[4]*.68)@rz(p[5])
    return t,C,Q
@lru_cache(None)
def sea():return Sea()
@lru_cache(None)
def before(n):
    q=take(10,(n+.5)/END)
    q.place(sea())
    assert q.stabilise
    basis,_=camera(q.eye,q.target,q.lens/18.,q.roll)
    t,C,Q=pose(n)
    W=Q@q.rot.T@basis
    dist=basis.T@(q.eye-q.pos)/q.L
    return W,dist,q.lens,q.lens*.0005*q.L/q.ap/.1,q,basis
def after(n):
    u=float((n-END+.5)/DUR[11])
    loc,at,lens,ap,F,roll=studio_cam(11,u)
    W,_=camera(loc,at,lens/18.,roll)
    t,C,Q=pose(n)
    return W,W.T@(loc-C)/.1,lens,ap,vc(F)
def twist(W):
    q=Rotation.from_matrix(W).as_quat()
    return 2.*np.arctan2(q[2],q[3])
def axis(v,angle):
    x,y,z=normal(v)
    a=1./(1.+z)
    return vc([[1.-x*x*a,-x*y*a,x],[-x*y*a,1.-y*y*a,y],[-x,-y,z]])@rz(angle)
def rise(n):
    # Damped crane before the final acceleration. Extrapolate the entrance
    # velocity of the next shot to join at a subframe, not a frame boundary.
    if n<=77:return before(n)[1][2]
    if n>=84:return after(n)[1][2]
    a=before(77)[1][2]
    b=after(84)[1][2]
    v=.5*(before(78)[1][2]-before(76)[1][2])
    m=.5*(after(85)[1][2]-after(83)[1][2])
    return a+v*(n-77)+(b-a-7*v)*((n-77.)/7.)**(7.*(m-v)/(b-a-7*v))
def capture(n):
    t,C,Q=pose(n)
    if n>=84:
        W,d,lens,ap,F=after(n)
    else:
        W,d,lens,ap,q,_=before(n)
        b=step(60.,83.,n)
        ap=1./blend(1./ap,1./after(83)[3],b)
        F=blend(C,hero(t)[:3],b)
        if n>CLEAR:
            W1,d1,l1,a1,F1=after(83)
            W2,d2,l2,a2,F2=after(84)
            u=step(CLEAR,83,n)
            lateral=W[:2,2]*d[2]
            end1=W1[:2,2]*d1[2]
            end2=W2[:2,2]*d2[2]
            sec=n-83.
            dest=end1+(end2-end1)*sec
            xy=blend(lateral,dest,u)
            theta=blend(twist(W),twist(W1)+(twist(W2)-twist(W1))*sec/(1.-.135*sec),u)
            e=d1[:2]+(d2[:2]-d1[:2])*sec/(1.-.387*sec)
            off=blend(d[:2],e,u)
            d=vc([*off,rise(n)])
            z=np.sqrt(d[2]**2-xy@xy)
            W=axis(vc([*xy,z]),theta)
            lens=blend(lens,l1+(l2-l1)*sec,step(78.,83.,n))
    eye=C+.1*(W@d)
    assert np.linalg.norm(W@W.T-np.eye(3))<1.e-10
    return dict(n=int(n),t=t,eye=eye.tolist(),rot=W.tolist(),focus=F.tolist(),lens=lens,ap=ap)
def screen(v):
    return v[:,:2]/-v[:,2,None]*3840./36.
def verify(data):
    p=np.vstack([panel for panel,side,k in foldpattern()])
    worst=0.
    xy=[]
    a=[]
    for g in data:
        n=g['n']
        t,C,Q=pose(n)
        cam=(C+.1*p@Q.T-g['eye'])@g['rot']
        pix=screen(cam)*g['lens']
        if n<=CLEAR:
            W,d,l,ap,q,basis=before(n)
            original=(q.pos+q.L*p@q.rot.T-q.eye)@basis
            d=np.max(np.abs(pix-screen(original)*q.lens))
            worst=max(worst,d)
        if n>=84:
            u=(n-END+.5)/DUR[11]
            loc,at,lens,ap,F,roll=studio_cam(11,u)
            W,_=camera(loc,at,lens/18.,roll)
            assert np.max(abs(np.array(g['eye'])-loc))<1.e-10
            assert np.max(abs(np.array(g['rot'])-W))<1.e-10
        xy.append(pix)
        a.append(Rotation.from_matrix(g['rot']).as_rotvec()*180/pi)
        if n>=63:print(n,*(round(c,3) for c in a[-1]),'f',round(g['ap'],2),'span',round(np.ptp(pix[:,0]),1),'dx',round(np.max(abs(xy[-1]-xy[-2])),2))
    print('Registration',len(p)*(CLEAR-FIRST+1),'paper fold vertices. Max error at full 4K',worst)
    assert worst<.001
    assert np.max(np.abs(np.diff(np.stack(a),axis=0)))<2.4
    assert np.max(np.abs(np.diff(np.stack(a),n=2,axis=0)))<.87
def prepare():
    data=[capture(i) for i in range(FIRST-1,END+2)]
    verify(data)
    if '--test' in sys.argv:return
    from wet import build
    HOME.mkdir(parents=True,exist_ok=True)
    (HOME/'camera.json').write_text(json.dumps(data,indent=1))
    for g in data[1:-2]:
        path=surface(g['n'])
        f=path.with_suffix('.npz')
        if f.exists() or path.with_suffix('.ready').exists():continue
        build(g['t'],f,1.)
        print('SURFACE',g['n'],f.stat().st_size,flush=True)
if __name__=='__main__':prepare()
