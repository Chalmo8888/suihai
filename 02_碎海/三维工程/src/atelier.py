"""Small orchestra. Measured source pitch, independent section seating,
rubato, articulation, bow and breath contours, and changing pitch within
a note. All score times include the opening 7-second sheet.
"""
from orchard import *
from ears import note
import csv
@lru_cache(None)
def keys(instrument):
    up=0 if instrument in ('harp','solo','piano') else 12
    bank=[]
    for k,m in META.items():
        if k.split('_')[0]!=instrument:continue
        pitch=m['note']
        p0=note(k.split('_')[-1])+up
        p0=p0+(pitch-p0+6.)%12.-6.
        bank.append((p0,k))
    return sorted(bank)
def pitcher(instrument,pitch):
    bank=keys(instrument)
    return min(bank,key=lambda q:abs(q[0]-pitch))
def fNote(s):
    if isinstance(s,str):return float(note(s))
    return float(s)
def hermiteSignal(a,idx):
    """Four-point, third-order fractional delay interpolation."""
    t=idx.astype('i')
    m=np.clip(t,1,len(a)-3)
    f=(idx-t).astype('f')
    if a.ndim==2:f=f[:,None]
    P=a[m-1];Q=a[m];R=a[m+1];S=a[m+2]
    x=Q+f*.5*(R-P+f*(2.*P-5.*Q+4.*R-S+f*(3.*(Q-R)-P+S)))
    x[t>=len(a)-2]=.0
    return x
def shape_sample(name,pitch,dur,offset,hn=None,drift=None,reverse=False):
    p,source=pitcher(name,pitch)
    speed=2.**((pitch-p)/12.)
    start=ticks(offset)
    count=ticks(dur)
    a=recording(source)
    if hn is None and drift is None:
        n=round(count*speed)+2
        x=rate(a[start:start+n],speed)
        return x[:count]
    idx=stamp(count)
    scale=np.full(count,0.,dtype='f')
    if hn is not None:scale+=envelope(idx,*hn)
    if drift is not None:scale+=drift
    w=speed*np.power(2.,scale/12.)
    sample0=start+np.cumsum(w,dtype='d')
    return hermiteSignal(a,sample0)
def strobe(sec,pitch,life,a=.0):
    v=grid(life)
    return np.sin(TAU*(pitch*v+a))
def fold(x,L=None,R=.0):return fade(x,L or .001,R)
# Approximate early reflections at the seats, then a common shared space
SEAT={'bass':.18,'cello':.217,'viola':-.08,'violin':-.341,'trem':-.243,'spic':.236,
      'horn':.373,'flute':-.139,'breath':-.113,'reed':.17,'solo':-.149,'harp':.278,'piano':-.116,'qin':-.114}
SECTIONS={'bass':'低音提琴','cello':'大提琴','viola':'中提琴','violin':'小提琴','trem':'小提琴颤弓','spic':'大提琴跳弓',
      'horn':'圆号','flute':'长笛','breath':'长笛气振音','reed':'单簧管','solo':'独奏小提琴','harp':'竖琴','piano':'钢琴','qin':'拟古琴'}
def pitchname(p):
    a=round(p)
    return ('C','C#','D','D#','E','F','F#','G','G#','A','A#','B')[a%12]+str(a//12-1)
def drift(t,r,vib=.011):
    rate0=r.uniform(4.01,5.781)
    u=r.uniform(.0,1.)
    v=np.sin(TAU*(rate0*t+u+.034*np.sin(6.13*t)))*vib
    v+=r.uniform(-.012,.012)*np.sin(t*3.69+2.7*u)
    v+=r.uniform(-.031,.031)*np.exp(-t*3.16)
    return v
def breathe(t,weight=1.):
    v=.511*np.sin(5.774*t+.196)+.387*np.sin(2.841*t+1.12)+.102*np.sin(10.33*t)
    return (1.+weight*.062*v)
def fhz(curve):return 440.*np.power(2.,(curve-69.)/12.)
class Score(Desk):
    def __init__(self,seed=87251,start=.0,end=END,part='乐谱'):
        super().__init__(end-start,start)
        self.r=np.random.default_rng(seed)
        self.log=[]
        self.part=part
    def logNote(self,s,kind,h,life,L,pan):
        self.log.append((round(float(s),5),kind,pitchname(h),round(h,4),round(float(life),5),round(float(L),2),round(float(pan),3)))
    def output(self,name=None):
        path=BUS/(self.part+'谱.csv')
        with path.open('w',encoding='utf-8-sig',newline='') as f:
            out=csv.writer(f)
            out.writerow(['入点 秒','声部','音高','半音','时值 秒','强度','声像'])
            out.writerows([(s,SECTIONS[inst],p,k,d,L,pan) for s,inst,p,k,d,L,pan in sorted(self.log)])
        print('Notes played',len(self.log))
        return self.record(name or self.part)
    def strike(self,at,inst,h,life,L=-35.,pan=None,edge=.43,wet=1.,rev=False,bend=None,delicate=False):
        p=fNote(h)
        low=inst=='spic'
        a,key=pitcher(inst,p)
        self.logNote(at,inst,p,life,L,SEAT[inst] if pan is None else pan)
        if at+life<self.base or at>self.base+secs(self.n):return
        start=max(.0,META[key]['start']-.004)
        x=shape_sample(inst,p,life,start,hn=bend)
        if rev:x=x[::-1]
        top=(2631.+9841.*edge) if not low else (1771.+6371.*edge)
        if delicate:top*=.612
        hp=max(24.,min(hz(p)*.611,118.))
        x=filter0(x,hp,top,2)
        soft=3 if delicate else 1
        if low:x=times(x,np.exp(-stamp(len(x))*3.33*max(.37,.6/life)))
        if rev:x=fade(x,life*.47,.092)
        else:x=fade(x,.00167*soft,min(life*.437,.59) if not low else min(life*.47,.096))
        if pan is None:pan=SEAT[inst]+self.r.uniform(-.11,.11)
        rooms={'kiln':.242*wet,'hall':.381*wet,'sea':.137*wet}
        self.put(at,x,L,pan,.67,rooms,window=.081 if not low else .047)
    def ring(self,at,inst,chord,life,L,delta=.017,touch=.56,wet=1.):
        for j,k in enumerate(chord):
            if k is None:continue
            if isinstance(k,tuple):k,dk=k
            else:dk=self.r.uniform(-1.071,.973)
            self.strike(at+j*delta,inst,k,life,L+dk,edge=touch,wet=wet)
    def bow(self,at,inst,h,d,L,pan=None,edge=.66,wet=1.,att=None,rel=None,arc=None,bend=None,offset=None,lo=None,shine=.0):
        """A section changes bow rather than looping a periodic waveform.
        d is the notated length, with some release carried beyond the beat."""
        p=fNote(h)
        r=self.r
        if pan is None:pan=SEAT[inst]+r.uniform(-.053,.053)
        self.logNote(at,inst,p,d,L,pan)
        if at+d+.8<self.base or at>self.base+secs(self.n):return
        solo=inst in ('flute','breath','solo','reed')
        wind=inst in ('flute','breath','reed')
        if att is None:att=min(d*.317,.172 if wind else .452)
        if rel is None:rel=min(.39*d,.256 if solo else .481)
        attack=max(.0117,att)
        overlap=min(attack*.31,.141)
        life=d+rel*.593+overlap
        start=at-overlap
        a,key=pitcher(inst,p)
        m=META[key]
        rate=2.**((p-a)/12.)
        skip=m['start']
        if offset is not None:skip+=offset
        elif wind:
            skip+=r.uniform(.0,.035)
        elif inst=='horn':
            skip+=r.uniform(.0,.117)
        elif inst=='trem':
            skip+=r.uniform(.017,.351)
        elif d<1.271:
            skip+=r.uniform(.127,.62)+min(m['rise']-m['start'],.97)
        else:
            skip+=r.uniform(.0,.431)+min((m['rise']-m['start'])*r.uniform(.19,.51),.781)
        remaining=(m['sec']-.23-skip)/rate
        if remaining<life and life>3.331:
            # A discreet bow change, overlapped in the natural release.
            join=max(1.36,d*.54)
            self.bow(at,inst,h,join+.047,L-.44,pan,edge,wet,att,.273,arc,bend,.0,lo,shine)
            self.bow(at+join-.121,inst,h,d-join+.167,L,pan,edge,wet,.27,rel,arc,None,.047,lo,shine)
            return
        pitchLfo=(.051 if inst=='flute' else .017 if solo else .011)
        t=grid(life)
        curve=drift(t,r,pitchLfo)
        if inst=='flute':curve*=smooth(t,.017,.659)
        if inst not in ('bass','horn'):curve+=r.uniform(-.017,.017)
        curve-=.024*smooth(t,d-.047,life)
        w=shape_sample(inst,p,life,skip,bend,curve)
        if arc is None:
            v0=r.uniform(.334,.737)*d
            shape=envelope(t,(.0,r.uniform(.63,.91)),(v0,1.),(life,r.uniform(.671,.931)),spl=True)
        else:
            shape=envelope(t,*[(z*d,g) for z,g in arc],spl=True)
        shape*=breathe(t+r.uniform(0.,2.),r.uniform(.31,1.131))
        if wind:shape*=.986+.021*np.sin(8.719*t)
        # High-frequency bow noise opens with section intensity
        hp=lo or min(154.,max(31.,hz(p)*.59))
        lp=2381.+8317.*edge
        if inst in ('bass','cello','horn'):lp*=.68
        if edge<.24:lp*=.79
        w=filter0(w,hp,lp,2)
        brighter=filter0(w,1121.,None,1)
        w+=times(brighter,(shape*.81+edge*.53-.88+shine))
        w=times(w,shape)
        w=fade(w,attack,rel)
        early=.21 if solo else .262
        late=.39 if solo else .377
        rooms={'kiln':early*wet,'hall':late*wet,'sea':(.161 if wind else .116)*wet}
        self.put(start,w,L,pan,.611 if solo else .943,rooms,window=min(.183,d*.419))
    def low(self,at,p,d,L,pan=.0,att=.291,rel=.417):
        """The nearly silent bottom octave, only for large changes of scale."""
        h=hz(fNote(p))
        t=grid(d+.117)
        x=np.sin(TAU*h*t)*.874+.17*np.sin(2.*TAU*h*t+.127)+.046*np.sin(3.*TAU*h*t)
        x*=.891+.113*np.sin(TAU*.517*t)
        self.put(at,fade(x,att,rel),L,pan)
    def hit(self,at,name,L,speed=1.,pan=.0,tail=None,hi=10837.,wet=1.,rev=False,hp=37.,attack=.001):
        rooms={'kiln':.246*wet,'hall':.423*wet,'sea':.168*wet}
        end=min(1.107,.417*tail) if tail else .316
        self.take(at,name,L,pan,rooms,speed=speed,dur=tail,hi=hi,lo=hp,att=attack,rel=end,rev=rev)
    def arc(self,at,name,L,d,vel=.862,pan=.0,hi=6681.,hp=117.,wet=1.):
        # Raw cymbal or drum reversed up to a cut, beginning under the tail.
        a=sample(name,vel,None,d,hp,hi,True,False,2,.696*d,min(.083,d*.163))
        self.put(at-secs(len(a)),a,L,pan,.85,{'hall':.416*wet,'kiln':.283*wet,'sea':.238*wet})
