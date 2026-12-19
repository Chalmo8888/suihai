"""Edit decision list in seconds and physical motion of the falling bowl."""
from world import *
from functools import lru_cache
SHOT=[
 ('红印','A mark on the prow',6.),('白纸','Against the swell',5.),('背浪','Trough',5.5),('青松','The blue pine',4.5),
 ('回身','Turn',3.5),('沿壁','Along the wall',4.),('又见','Again',5.),('回水','Eddy',4.),('失重','The tilt',3.5),('悬浪','Held breath',3.5),('弧','Arc',3.5),
 ('天圆','A circle of sky',5.5),('海碗','The vessel',5.),('悬足','The last point',3.),('离案','Departure',4.5),('溢出','Over the lip',3.5),('照面','Reflection',2.5),('触地','Contact',1.5),('开片','Crazing',3.),('裂隙','Rift',4.),('水幕','The water curtain',3.5),('碎海','A sea in shards',3.5),('松枝','The branch',3.5),
 ('墨池','A pool of ink',5.),('出岫','Rising peaks',5.5),('仍在','Still here',4.5),('松风','Wind in pine',6.),('罅隙','Through the gate',6.),('初阳','First sun',7.5),('千山','Ten thousand mountains',6.5),('尽头','Horizon',7.),('碎海落印','Seal',12.5)]
CUT=np.rint(np.cumsum([0.]+[x[-1] for x in SHOT])*FPS).astype(int)
DUR=np.diff(CUT)
ROOM=list(range(11,23))
SEA=list(range(11))+list(range(23,len(SHOT)))
TP=[-.22,-.116,-.016,.032,.155,.211,.33,.33851193822920317,.33984,.359,.382,.411,.443]
def timefield(s,u):
    a,b=TP[s-11:s-9]
    if s==14:u=u*(.56+.44*u)
    if s==15:u=u+.22*u*(1.-u)
    if s==16:u=blend(u,u*u*(3.-2.*u),.51)
    if s==17:u=blend(u,u*(2.-u),.71)
    if s==18:u=u*(.37+.63*u)
    if s==19:u=u*(.549+.451*u)
    return float(blend(a,b,u))
def tag(s,n):return f'P{s:02d}_{n:04d}'
def hero(t):
    q=pilot()
    return np.array([np.interp(t,q[:,0],v) for v in q[:,1:].T])
@lru_cache(None)
def pilot():return np.load(ART/'pilot.npy')
@lru_cache(None)
def sharddata():
    d=np.load(ART/'shards.npz')
    return d['motion'],d['dt'].item(),d['impact'].item(),d['center']
def shard(t,ix):
    mat,dt,impact,c=sharddata()
    tick=max(0.,(t-impact)/dt)
    start=min(len(mat)-2,int(tick))
    T=blend(mat[start,ix],mat[start+1,ix],tick-start)
    return T[:,:3].astype(float),T[:,3].astype(float),c[ix]
def linear(a,b,u):return blend(vc(a),vc(b),u)
def glaze_drive(t,touch):
    # Travelling crack tip, followed by a separate clock for exposed seams.
    # A line can only propagate forward. Local edge separation controls how
    # long the temporary fracture shadow survives beside the real fracture.
    d=t-touch
    return blend(-.041,1.06,step(.000011,.00066,d))-.002,1000.*max(0.,d)
def lenslet(t):
    return vc((.92+5.34*t,.038-.22*t,4.312+2.27*t-27.25*t*t))
def studio_cam(s,u):
    t=timefield(s,u)
    T,p=rigid(min(t,TP[7]))
    q=T@vc([0.,0.,.544])+p
    hero_p=hero(t)[:3]
    w=step(0.,1.,u)
    v=blend(u,w,.46)
    if s==11:
        # wide gantry rapidly decelerates and levels out; starts on a tiny paper boat
        f=1.-(1.-u)**2.62
        height=blend(.627,5.245,f)
        at=linear(hero_p,p+T@vc([.04,.0,.664]),v)
        loc=at+vc((.17*sin(u*pi),-.16-.84*v,height))
        return loc,at,blend(49.,41.,v),blend(2.32,1.08,v),hero_p,.184*(1.-v)
    if s==12:
        loc=linear((.699,-4.62,5.235),(-.087,-5.02,4.488),v)
        at=linear((-.246,0.,4.2),(-.161,0.,4.173),v)
        focus_point=p+T@linear((.039,-.256,.727),(.107,-.752,.584),step(0.,.51,u))
        return loc,at,blend(54.,60.,v),1.206,focus_point,-.016*sin(pi*v)
    if s==13:
        loc=linear((1.38,-2.265,3.946),(.676,-2.154,3.586),v)
        at=linear((-.157,0.,3.72),(-.154,0.,3.653),v)
        return loc,at,blend(68.,72.,u),1.66,p+T@vc((-.176,-.267,.027)),.016*u
    if s==14:
        loc=q+linear((.474,-5.272,.526),(1.932,-4.274,1.534),v)
        at=q+linear((-.052,.0,.021),(.378,0.,.094),v)
        focus=q+linear((.137,-.694,.102),(.732,-.185,.306),step(.31,.96,u))
        return loc,at,blend(60.,44.,v),1.08,focus,-.055*v
    if s==15:
        # macro of detached droplets seen from above and behind
        H=vc((.963+4.89*t,.153,4.338+1.73*t-27.25*t*t))
        bubble=lenslet(t)
        at=linear(H+vc([-.05,-.03,-.13]),bubble,v)
        loc=at+linear((1.911,-1.887,1.03),(.956,-.136,.369),v)
        return loc,at,blend(73.,94.,v),blend(1.17,2.64,v),linear(H+vc([-.052,-.105,-.079]),bubble,step(.06,.576,u)),.05-.215*v
    if s==16:
        loc=linear((1.766,-5.764,.129),(.716,-4.912,.144),v)
        at=linear((1.03,.147,1.882),(1.023,.073,.868),v)
        focus=q+vc((.23,-.544,.058))
        return loc,at,blend(34.,38.,v),.574,focus,.017-.041*v
    if s==17:
        loc=linear((2.917,-2.197,.117),(2.336,-2.211,.073),u)
        at=linear((1.065,0.,.121),(1.049,0.,.078),v)
        return loc,at,blend(77.,84.,v),1.7,linear((1.12,-.188,.144),(1.091,-.164,.065),v),0.
    if s==18:
        # Track a crack through the gap in the branch
        loc=linear((1.648,-2.413,.452),(1.172,-2.494,.827),v)
        at=linear((.981,-.541,.339),(.781,-.743,.756),v)
        return loc,at,blend(65.,59.,v),2.01,at,-.083+.179*v
    if s==19:
        loc=linear((.387,-5.32,.269),(1.704,-5.193,.498),u)
        at=linear((1.182,.013,.934),(1.094,.019,.82),v)
        return loc,at,blend(37.,42.,u),.701,(.724,-.675,.673),-.012*u
    if s==20:
        loc=linear((3.14,-4.66,2.77),(3.91,-3.694,1.081),u)
        at=linear((1.228,.017,.786),(1.458,.0,.764),v)
        return loc,at,blend(41.12,45.2,u),.81,linear((1.14,-.616,.755),(1.25,-.964,.838),v),-.07+.12*v
    if s==21:
        loc=linear((.977,-5.18,.357),(-.933,-5.748,.278),u)
        at=linear((1.066,.052,.879),(1.001,.1,.986),u)
        return loc,at,blend(36.6,37.3,u),.781,(.63,-.884,.82),.018-.041*v
    if s==22:
        # the large fragment that carries the pine
        C,B,init=shard(t,0)
        at=B+linear((.107,0.,-.012),(.021,.0,.014),v)
        loc=at+linear((1.836,-2.632,.759),(.167,-.907,.177),v)
        return loc,at,blend(66.,84.,u),blend(.943,2.82,u),B,-.29*v
    raise ValueError(s)
if __name__=='__main__':
    for s,(cn,en,dur) in enumerate(SHOT):
        print(s,cn,en,dur,' | ',CUT[s]/FPS,CUT[s+1]/FPS)
