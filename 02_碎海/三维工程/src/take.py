"""The floating camera. Everything here is in metres, seconds and radians.
The frame phase 'u' is normalised within one cut. The sampled subframe drives
the physics, optics and world-space tracking together.
"""
from lagoon import State,camera
from timeline import *
def height(sea,x,y):
    p=vc([[x,y]])
    uv=p.copy()
    for k in range(7):
        d=sea.displacement(uv,maxbands=1)
        uv=blend(uv,p-d[:,:2],.778)
    return d[0,2]
def mmax(x,y,r):
    z=sat(.5+.5*(x-y)/r)
    return blend(y,x,z)+z*(1.-z)*r
def ball(u,c,w):
    return exp(-((u-c)/w)**2)
def droplet(slider):
    tt=step(.149,.861,slider)
    x=.324-.024*tt+.003*sin(11.*tt)*tt
    z=.113-.098*tt
    y=(.429*(x-.319)-.335*(z+.077))/.839
    return vc([x,y,z])+normal(vc([.429,-.839,-.335]))*.0069
def macro(q,ocean):
    u=q.u
    aim=q.pos+q.rot@(droplet(q.slider)*q.L)
    v=step(.27,1.07,u)
    w=step(.52,1.,u)
    q.lens=blend(56.,44.,v)
    q.ap=blend(.0069,.032,v*v)
    d=.297*exp(2.596*(u**2.53))+.066*u
    dir0=normal(linear((.291,-.917,.091),(.487,-.834,.133),step(-.4,1.2,u)))
    V=normal(linear(q.rot@dir0,(.512,-.935,.312),v))
    axis,_=camera(V,(0,0,0),1.)
    offset=axis@vc([(.055-.108*step(.12,.637,u))*d*.54,-.011*d*step(.41,.12,u),0.])
    anchor=linear(aim+offset,q.pos+q.rot@vc([.336,-.085,.172]),w)
    q.eye=anchor+V*d
    q.target=anchor
    q.f=(np.linalg.norm(q.eye-aim)-.021+ball(u,.044,.136)*.009)*(1.-w)+w*(d-.31)
    q.roll=blend(-.17,.089,v)+.039*sin(6.*u)
def track(q,ocean):
    s=q.s;u=q.u
    v=blend(u,step(0.,1.,u),.57)
    center=q.pos
    def boom(offset,aim,lens,roll=0.,hmin=.56,ap=.024,stabilise=.29):
        d=vc(offset)
        eye=center+d
        eye[2]-=center[2]*stabilise
        if hmin>0. and d[2]<4.8:
            eye[2]=mmax(eye[2],height(ocean,*eye[:2])+hmin,.76)
        q.eye=eye
        q.target=center+vc(aim)
        q.lens=lens;q.roll=roll
        q.ap=ap
    if s==1:
        # Broadside, wet paper camber and the first glimpse of scale
        boom(linear((3.541,-5.143,2.021),(1.046,-8.13,.836),v),
             linear((.305,-.22,.13),(.971,.048,.554),v),blend(41.,34.5,v),
             .074*cos(.76+u*pi*1.15)+.023*sin(12.*u),.62,.029)
    if s==2:
        # Push right alongside the hull. An intentionally near-surface view.
        boom(linear((-3.628,-6.211,1.241),(-.104,-4.375,.524),v),
             linear((.868,.03,.64),(.391,.0,.266),v),blend(31.4,29.2,u),
             -.039+.075*sin(u*6.4),.381,.021)
    if s==3:
        boom(linear((-2.11,-9.312,1.22),(1.376,-14.54,2.18),v),
             linear((1.43,1.26,1.42),(1.83,.0,2.87),v),blend(30.5,28.7,v),
             -.035+.026*sin(3.*u),.77,.016)
    if s==4:
        # Follow the turn behind the bow, through a fan of spray.
        boom(linear((.48,-6.684,2.187),(3.89,-4.376,4.36),v),
             linear((.392,.086,.299),(.263,-.651,.186),v),blend(48.,39.,v),
             .026-.211*step(.08,.96,u),.67,.029)
    if s==5:
        boom(linear((-5.523,-2.854,2.108),(-4.675,-7.683,1.22),v),
             linear((1.861,.991,1.217),(1.428,1.826,1.237),v),blend(28.,31.4,v),
             -.072*cos(4.35*u),.72,.036)
    if s==6:
        boom(linear((4.64,-9.19,2.077),(-.956,-7.256,1.847),v),
             linear((.323,.0,1.121),(.594,.0,.989),v),blend(33.9,31.,v),
             .047*sin(4.86*u),.814,.031)
    if s==7:
        # Seen from the gull's height, the track has become an arc.
        d=linear((2.416,-7.493,11.17),(7.536,-2.93,40.642),v)
        boom(d,linear((-.42,-1.183,.0),(-1.096,-7.981,-.185),v),blend(40.,34.,v),
             -.19-.51*v,0.,.034)
    if s==8:
        boom(linear((4.653,-8.545,3.16),(2.041,-5.282,.833),v),
             linear((.164,.011,1.14),(-.117,.0,.598),v),blend(37.6,32.2,v),
             .031-.428*step(.352,1.,u),.633,.023)
    if s==9:
        boom(linear((2.16,-4.344,.609),(-3.321,-5.16,1.964),v),
             linear((-.355,.011,.202),(.202,.1,.34),v),blend(32.6,36.8,u),
             -.398+.297*v,.293,.037)
    if s==10:
        d=linear((-3.321,-5.16,1.964),(.01,-4.483,12.63),v)
        d[0]-=.486*sin(pi*u)*step(.68,.0,u)
        d[2]+=3.397*u**47
        boom(d,linear((.202,.1,.34),(.0,.0,.0),v),blend(36.8,49.,v),
             -.101+.284*v,0.,.037,.29*(1.-v))
def take(s,u):
    if s>=23:
        from morning import dawn
        return dawn(s,u)
    q=State(s=s,u=u)
    q.rig=track
    v=blend(u,step(.0,1.,u),.34)
    if s==0:
        q.rig=macro
        q.tm=26.034+.186*u+.381*u**3
        q.x=-.422+.382*u
        q.heading=.039+.099*v
        q.sun=(-.177,.936,.359)
        q.strength=.713
        q.slider=.01+1.08*step(.02,.786,u)
        q.shutter=.382;q.neon=.834
        q.rain=.257*step(.47,.983,u)
        q.fade=step(-.006,.103,u)
        q.ev=-.438+.497*v
    if s==1:
        q.tm=26.24+2.62*u
        q.x=-1.683+3.433*u;q.y=-.341+.522*u
        q.heading=.139+.079*sin(5.52*u)
        q.sun=(-.25,.918,.296);q.cover=.027
        q.ev=.129
        q.rain=.64
        q.mist=.714
    if s==2:
        q.tm=32.637+3.294*u
        q.x=-1.671+3.461*u;q.y=.33-.491*u
        q.heading=.152-.176*v
        q.sun=(-.234,.925,.279);q.cover=.053
        q.strength=1.133;q.rain=1.08
        q.ev=.113
        q.mist=.632
    if s==3:
        q.tm=25.258+2.612*u
        q.x=-1.61+3.63*u;q.y=-.29+.591*u
        q.heading=.221-.074*v
        q.sun=(-.32,.958,.427);q.cover=.079;q.mist=.723
        q.wall=(-24.364,-7.145,38.32,13.514);q.wallAz=.265-.018*u
        q.strength=.917
        q.rain=.758
    if s==4:
        q.tm=28.626+1.948*u
        q.x=-1.491+2.881*u;q.y=.13+.317*sin(3.4*u)
        q.heading=.32-1.877*step(.12,.97,u)
        q.sun=(-.23,.98,.458)
        q.wall=(.13,-24.173,39.,24.4);q.wallAz=.631-.124*u
        q.strength=1.03;q.rain=.852
    if s==5:
        q.tm=12.345+2.39*u
        q.x=-1.6+3.2*u;q.y=-.637+.761*u
        q.heading=.336+.146*sin(5.*u)
        q.sun=(.043,.95,.394);q.cover=.056
        q.wall=(-28.,-5.86,39.,14.132);q.wallAz=-.086-.166*v
        q.strength=1.01;q.rain=.965
    if s==6:
        q.tm=18.829+2.816*u
        q.x=-2.129+4.37*u;q.y=-.698+.761*u
        q.heading=.26-.43*v
        q.sun=(-.328,.916,.368);q.cover=.096
        q.wall=(21.56,-13.122,42.612,16.453);q.wallAz=1.066-.196*u
        q.mist=.691
        q.strength=.972;q.rain=.692
    if s==7:
        q.tm=24.729+2.066*u
        th=.547-.696*u;radius=8.31
        q.x=-radius*sin(th);q.y=-radius*(1.-cos(th))
        q.heading=th
        q.sun=(.26,.95,.31);q.cover=.114
        q.wall=(0.,-8.31,32.61,12.05);q.wallAz=.39
        q.arc=radius;q.arcAge=5.21+.872*u
        q.strength=.773;q.rain=.557
    if s==8:
        q.tm=26.294+1.62*u
        q.x=-.93+2.033*u;q.y=-.123+.277*u
        q.heading=.088+.14*v
        q.sun=(-.484,.921,.389);q.cover=.144;q.mist=.548
        q.wall=(-3.244,-23.65,37.023,13.16);q.wallAz=.686-.031*u
        q.burst=.83*ball(u,.581,.021)+.36*ball(u,.642,.046)+.97*ball(u,.907,.072)
        q.strength=.977+.207*v;q.rain=.891+v*.24
    if s==9:
        q.tm=27.853+.441*(1.-(1.-u)**3.4)+.083*u
        q.x=1.062+.714*v;q.y=.167+.203*v
        q.heading=.194-.272*v
        q.sun=(-.31,.938,.268);q.cover=.083
        q.wall=(-3.244,-23.65,37.023,13.16);q.wallAz=.655
        q.burst=1.16*exp(-u*6.4);q.mist=.61
        q.strength=1.155;q.rain=.824
        q.heave=1.176*step(-.129,.543,u)
        q.pitch=-.282*step(.023,.732,u)
        q.bank=.304*v
        q.flurries=step(-.23,.17,u)
    if s==10:
        q.tm=28.377+.086*u+.197*u*u
        q.x=1.776+.22*v;q.y=.371+.184*v
        q.heading=-.078-.204*v
        q.sun=linear((-.31,.938,.268),(.187,.956,.267),v);q.cover=.083-.055*v
        q.wall=(-3.244,-23.65,37.023,13.16);q.wallAz=.655
        q.strength=1.155-1.058*step(.074,1.036,u);q.rain=.824*(1.-v)
        q.mist=.61*(1.-step(.55,.967,u))
        q.heave=1.176*(1.-step(.021,.87,u))
        q.pitch=-.282*(1.-v);q.bank=.304*(1.-v)
        q.flurries=1.-step(.083,.82,u)
    if s>0:q.slider=1.
    q.stabilise=not bool(os.environ.get('RAW_STEADY')) and (ART/'gimbal.npz').exists()
    return q
