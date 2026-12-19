"""Proof a portion or all of the stems in sync, before the print pass."""
from orchard import *
import sys
def blendbus(buses,start=.0,end=END):
    n=ticks(end-start)
    mix=np.zeros((n,2),'f')
    for term in buses:
        t=str(term).split(':')
        stem=t[0]
        g=db(float(t[1])) if len(t)>1 else 1.
        a,sr=sf.read(BUS/(stem+'.wav'),start=ticks(start),frames=n,always_2d=True,dtype='float32')
        assert len(a)==n and sr==SR
        mix+=a*g
    return mix
def play(buses,start=.0,end=END,gain=4.):
    a=blendbus(buses,start,end)
    report(a,' '.join(buses))
    for j in range(0,len(a),SR*12):
        k=a[j:j+12*SR];n=len(k)//SR
        line=k[:n*SR].reshape(n,SR*2)
        ms=np.sqrt(np.mean(line**2,axis=1))
        p=np.max(np.abs(line),axis=1)
        print('%3d'%(start+j/SR),fmt(ms),fmt(p))
    file24(BUS/'听音.wav',limitpeak(a*db(gain),.924))
def fmt(x):return ' '.join('%2d'%min(99,-round(float(dB(u)))) for u in x)
if __name__=='__main__':
    play(sys.argv[4:],float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]))
