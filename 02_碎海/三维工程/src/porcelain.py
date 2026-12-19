"""Small sound sources used on several scales, from a drop to a wall.
All time codes refer to the final film. Relative levels are short window
RMS of the dry source; reflections have their own time of flight.
"""
from orchard import *
def colour(x):
    return str(x).lower()
def sq(x):return x*x
def dbedge(a,t0,k,curve):
    t=stamp(len(a))
    return times(a,db(envelope(t,*[(u-t0,v-k) for u,v in curve])))
def air(b,k,speed,source,lo,hi,L,curve,pan=.0,spatial=1.,rooms=None,n=2):
    """Continuous, gain-ridden location sound, trimmed in source time."""
    pos0=curve[0][0];end=curve[-1][0]
    a=sample(k,speed,source,end-pos0,lo,hi,False,False,n,.027,.099)
    if len(a)<ticks(end-pos0)-24:raise ValueError([k,source,speed,secs(len(a)),end-pos0])
    a=times(gain(a,L,.182),db(envelope(stamp(len(a)),*[(u-pos0,v) for u,v in curve])))
    b.put(pos0,a,None,pan,spatial,rooms)
def fall(b,sec,key,level,pan=.0,low=0.,high=890.,d=1.37,power=3.3,tail=.0,rooms=None):
    """Subtle air mass set in motion by a displacement."""
    t=grid(d)
    attack=.031*min(1.,d)
    glide=key*t+(high*.00082)*(1.-np.exp(-13.*t))
    drive=(.82*np.sin(TAU*glide)+.189*np.sin(1.998*TAU*glide+.139)
          +.064*np.sin(3.011*TAU*glide+.313))
    pulse=drive*np.exp(-t*power)*smooth(t,0.,attack)
    b.put(sec,fade(pulse,.0025,.24*d),level,pan,rooms=rooms)
def glint(b,r,sec,freq,level,pan=0.,length=1.,rooms=None,high=11711.,bass=.319,hard=.363,haze=False):
    """Inharmonic circumferential modes. Slight splitting from the size
    and eccentricity of the bowl gives the slow beating after the attack."""
    t=grid(max(.073,length*1.497))
    a=np.zeros_like(t)
    strength=r.uniform(.86,1.14)
    rings=[(.4973, .087*bass, 5.979),(.739,.14*bass,7.281),
           (1.,1.,4.014),(1.00216,.43,4.142),(1.33298,.129,7.73),
           (2.08671,.283,7.617),(2.0912,.142,6.452),(2.734,.794*hard,9.141),
           (3.5464,.196*hard,11.63),(4.081,.384*hard,17.24),(5.007,.29*hard,15.4),(6.37,.148*hard,26.2),(8.291,.123*hard,55.12)]
    for j,(m,x,k) in enumerate(rings):
        if freq*m>17600.:break
        f=m*freq*(1.+r.normal()*(.00028 if j<6 else .0018))
        v=x*r.uniform(.93,1.07)
        a+=v*np.sin((TAU*f)*t+r.uniform(.1,1.62))*np.exp((-k*strength/length)*t)
    v=filter0(r.standard_normal(len(t),dtype='f'),261.,16800.,1)*np.exp(-t*431.)
    a+=hard*1.217*v
    eff=.013 if haze else .00063
    a=fade(filter0(a,.0,high,2),eff,min(length*.36,.29))
    b.put(sec,a,level,pan,rooms=rooms,window=min(.042,length*.64))
def temple(b,r,sec,pitch,level,pan=.0,long=False):
    freq=hz(pitch)
    space={'sea':.48,'kiln':.231,'canyon':.391 if not long else .672}
    glint(b,r,sec,freq,level,pan,4.8 if long else 3.032,space,8671.,1.08,.531)
    # The transient is real porcelain, with the stable case made to sing below it
    b.take(sec-.002,'ceramic',level-6.51,pan,{'sea':.373},speed=freq/2008.,t0=.0001,dur=.117,lo=361,hi=6911,rel=.081)
    b.take(sec+.002,'bell_3_short_r01',level-12.1,pan,{'canyon':.342},speed=freq/1944.8,dur=2.732,lo=187.,hi=5231.,att=.007,rel=.71)
    glint(b,r,sec+.0612,freq*.5011,level-11.336,-pan*.641,3.711 if not long else 5.14,
          {'sea':.431},3771.,1.02,.21,True)
    # Narrow secondary echo from the other side of the sound field
    if not long:glint(b,r,sec+.239,freq*.9983,level-16.99,-pan*.877,1.332,{'sea':.274},2923.,.2,.117,True)
def identity():
    r=np.random.default_rng(7723)
    b=Desk()
    for at,pt,level,p in [(24.682,81,-26.01,-.229),(25.376,86,-27.09,-.182),
                            (36.271,81,-25.44,.267),(36.965,86,-26.89,.181),
                            (45.843,81,-25.23,-.094),(141.184,86,-30.41,.113)]:
        temple(b,r,at,pt,level,p,at>100)
    b.record('回声')
def pearl(r,hz0,d,edge=.19):
    # Swept resonance of a pinching air bubble, short brittle click at impact.
    t=grid(d)
    z=t/d
    chirp=r.uniform(.072,.267)
    theta=TAU*(hz0*t*(1+z*chirp)+.042*np.exp(-z*119.))
    a=np.sin(theta)*np.exp(-z*6.91)
    a+=.17*np.sin(theta*1.996+.26)*np.exp(-z*18.3)
    a+=.143*np.sin(theta*.523+.173)*np.exp(-z*13.1)
    s=filter0(r.standard_normal(len(t),dtype='f'),559,14873.,1)
    a+=edge*s*np.exp(-z*18.7)
    return fade(a,min(d*.094,.0022),d*.213)
def bead(b,r,at,freq,level,pan,rooms=None,d=.172,count=2):
    glug=pearl(r,freq,d)
    b.put(at,glug,level,pan,rooms=rooms,window=min(.037,d*.39))
    for j in range(count):
        tone=freq*r.uniform(1.861,4.71)
        if tone>9200:continue
        y=pearl(r,tone,d*r.uniform(.072,.51),.711)
        b.put(at+r.uniform(-.028,.086)*d/.172,y,level-r.uniform(11.7,22.94),pan+r.uniform(-.057,.057),rooms=rooms,window=.011)
def silk(b,r,at,level,pan=.0,large=1.,rooms=None):
    vel=r.uniform(.76,1.21)/large
    names=['pages','crumple','torn']
    p=int(r.choice([0,0,1,1,2]))
    off=r.uniform(.284,2.33) if p==0 else r.uniform(.113,1.31) if p==1 else r.uniform(.038,.279)
    d=r.uniform(.131,.39)*large
    k=names[p]
    b.take(at-d*.21,k,level,pan,rooms,speed=vel,t0=off,dur=d,lo=236,hi=8452.,att=d*.22,rel=d*.42)
    b.take(at-.048*large,'cloth1',level-3.79,pan,rooms,speed=vel*1.23,t0=.064,dur=.473/vel,lo=95.,hi=3454.,att=.04,rel=.211/vel)
if __name__=='__main__':identity()
