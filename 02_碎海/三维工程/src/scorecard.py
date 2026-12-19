"""Working cue sheet and 960-PPQ edit guide exported from the note tables."""
from orchard import *
import csv,struct
from collections import defaultdict
from console import MX
GM=[
 ('拟古琴',107),('竖琴',46),('钢琴',0),('长笛',73),('长笛气振音',73),
 ('单簧管',71),('圆号',60),('独奏小提琴',40),('小提琴',48),('小提琴颤弓',44),
 ('中提琴',41),('大提琴',42),('大提琴跳弓',45),('低音提琴',43)]
def vlq(x):
    assert 0<=x<0x10000000
    b=[x&127];x>>=7
    while x:b=[128|(x&127)]+b;x>>=7
    return bytes(b)
def packet(key,value):
    s=value.encode('utf8')
    return bytes([255,key])+vlq(len(s))+s
def chunk(tag,data):
    return tag+struct.pack('>I',len(data))+data
ppq=960
def mt(t):return round(float(t)*ppq*2.)
def track(events):
    last=0
    streams=[]
    for when,order,data in sorted(events):
        streams.append(vlq(when-last)+data);last=when
    streams.append(vlq(mt(END)-last)+b'\xff\x2f\x00')
    return chunk(b'MTrk',b''.join(streams))
def voices(vs,name,prog,ch):
    notes=sorted(vs[name])
    avg=float(np.mean([q[4] for q in notes]))
    e=[(0,-6,packet(3,name)),(0,-5,bytes([0xc0+ch,prog])),(0,-4,bytes([0xb0+ch,10,round(64.+avg*63.)]))]
    last=[None]*128
    for t,d,key,db0,pan in notes:
        v=int(np.clip(round(68+2.71*(db0+34)),14,119))
        idx=last[key]
        a=mt(t);b=mt(t+d)
        if idx and e[idx][0]>=a:
            e[idx]=(a-1,1,e[idx][2])
        e.append((a,2,bytes([144+ch,key,v])))
        last[key]=len(e)
        e.append((b,1,bytes([128+ch,key,0])))
    return track(e)
def timecode(t):
    f=round(t*FPS)
    return '%02d:%02d:%02d:%02d'%(f//(3600*FPS),f//(60*FPS)%60,f//FPS%60,f%FPS)
def build():
    markers=[(0,-8,packet(3,'碎海')),(0,-7,b'\xff\x51\x03\x07\xa1\x20'),(0,-6,b'\xff\x58\x04\x04\x02\x18\x08'),(0,0,packet(6,'序　海'))]
    for i,(name,*_) in enumerate(SHOT):markers.append((mt(T0[i]),1,packet(6,'%02d　%s'%(i,name))))
    tracks=[track(markers)]
    va=defaultdict(list)
    csvrows=[]
    for source in MX:
        with (BUS/f'{source}谱.csv').open(encoding='utf-8-sig') as f:
            r=csv.reader(f)
            next(r)
            for tm,name,note,k,d,L,pan in r:
                q=float(tm)
                ix=np.searchsorted(T0,q,side='right')-1
                s=('序　海' if ix<0 else '%02d　%s'%(ix,SHOT[ix][0]))
                csvrows.append((q,timecode(q),s,source,name,note,k,d,L,pan))
                va[name].append((q,float(d),round(float(k)),float(L),float(pan)))
    with (TRACKS/'碎海　分声部乐谱.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['入点秒','正片时码','镜头','乐组','声部','音名','半音','时值秒','合成电平','声像'])
        w.writerows(sorted(csvrows))
    assert set(va.keys())==set(dict(GM))
    for ch,(name,pr) in enumerate(GM):tracks.append(voices(va,name,pr,ch+(ch>=9)))
    data=chunk(b'MThd',struct.pack('>HHH',1,len(tracks),ppq))+b''.join(tracks)
    (TRACKS/'碎海　音高与入点.mid').write_bytes(data)
    print(len(va),'pitched sections,',len(csvrows),'notes,',len(data),'bytes')
if __name__=='__main__':build()
