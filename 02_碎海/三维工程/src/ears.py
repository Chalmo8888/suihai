"""Measure wave onset, pitch and RMS before writing a performance."""
from library import BANK
from world import *
from scipy import signal as sig
import soundfile as sf
import re,json
def peaks(x,sr,top=14):
    t=np.arange(len(x))/sr
    taper=np.minimum(1.,np.minimum(t*20.,(t[-1]-t)*20.))
    n=2**max(16,int(np.ceil(np.log2(len(x)*2))))
    x=x*np.maximum(.0,taper)
    z=np.abs(np.fft.rfft(x,n))
    p=sig.find_peaks(z,distance=max(2,int(11.*n/sr)))[0]
    p=p[p>30*n/sr]
    order=np.argsort(z[p])[::-1][:top]
    return [(round(j*sr/n,2),round(z[j]/(1.e-6+z[p].max()),3))for j in p[order]]
def analyze(src):
    a,r=sf.read(src,dtype='float32',always_2d=True)
    x=a.mean(1)
    blk=max(16,round(r*.01))
    h=x[:int(len(x)//blk)*blk].reshape(-1,blk)
    amp=np.sqrt(np.mean(h*h,axis=1))
    rms=float(amp.max());start=int(np.nonzero(amp>rms*.045)[0][0])
    start=min(start,round(len(amp)*.85))
    k=int(np.nonzero(amp[start:]>.419*rms)[0][0])+start
    crop=x[max(0,k-5)*blk:min(len(x),int(k*blk+2.677*r))]
    pp=peaks(crop,r,14)
    return dict(sr=r,channels=a.shape[1],sec=round(len(a)/r,3),rms10=round(rms,6),start=start*.01,rise=k*.01,peaks=pp)
def note(s):
    if s[-1] in '0123456789':
        key=s[:-1].replace('s','#')
        return 12*(int(s[-1])+1)+['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'].index(key)
    return float(s)
def midi(f):return 69+12.*np.log2(f/440.)
def tune(meta,p):
    p0=note(p)
    fitness=[]
    for octave in [-1,0,1,2]:
        pit=p0+12*octave
        f=440.*2**((pit-69)/12.)
        votes=0.;conf=0.
        for h,v in meta['peaks']:
            k=round(h/f)
            if k==0:continue
            err=midi(h/k)-pit
            q=v*exp(-.5*(err/.306)**2)/(k**.75)
            votes+=err*q
            conf+=q
        fitness.append((conf,pit+votes/max(1e-6,conf),pit))
    return sorted(fitness)[-1][1]
def analyze_all():
    m={}
    text=[]
    for p in sorted(BANK.iterdir()):
        if p.suffix not in ('.wav','.ogg','.mp3','.flac'):continue
        data=m[p.stem]=analyze(p)
        hz=data['peaks'][0][0]
        nt=p.stem.rsplit('_',1)[-1]
        if re.fullmatch(r'[A-G][s#]?[0-6]',nt):data['note']=round(tune(data,nt),3)
        line='%-18s %6.2f %5.2f %5.2f %5.2f %5.2f %6.3f %s'%(p.stem,data['sec'],data['start'],data['rise'],hz,midi(hz),data['rms10'],str(data.get('note','')))
        text.append(line)
    (BANK/'session.json').write_text(json.dumps(m,indent=1,ensure_ascii=False),encoding='utf8')
    (TMP/'logs'/'音色表.txt').write_text('\n'.join(text),encoding='utf8')
    print(len(m),'one-shots measured')
if __name__=='__main__':analyze_all()
