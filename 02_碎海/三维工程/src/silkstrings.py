"""A sympathetic sliding silk string for the paper boat.
Displaced-string partials with light stiffness, an inharmonic bridge and a
left-side slip/skate layer. A harp transient contributes the nail attack.
This is a designed timbre, not a recording of a guqin performer.
"""
from atelier import *
def qin(b,at,k,d,L,pan=None,slide=None,vib=.061,edge=.54,wet=1.,fan=0,vel=.0):
    r=b.r
    if pan is None:pan=SEAT['qin']+r.uniform(-.087,.083)
    p=fNote(k)
    b.logNote(at,'qin',p,d,L,pan)
    if at+d<b.base or at>b.base+secs(b.n):return
    t=grid(d)
    pl=r.uniform(.091,.173)
    slide0=(r.uniform(.048,.127)+vel)*np.exp(-38.1*t)
    if slide:
        pts=list(slide)
        if pts[0][0]>.0:pts=[(.0,.0)]+pts
        slide0+=envelope(t,*pts,spl=True)
    delay=r.uniform(.193,.357)
    vibRate=r.uniform(3.61,4.31)
    mixed=np.sin(TAU*(vibRate*t+.133*np.sin(3.62*t)+r.random()))
    slide0+=vib*mixed*smooth(t,delay,delay+.343)*(.74+.26*np.sin(4.238*t))
    slide0+=.0137*np.sin(3.213*t+r.random())-.0138
    phi=np.cumsum(fhz(p+slide0)/SR,dtype='d')
    w=np.zeros_like(t)
    stiff=.0000267*2.**((50.-p)/32.)
    contact=r.uniform(.062,.133)
    spread=r.uniform(.73,1.23)
    for h in range(1,33):
        f=hz(p)*h
        if f>13476.:break
        freq=h*np.sqrt(1.+stiff*h*h)
        choice=sin(pi*h*pl)*sin(pi*h*contact)
        x=choice/(h**(1.205-.41*edge))
        if fan:x*=1. if h%fan==0 else .097
        body=(.39+.53*exp(-((f-184.)/117.)**2)+.35*exp(-((f-463.)/157.)**2)
                +.57*exp(-((f-689.)/148.)**2)+.29*exp(-((f-1297.)/221.)**2))
        env=np.exp(-(.831+.217*h+.017*h*h)*spread*t)
        phase=.038*r.normal()
        # Two bridge polarisations drift in and out of phase after release.
        mode=np.sin(TAU*(freq*phi+phase))+.218*np.sin(TAU*(freq*1.0013*phi+.064))
        w+=x*body*env*mode.astype('f')
    w*=smooth(t,0.,.0047)
    nail=noise(r,t,811.,7616.,2)*np.exp(-t*161.)
    belly=noise(r,t,82.,472.,2)*np.exp(-t*93.)
    w+=gain((.341+.373*edge)*nail+.841*belly,float(dB(strength(w)))-14.)
    core=(.871*w+.282*reson(w,107.,2.)+.39*reson(w,213.,3.4)
          +.314*reson(w,476.,5.1)+.493*reson(w,1248.,4.33))
    core=filter0(core,43.,3811.+edge*5461.,1)
    core=fade(core,.001,min(d*.31,.77))
    rooms={'table':.141*wet,'kiln':.302*wet,'hall':.323*wet,'sea':.271*wet}
    b.put(at,core,L-1.77,pan,rooms=rooms,window=.081)
    # A physical harp pizzicato gives the otherwise idealised string a
    # contact noise and many irregular, quickly damped high harmonics.
    a,k0=pitcher('harp',p)
    s0=max(.0,META[k0]['start']-.004)
    h=shape_sample('harp',p,d,s0,drift=slide0)
    h=filter0(h,113.,2831.+4713.*edge,2)
    z=stamp(len(h))
    h=fade(times(h,np.exp(-z*(1.333 if slide else .743))),.001,min(d*.417,.49))
    b.put(at-.0041,h,L-(8.77 if fan else 3.73),pan-.078,.61,rooms)
    if slide:
        # A moving finger excites friction and the body of the instrument.
        speed=ndi.uniform_filter1d(np.abs(np.gradient(slide0))*SR,size=ticks(.011))
        rubbing=noise(r,t,181.,1341.,2)*.931+noise(r,t,1931.,6611.,2)*.48
        rubbing+=reson(rubbing,393.,6.91)*.621
        rubbing*=np.minimum(.93,speed/14.)**1.417*smooth(t,.071,.163)*np.exp(-t*.864)
        b.put(at,fade(rubbing,.063,.169),L-27.31,pan+.093,rooms={'table':.331,'kiln':.393})
def gossamer():
    s=Score(end=13.)
    qin(s,.321,50,3.89,-22.49,slide=[(.173,.0),(.714,2.071),(1.613,1.944),(2.621,-.036)],vib=.148)
    qin(s,2.132,57,4.,-25.71,edge=.33)
    qin(s,3.971,62,3.79,-26.33,edge=.83,fan=2)
    qin(s,4.627,64,3.31,-26.37,edge=.61)
    qin(s,4.967,67,2.45,-25.31,slide=[(.013,-1.47),(.217,.017),(.389,-.063),(.63,.019),(1.183,-2.356)])
    qin(s,6.163,57,2.67,-26.61,slide=[(.33,.0),(.619,3.31),(1.41,2.97)])
    qin(s,7.933,45,4.7,-23.81,edge=.54)
    qin(s,9.317,50,3.37,-25.611,edge=.41,fan=2)
    s.record('试弦')
if __name__=='__main__':gossamer()
