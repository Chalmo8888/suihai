"""Sound of the brush. Velocity, pressure, stroke width and stereo position
come from the same pen paths as the photographed ink matte.
"""
from orchard import *
from brush import OPEN,CLOSE,SEA,STONE,trajectory,IMPRINT
def rub(rng,stroke,dur):
    t=grid(dur+.126)
    path=trajectory(stroke,251)
    u=np.minimum(1.,t/max(.011,dur))
    v=np.stack([np.interp(u,path[:,3],q) for q in path[:,:3].T],1)
    p=np.minimum(1.066,v[:,2]/53.).astype('f')
    angle=np.gradient(path[:,:2],axis=0)
    velocity=ndi.gaussian_filter1d(np.linalg.norm(angle,axis=1)*251.,5.)
    speed=np.interp(u,path[:,3],velocity).astype('f')/max(.043,dur)
    speed=np.clip(speed/1221.,.041,2.9)
    # Bristles bend at a turn and unload on the trailing edge
    curve=np.abs(np.gradient(np.unwrap(np.arctan2(angle[:,1],angle[:,0]))))
    turn=np.interp(u,path[:,3],ndi.gaussian_filter1d(curve,4.)).astype('f')
    curvature=np.sqrt(np.clip(turn*4.76,.0,1.))
    slip=noise(rng,t,8.,42.)*.116+noise(rng,t,52.,173.)*.051
    grit=np.clip((1.+slip),.17,1.59)
    fcurve=np.power(speed,.671)
    cap=smooth(t,.0,.0096)*smooth(t,dur+.027,dur-.019)
    pressure=(np.maximum(.0,p)**.697)*(.74+curvature*.78)
    body=(.14+.86*pressure)*cap
    low=noise(rng,t,82.,347.,2)
    med=noise(rng,t,391.,1803.,2)
    rasp=noise(rng,t,1389.,4781.,2)
    top=noise(rng,t,5867.,12692.,2)
    # Sparse impulses stand for single fibres catching the tooth of the paper
    chance=np.clip((.347+.684*pressure)*speed*.066,.0,.34)
    catches=(rng.random(len(t))<chance)*rng.standard_normal(len(t),dtype='f')
    drag=filter0(catches,1167,9638,1)
    film=reson(catches,rng.uniform(731,1221),2.473)
    grain=grit**1.967
    a=(low*.716+.31*med)*body*(.273+.471*fcurve)*grit
    a+=(.163*top+.386*rasp+.283*med)*body*(.21+.913*fcurve)*grain
    a+=cap*(1.673*drag+3.116*film)*(.413+.647*pressure)*grain
    a+=cap*low*(.037+.251*curvature)*np.sqrt(speed)
    a+=.173*reson(a,rng.uniform(361.,651.),4.33)
    # A short, relatively bass-rich touch as the belly of the brush lands
    tap=filter0(rng.standard_normal(len(t),dtype='f'),127.,821.,2)
    tap+=.11*reson(tap,584.,4.111)
    tap*=np.exp(-t*65.)*smooth(t,.0,.003)*1.372
    # A fold of cotton gives a wet brush a soft, close attack. Angular changes
    # follow the curvature of the tip, instead of a constant strip of noise.
    k='cloth'+str(rng.integers(1,5))
    tex=recording(k)
    t1=META[k]['rise']
    extent=(.302 if k in ('cloth1','cloth2') else .519)
    run=extent*rng.uniform(.783,1.034)
    q=t1-run*rng.uniform(.287,.411)
    u=np.cumsum(np.clip((1.64-curvature)*(.49+speed*.42),.16,2.43))
    u/=u[min(len(u)-1,ticks(dur))]
    gtex=np.interp((q+run*u)*SR,np.arange(len(tex)),mono(tex),left=0.,right=0.).astype('f')
    gtex=filter0(gtex,120,7391,2)
    gtex*=cap*(.481+.533*pressure)
    gtex+=.27*reson(gtex,rng.uniform(371,1149),1.963)
    flesh=gain(gtex,-6.)
    body+=(.187*tap)
    a=gain(filter0(a,94.,6323.),-14.)+flesh+tap*.15
    a+=gain(reson(catches*body*cap,rng.uniform(1629.,4337.),5.0),-31.)
    return fade(filter0(a,48.,10316.,2),.0017,.041),v[:,0].astype('f'),float(np.sum(velocity)/len(velocity))
def write(b,sec,closing,r):
    notes=CLOSE if closing else OPEN
    figure=STONE+SEA if closing else SEA
    for i,((a,end),path) in enumerate(zip(notes,figure)):
        d=end-a
        sound,x,dist=rub(r,path,d)
        level=(-40.9 if closing else -36.7)+5.22*min(1.,dist/612.)+r.uniform(-1.41,1.171)
        # Short hooks merely tick, four spreading strokes carry the sea
        # across the calligraphy, and the final dot lands in the near field.
        peakstroke=(0,1,11,12,15,18,19,21) if closing else (0,2,5,6,8)
        short=i not in peakstroke
        if short:
            weight=min(1.,max(.0,(d-.116)/.183))
            level-=((5.12 if closing else 2.66)*(1.-.53*weight))
            sound=filter0(sound,137.,3341.+2461.*weight,2)
        if i==len(notes)-1:level+=1.57
        if i in peakstroke and closing:
            offset={0:3.36,1:5.17,11:7.92,12:8.832,15:16.7,18:22.589,19:31.23,21:36.91}
            b.take(sec+a-.127,'ripples',level-4.43,-.381 if i<13 else .273,{'sea':.314,'cedar':.182},
                   speed=.563+.049*(i%5),t0=offset[i],dur=.314+d,lo=222.,hi=5321.,rev=(i in (0,11,15,19,21)),
                   att=.12+d*.27,rel=.18)
        if i==(21 if closing else 8):level+=1.25
        pan=.361*(x-(887 if closing else 1316))/(807 if closing else 446)
        b.put(sec+a-.006,sound,level,pan,rooms={'table':.247,'cedar':.104,'sea':.094})
        accent=dist>421.
        if accent:
            # The passage through air is most audible when pressure is released
            t=grid(.46+d)
            w=noise(r,t,57.,384.,2)+.216*noise(r,t,443.,1335.,2)
            z=np.clip(t/(.17+d),0.,1.)
            flutter=(.84+.136*watery(r,t,13.))
            sweep=w*flutter*np.exp(-sq((z-.77)/.269))*smooth(t,d+.33,d+.031)
            b.put(sec+a-.137,fade(sweep,.057,.17),level-4.89,float(np.mean(pan))*.891,rooms={'kiln':.31,'sea':.243})
    # Delicate flex under the first and last points
    b.take(sec+notes[0][0]-.216,'pages',-44.571,-.113,{'table':.216},speed=.612,t0=.121,dur=.359,lo=319.,hi=3389.,rel=.073)
    b.take(sec+notes[-1][1]-.127,'pages',-46.11,.193,{'table':.193},speed=.713,t0=.119,dur=.479,lo=287.,hi=4181.,rel=.162)
def sq(x):return x*x
def stampImpression(b,at,r):
    # The pad touches with a click, followed by the dead weight of the stone.
    b.take(at-.008,'wood',-23.87,.112,{'table':.211,'cedar':.173,'kiln':.061},speed=1.394,t0=0.,dur=.617,hi=1147.,lo=56.,rel=.18)
    b.take(at-.0034,'ceramic',-32.41,.16,{'cedar':.142},speed=.626,t0=.003,dur=.048,lo=331,hi=7171,rel=.033)
    b.take(at+.003,'pages',-31.391,.161,{'table':.117},speed=1.267,t0=.363,dur=.091,lo=631.,hi=9511.,rel=.048)
    t=grid(.537)
    k=r.standard_normal(len(t),dtype='f')*np.exp(-t*133.)
    p=.46*filter0(k,261.,1624.)+np.exp(-t*34.)*.097*np.sin(TAU*(237.*t-1.37*t**.5))
    p+=.061*np.sin(TAU*347.*t)*np.exp(-t*37.)
    b.put(at-.002,fade(p,.0015,.14),-28.01,.12,rooms={'cedar':.391,'table':.126})
    t=grid(1.39)
    note=np.sin(TAU*(54.95*t+.43*(1.-np.exp(-t*23.))))*np.exp(-6.49*t)*smooth(t,.0,.016)
    b.put(at-.006,fade(note,.002,.511),-25.46,rooms={'cedar':.043})
    b.take(at+.163,'wisp',-43.81,.216,{'table':.16},speed=.563,t0=.091,dur=.237,lo=586.,hi=6831.,rel=.121)
def spread(b,sec,r):
    at=sec+7.775
    # Like a wave against the other side of a sheet
    b.take(at-.593,'water1',-37.33,-.187,{'kiln':.378},speed=.682,t0=.146,dur=.634,lo=101.,hi=3831.,rev=True,att=.537)
    b.take(at-.024,'water0',-36.62,.091,{'sea':.273},speed=.784,t0=.311,dur=1.227,lo=93.,hi=6156.,att=.116,rel=.459)
    b.take(at-.661,'swish1',-33.716,-.091,{'sea':.276},speed=.419,t0=.027,dur=.914,rev=True,lo=57.,hi=1281.,att=.227,rel=.121)
    t=grid(1.581)
    v=noise(r,t,53.,171.,2)*.47+noise(r,t,172.,824.)*.38+noise(r,t,2160.,8243.)*.066
    v*=np.exp(-sq((t-.694)/.331))*smooth(t,.054,.64)
    b.put(at-.43,fade(v,.1,.34),-30.76,np.sin(t*5.34-.73)*.217,rooms={'kiln':.39})
    t=grid(1.584)
    pulse=np.exp(-t*2.46)*smooth(t,.0,.041)*np.sin(TAU*(41.21*t+.84*(1.-np.exp(-7.3*t))))
    b.put(at+.033,fade(pulse,.003,.381),-24.637,rooms={'kiln':.079})
def aurum(b,sec,r):
    """A few dull pitches of fired clay move across the stereo field. Fine
    grit is emitted from the exact gold-leaf clock of the two characters."""
    from porcelain import fall
    at=sec+7.734
    t=grid(2.674)
    pan=-.47+.97*smooth(t,.461,1.963)
    breath=.53*noise(r,t,214.,1643.)+.31*noise(r,t,1821.,9631.)
    breath+=.31*reson(breath,1713.,3.1)
    rasp=.84+.11*watery(r,t,24.)+.22*watery(r,t,4.1)
    two=np.exp(-sq((t-.638)/.332))+.937*np.exp(-sq((t-1.347)/.421))
    a=breath*rasp*two
    b.put(at-.463,fade(a,.311,.573),-39.68,pan,rooms={'hall':.731,'kiln':.224})
    # A reversed cymbal breath draws air into the last line of the character.
    b.take(at-.643,'cym',-40.24,-.2,{'hall':.361},speed=.946,t0=.034,dur=1.671,lo=1319.,hi=11716.,rev=True,att=1.241,rel=.167)
    b.take(at+.472,'swish2',-34.913,.271,{'kiln':.417},speed=.563,t0=.073,dur=.732,lo=103.,hi=5517.,rev=True,att=.386,rel=.173)
    fall(b,at+.613,55.013,-30.07,high=417.,d=1.63,power=3.76)
    def bell(p,key,db0,side,dur=1.481):
        t=grid(dur)
        h=hz(key)
        y=np.zeros_like(t)
        for n,k,v in [(1.,4.19,1.),(1.0031,5.431,.43),(2.015,8.,.21),(2.785,9.,.14)]:
            y+=v*np.sin(TAU*(h*n)*t)*np.exp(-t*k/dur)
        b.put(at+p,fade(y,.091,.496),db0,side,rooms={'sea':.58,'hall':.51})
    bell(-.092,93,-41.79,-.37)
    bell(.079,98,-45.13,-.24,1.2)
    bell(.441,86,-41.08,.103)
    bell(.683,90,-44.369,.176,1.149)
    bell(.856,93,-43.376,.323,1.214)
    pts=np.load(ART/'leaf.npy')
    for x,y,tm,typ,sx,sy,z,j in pts[::89]:
        d=r.uniform(.033,.27)
        t=grid(d)
        h=hz(r.choice([86,90,93,100,102,105,110,114]))*r.uniform(.976,1.021)
        f=np.sin(TAU*(h*t+.002*np.sin(141.1*t)))*.513
        f+=.627*noise(r,t,1132.,9912.,2)
        f+=.3*np.sin(TAU*(h*1.0091)*t+.21)
        f*=np.exp((-7.1/d)*t)
        l=-53.9-r.uniform(.0,7.933)
        b.put(sec+float(tm)+r.uniform(.007,.29),fade(f,.0027,.011),l,float(.94*(x-.49)+r.uniform(-.36,.36)),
              rooms={'kiln':.719,'hall':.573},window=.024)
def titles():
    r=np.random.default_rng(7319051)
    b=Desk()
    write(b,.0,False,r)
    write(b,float(T0[31]),True,r)
    spread(b,float(T0[31]),r)
    aurum(b,float(T0[31]),r)
    stampImpression(b,float(T0[31])+IMPRINT,r)
    b.record('纸墨')
if __name__=='__main__':titles()
