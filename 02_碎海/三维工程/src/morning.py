"""From the broken branch to the end of the sky."""
from timeline import *
from lagoon import State
def dive(q,o):
    from negative_space import filmframe
    O,T,t,D,lens=filmframe()
    u=q.u
    v=step(.087,.727,u)
    a=step(.13,.54,u)
    b=step(.406,.971,u)
    wave=step(.53,1.,u)
    # Ballistic glide into the interior of a brushstroke
    X=-.116*step(.0,.438,u)+.129*sin(u*pi)*v-.973*wave
    Y=-D+16.461*(.347*u+.654*u**1.37)
    Z=.169*a+5.331*wave**1.79
    tilt=.021*a+.345*step(.302,.735,u)+.657*wave
    # Turn with the wave until the refracted reflection meets the first
    # narrow streak of sun on the far side of the water surface.
    pass_sun=step(.797,1.047,u)
    yaw=.073*sin(8.1*u)*v+.196*b+.336*pass_sun
    tilt+=.061*pass_sun
    # Continue the underwater exposure for the first part of the rising
    # crane. Approach the rough surface from below without crossing it.
    Z+=1.869*step(1.,1.224,u)
    q.eye=vc([X,Y,Z])
    q.target=q.eye+vc((sin(yaw)*cos(tilt),cos(yaw)*cos(tilt),sin(tilt)))
    q.roll=.057*a+.265*sin(7.528*u)*b
    q.lens=blend(lens,24.6,step(.04,.772,u))
    q.ap=blend(.127,.027,step(.03,.39,u))+.013*step(.61,.978,u)
    q.f=blend(max(.94,-Y-.551),5.231,step(.364,.779,u))
    # Match velocity too. The last in-room sample has moved into this
    # coordinate system. Its speed and angular velocity run out gradually.
    n=u*DUR[23]+.5
    taper=max(.0,1.-n/26.)**2
    if taper>.0:
        off=vc([-.0728*n,.0657*n+.043,-.0474*n])*taper
        old=q.target-q.eye
        q.eye+=off
        q.target=q.eye+normal(old+vc([.00683*n,.0,.00478*n])*taper)
        q.roll-=.004761*n*taper
        q.lens+=.213*n*taper
        q.f+=.619*taper-off[1]
    q.sun=normal(vc([.217,.553,.94]))
def dawn(s,u):
    q=State(s=s,u=u,day=1)
    q.rain=.0;q.strength=.674
    q.sun=(.166,1.,.079)
    q.shutter=.457
    if s==23:
        q.tm=3.142*u
        q.strength=2.61
        q.showBoat=0
        q.rig=dive
        q.ev=-.08+.14*step(.18,.61,u)
        q.neon=.87+.341*step(.49,.83,u)
        return q
    q.rig=crane
    q.slider=1.
    v=blend(u,step(.0,1.,u),.397)
    dt=(CUT[s]-CUT[24]+DUR[s]*u)/FPS
    q.tm=11.626+dt*.913
    q.wind=.87
    q.heading=1.287
    q.neon=1.061
    q.ev=-1.071
    q.strength=.848
    q.mist=1.
    if s==24:
        q.showBoat=0
        q.x=-4.+10.*v;q.y=5.+13.*v
        q.sun=(.170,1.,.084)
        q.ev=-.93-.26*v
        q.mist=1.13+.517*(1.-u)
        q.curtain=step(.01,.73,u)
    if s==25:
        q.x=-3.375+1.941*u;q.y=-15.613+4.073*u
        q.heading=1.054+.284*v
        q.sun=(.376,1.,.081);q.strength=.73
        q.ev=-.907;q.mist=.817
    if s==26:
        q.x=-1.433+.791*u;q.y=-11.54+5.794*u
        q.showBoat=0
        q.sun=(.026,1.,.147);q.ev=-.963
        q.mist=.917
    if s==27:
        q.x=-.64+1.237*u;q.y=-5.74+14.117*u
        q.heading=1.332+.19*sin(pi*u)
        q.sun=(.141,1.,.089);q.mist=.893
        q.ev=-1.084
    if s==28:
        q.x=.598+3.074*u;q.y=8.385+9.679*u
        q.heading=1.189-.031*v
        q.sun=(.166,1.,.093+.021*v);q.strength=.689
        q.mist=.936;q.ev=-1.247
    if s==29:
        q.x=3.672+2.148*u;q.y=18.071+5.871*u
        q.L=3.131+.571*v
        q.heading=1.129-.241*v
        q.sun=(.191,1.,.061);q.mist=.942
        q.strength=.732;q.ev=-1.127
    if s in (30,31):
        t=u if s==30 else 1.+u*DUR[31]/DUR[30]
        q.x=3.201*t+.411;q.y=11.187*t+2.18
        q.heading=1.27+.173*step(.15,1.23,t)
        q.sun=(-.028,1.,.061+.019*t)
        q.mist=.312
        q.strength=.593
        q.ev=-1.151
        q.wide=1
    return q
def crane(q,o):
    s=q.s;u=q.u
    v=blend(u,step(.0,1.,u),.544)
    def look(at,eye,lens,roll=.0,ap=.02,focus=None):
        q.target=vc(at);q.eye=vc(eye)
        q.lens=lens;q.ap=ap;q.roll=roll
        q.f=float(np.linalg.norm(q.eye-vc(q.pos if focus is None else focus)))
    if s==24:
        eye=linear((-8.64,4.71,.831),(-.49,18.41,11.44),v)
        at=linear((-.746,29.614,2.186),(.214,51.27,8.177),v)
        look(at,eye,blend(37.,32.,v),-.047*(1.-v),.032,(-8.12,28.3,6.41))
    if s==25:
        center=q.pos
        relative=linear((1.863,-.314,.471),(4.478,-3.864,1.532),v)
        eye=center+relative
        aim=center+linear((.473,.568,.151),(.12,.369,.279),v)
        q.lens=blend(53.,41.,v)
        focus=center+q.rot@linear((.814,-.113,.142),(.17,-.077,.16),step(.134,.91,u))
        look(aim,eye,q.lens,.017-.031*v,.035,focus)
    if s==26:
        at=linear((-8.51,-1.93,8.477),(-10.236,-.527,13.455),v)
        eye=linear((-2.041,-20.791,4.682),(-6.867,-15.642,12.726),v)
        focus=linear((-9.579,-2.638,7.82),(-10.21,-.841,13.526),step(.217,.703,u))
        look(at,eye,blend(37.,45.,v),.017*sin(4.71*v),.052,focus)
    if s==27:
        center=q.pos
        eye=center+linear((.843,-11.273,2.581),(-.283,-5.73,1.247),v)
        aim=center+linear((.746,4.47,1.753),(.538,3.321,1.021),v)
        look(aim,eye,blend(19.4,25.,u),.013-.013*v,.019)
    if s==28:
        center=q.pos
        eye=center+linear((2.734,-5.612,.483),(-1.991,-8.773,2.136),v)
        aim=center+linear((.201,.421,.461),(.666,1.721,.772),v)
        look(aim,eye,blend(46.,43.,v),.0,.041)
    if s==29:
        eye=linear((-.547,-4.721,4.572),(-3.947,-30.41,15.37),v)
        at=linear((1.61,19.363,2.488),(-.946,10.54,8.246),v)
        look(at,eye,blend(33.62,25.95,u),.0,.039,(.0,4.662,6.844))
    if s in (30,31):
        t=u if s==30 else 1.+u*DUR[31]/DUR[30]
        eye=linear((-1.411,-14.67,2.771),(-2.84,-24.66,3.41),t*.731)
        aim=linear((.597,6.37,1.37),(3.616,17.961,1.323),t*.727)
        if s==31:
            # Let the real boat continue through the unpainted interval between
            # the two central strokes without shifting the screen-space mark.
            aim[0]+=.0523*(aim[1]-eye[1])*step(.0,.377,u*DUR[31]/276.)
            aim[2]+=.0081*(aim[1]-eye[1])*step(.0,.453,u*DUR[31]/276.)
        look(aim,eye,blend(45.,42.,min(t,1.)),.0,.036)

