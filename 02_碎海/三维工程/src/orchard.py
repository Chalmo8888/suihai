"""A small offline sample-accurate mixing desk. Time is in the final cut,
including the prelude. Signals are floating point until the delivery stage.
"""
from timeline import *
from brush import LEAD
from library import BANK
from functools import lru_cache
from scipy import signal as sig
from scipy import ndimage as ndi
from scipy import interpolate
import soundfile as sf
import soxr
import re,json,time
SR=48000
END=int(CUT[-1]+LEAD)/FPS
T0=(LEAD+CUT)/FPS
TRACKS=ROOT/'原声'
STEMS=TRACKS/'分轨'
BUS=TMP/'音频'
for p in [BUS,STEMS]:p.mkdir(exist_ok=True)
META=json.loads((BANK/'session.json').read_bytes())
FILES={p.stem:p for p in BANK.iterdir() if p.suffix in ('.wav','.mp3','.flac','.ogg')}
TAU=2.*pi
F=np.float32
def ticks(sec):return round(sec*SR)
def secs(n):return n/SR
def grid(s):return np.arange(ticks(s),dtype='f')/SR
def stamp(n):return np.arange(n,dtype='f')/SR
def db(x):return np.power(10.,np.asarray(x,dtype='f')*.05)
def dB(x):return 20*np.log10(np.maximum(1.e-9,x))
def hz(p):return 440.*2.**((p-69.)/12.)
def rms(x):return np.sqrt(np.mean(np.square(x),dtype='d')+1.e-19)
def peak(x):return float(np.max(np.abs(x)))
def strength(a,w=.046):
    if len(a)<=2:return rms(a)
    n=min(len(a),max(2,ticks(w)))
    b=a[:len(a)//n*n].reshape(len(a)//n,n,-1)
    return max(.0000001,float(np.sqrt(np.max(np.mean(b*b,axis=(1,2))))))
def mono(a):return a if a.ndim==1 else .5*(a[:,0]+a[:,1])
def stereo(a):return a if a.ndim==2 else np.stack([a,a],1)
def times(x,a):return x*a[:,None] if x.ndim==2 else x*a
def segment(a,t0,d):
    off=ticks(t0)
    return a[off:off+ticks(d)] if d is not None else a[off:]
def gain(x,l=-18.,block=.042):
    return np.asarray(x,dtype='f')*(float(db(l))/max(.0000001,strength(x,block)))
def limitpeak(a,v=.89):
    return a*min(1.,v/max(1e-9,peak(a)))
def smooth(t,u,v):
    z=np.clip((t-u)/(v-u),0.,1.)
    return z*z*(3.-2.*z)
def envelope(t,*points,spl=False):
    x,y=np.array(points,dtype='f').T
    if spl:return interpolate.PchipInterpolator(x,y)(np.clip(t,x[0],x[-1])).astype('f')
    return np.interp(t,x,y).astype('f')
def fade(x,a=.004,r=.05):
    out=x.copy()
    if a>0:
        n=min(ticks(a),len(x))
        if n>0:out[:n]=times(out[:n],np.sin(np.linspace(0,pi*.5,n,dtype='f'))**2)
    if r>0:
        n=min(ticks(r),len(x))
        if n>0:out[-n:]=times(out[-n:],np.cos(np.linspace(.0,pi*.5,n,dtype='f'))**2)
    return out
def filter0(x,low=None,high=None,n=2):
    if low and high:mode='bandpass';a=(float(low),float(high))
    elif low:mode='highpass';a=float(low)
    elif high:mode='lowpass';a=float(high)
    else:return x
    b=sig.butter(n,a,btype=mode,fs=SR,output='sos')
    return sig.sosfilt(b,x,axis=0).astype('f')
def reson(x,f,q):
    b,a=sig.iirpeak(f,q,fs=SR)
    return sig.lfilter(b,a,x,axis=0).astype('f')
def noise(rng,t,lo=23.,hi=19000.,order=2):
    a=rng.standard_normal(len(t) if not isinstance(t,int) else t,dtype='f')
    if lo or hi:a=filter0(a,lo,hi,order)
    return a/(rms(a)+1.e-7)
def watery(r,t,stretch=4.7):
    a=noise(r,t,stretch*.31,stretch,2)
    return np.tanh(a)
@lru_cache(maxsize=32)
def recording(k):
    x,rate0=sf.read(FILES[k],dtype='float32')
    if rate0!=SR:x=soxr.resample(x,rate0,SR,quality='VHQ')
    return np.ascontiguousarray(x).astype('f')
def rate(w,factor):
    if abs(factor-1.)<.00001:return w
    return soxr.resample(w,SR*factor,SR,quality='HQ')
def sample(k,speed=1.,t0=None,dur=None,lo=None,hi=None,rev=False,one=False,n=2,att=.00042,rel=.06):
    if t0 is None:t0=max(.0,META[k]['start']-.008)
    a=recording(k)
    if one:a=mono(a)
    v=segment(a,t0,None if dur is None else dur*speed)
    y=rate(v[::-1] if rev else v,speed)
    return fade(filter0(y,lo,hi,n),att,rel)
def width(a,w):
    if a.ndim==1:return a
    s=(a[:,0]+a[:,1])*.5;d=(a[:,0]-a[:,1])*(.5*w)
    return np.stack([s+d,s-d],1)
def balance(a,pan):
    if np.ndim(pan)==0:
        if abs(pan)<.001:return stereo(a)
        q=pi*.25*(1.+max(-1.,min(1.,pan)))
        return stereo(a)*np.array([cos(q),sin(q)],'f')*1.4142135
    q=np.clip(np.asarray(pan,dtype='f'),-1.,1.)*(pi*.25)+pi*.25
    if a.ndim==2:return np.stack([a[:,0]*np.cos(q),a[:,1]*np.sin(q)],1)*1.4142135
    return np.stack([a*np.cos(q),a*np.sin(q)],1)*1.4142135
def carry(out,x,sec):
    v=ticks(sec)
    a,b=max(v,0),min(v+len(x),len(out))
    if a<b:out[a:b]+=x[a-v:b-v]
# Convolution with decorrelated early reflections and separate frequency-dependent
# RT60 bands. The anechoic signal is not included in these impulse responses.
ROOMS={
    'table':(.402,.0067,.0096,160.,11900.,.74),
    'cedar':(1.143,.0121,.0191,97.,9610.,.62),
    'kiln':(2.277,.0177,.028,111.,7761.,.54),
    'hall':(3.941,.029,.0287,102.,9781.,.41),
    'sea':(5.74,.057,.0495,74.,6551.,.319),
    'canyon':(8.756,.104,.184,119.,4921.,.418),
    'pool':(3.17,.007,.0186,41.,1816.,.377),
}
@lru_cache(None)
def impulse(room):
    rt,pre,span,hp,lp,early=ROOMS[room]
    rng=np.random.default_rng(71951+sum(ord(z) for z in room))
    t0=grid(rt*1.079+pre)
    t=np.maximum(.0,t0-pre)
    out=[]
    earlyTimes=np.sort(rng.uniform(.0,1.,34)**1.72)*max(.082,span*3.62)
    level=rng.uniform(.31,1.,len(earlyTimes))*np.exp(-earlyTimes/max(.053,span*2.98))*rng.choice([1.,-1.],len(earlyTimes))
    for ch in range(2):
        w=rng.standard_normal(len(t),dtype='f')
        # In a real space the higher frequencies die away first
        lf=filter0(w,hp,491.,2)
        mf=filter0(w,398.,2131.,2)
        hf=filter0(w,1890.,max(2031.,lp),2)
        tail=lf*1.13*np.exp(-6.627*t/rt)+mf*.897*np.exp(-7.547*t/rt)+hf*.741*np.exp(-11.476*t/rt)
        gate=smooth(t0,pre,pre+span*.641)
        tail*=gate
        tail/=np.linalg.norm(tail)
        taps=np.zeros_like(t)
        ids=np.int32(SR*(earlyTimes+pre+rng.uniform(.0,.00497,len(earlyTimes))))
        taps[ids]=level*rng.uniform(.61,1.12,len(level))
        taps=filter0(taps,hp,lp,2);taps/=np.linalg.norm(taps)
        y=tail+taps*early
        y=filter0(y,hp,lp,1)
        out.append(y/max(.0001,np.linalg.norm(y)))
    return np.stack(out,1)
def verb(w,room):
    ir=impulse(room)
    m=mono(w)
    result=np.empty((len(m),2),'f')
    for ch in range(2):
        x=m*.81+w[:,ch]*.19 if w.ndim==2 else m
        c=sig.oaconvolve(x,ir[:,ch])
        result[:,ch]=c[:len(x)]
    return result
class Desk:
    def __init__(self,sec=END,start=.0):
        self.n=ticks(sec)
        self.base=start
        self.mix=np.zeros((self.n,2),'f')
        self.send={}
    def put(self,sec,x,level=None,pan=.0,spatial=1.,rooms=None,window=.042):
        z=sec-self.base
        if z>secs(self.n) or z+secs(len(x))<0:return
        if level is not None:x=gain(x,level,window)
        if spatial!=1. and x.ndim>1:x=width(x,spatial)
        y=balance(x,pan)
        carry(self.mix,y,z)
        if rooms:
            for name,g in rooms.items():
                if name not in self.send:self.send[name]=np.zeros(self.n,'f')
                carry(self.send[name],mono(y)*g,z)
    def take(self,sec,name,level,pan=0.,rooms=None,spatial=1.,**kwargs):
        x=sample(name,**kwargs)
        self.put(sec,x,level,pan,spatial,rooms)
    def finish(self):
        for name in tuple(self.send):
            w=self.send.pop(name)
            k=np.flatnonzero(w)
            if not len(k):continue
            a=max(0,k[0]-60);b=min(self.n,k[-1]+len(impulse(name)))
            del k
            self.mix[a:b]+=verb(w[a:b],name)
        return self.mix
    def record(self,name):
        a=self.finish()
        report(a,name)
        sf.write(BUS/f'{name}.wav',a,SR,subtype='FLOAT')
        return a
def report(a,label):
    print(label,round(len(a)/SR,3),'rms %.2f peak %.2f max50ms %.1f'%(dB(rms(a)),dB(peak(a)),dB(strength(a))),flush=True)
def readbus(name):
    a,sr=sf.read(BUS/f'{name}.wav',dtype='float32')
    assert sr==SR
    return a
def veil(times,level):
    return db(np.interp(stamp(int(END*SR)),times,level))
def file24(path,w):
    a=limitpeak(w,.998)
    path.parent.mkdir(exist_ok=True,parents=True)
    sf.write(path,a,SR,subtype='PCM_24')
    print(path.name,round(peak(a),5),flush=True)
