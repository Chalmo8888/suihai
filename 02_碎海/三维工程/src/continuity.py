"""Temporal screening of the droplet macro. Detect compact, high-energy
changes which are not explained by the local motion of neighbouring pixels.
The reference coordinates are derived from world-space ballistics, not
annotated by hand. This tool reads rendered video, never modifies it.
"""
from droptest import *
from beads import spray_lenses
import csv
def radiuspass(old,new,k=11):
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
    m=cv2.morphologyEx(old,cv2.MORPH_DILATE,kernel)
    l=cv2.morphologyEx(old,cv2.MORPH_ERODE,kernel)
    a=cv2.max(cv2.subtract(new,m),cv2.subtract(l,new))
    return cv2.GaussianBlur(a.astype('f'),(0,0),2.9)
def diff(old,new):
    return np.maximum(radiuspass(old,new),radiuspass(new,old))
def inspect(file,name,shot=15,offset=0):
    last=None;data=[]
    with av.open(str(file)) as c:
        stream=c.streams.video[0]
        stream.thread_count=3
        from fractions import Fraction
        if offset:c.seek(int(Fraction(offset,24)/stream.time_base),stream=stream)
        for f in c.decode(stream):
            n=f.pts*stream.time_base*24-offset
            assert n.denominator==1
            n=int(n)
            if n<0:continue
            if n>=DUR[shot]:break
            assert (last is None and n==0) or (last is not None and n==1+len(data))
            x=f.planes[0]
            d=2 if f.format.name=='yuv422p10le' else 1
            raw=np.frombuffer(x,dtype='<u2' if d==2 else 'u1').reshape(x.height,x.line_size//d)[:,:x.width]
            a=cv2.resize(raw,(960,480),interpolation=cv2.INTER_AREA)
            if d==2:a=(a>>2).astype('u1')
            a=cv2.GaussianBlur(a,(3,3),.8)
            if last is not None:
                m=diff(last,a)
                t,screen=projection(shot,n,960)
                X,vs,r,on=spray_lenses(t)
                p=screen(lenslet(t));q=screen(X)
                lowerleft=np.maximum(0,np.floor(p[:2]-p[2]*.073).astype(int))
                upperright=np.minimum((960,480),np.ceil(p[:2]+p[2]*.073).astype(int))
                x0,y0=lowerleft;x1,y1=upperright
                if x1>x0 and y1>y0:
                    H=m[y0:y1,x0:x1]
                    v,u=np.unravel_index(np.argmax(H),H.shape)
                    u+=x0;v+=y0
                    peak=m[v,u]
                else:peak=u=v=0.
                changed=np.flatnonzero(points(n)[4]!=points(n-1)[4]) if shot==15 else []
                score={}
                for i in changed:
                    cx,cy=np.rint(q[i,:2]).astype(int)
                    R=int(np.ceil(q[i,2]*r[i]*1.35))+8
                    part=m[max(0,cy-R):cy+R+1,max(0,cx-R):cx+R+1]
                    if part.size:score[int(i)]=round(float(part.max()),4)
                data.append(dict(frame=n,full=float(m.max()),center=round(float(peak),3),x=int(u*2),y=int(v*2),scores=score))
            last=a
    assert len(data)==DUR[shot]-1
    print(name,'central peaks ranked by intensity')
    for row in sorted(data,key=lambda d:-d['center'])[:6]:print(row)
    print(name,'frames of interest')
    for d in data:
        if d['scores']:print(d['frame'],d['scores'])
    with (TMP/'检查'/('局部连续性_'+name+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=data[0].keys())
        w.writeheader()
        w.writerows(data)
    return data
def strips():
    proof=PRE/'droplet'
    proof.mkdir(exist_ok=True)
    for m in (62,49,75):
        seq=[]
        for n in range(m-1,m+2):
            f=TMP/'film'/'negative'/('P15_%04d.r48'%n)
            if not f.exists() or f.stat().st_size!=3840*1920*6:break
            a=np.memmap(f,'<u2','r',shape=(1920,3840,3))
            p,q,r,d,on=points(n)
            center=2*p[:2]+[0,-113] if m==62 else 2*q[312 if m==49 else 341,:2]
            x,y=np.rint(center).astype(int)
            x=min(max(x,408),3840-408);y=min(max(y,306),1920-306)
            crop=cv2.resize(a[y-306:y+306,x-408:x+408,::-1],(480,360),interpolation=3)
            seq.append((crop>>8).astype('u1'))
            del a
        if len(seq)==3:
            fn=proof/f'lenses{m}.jpg'
            writecv(fn,np.hstack(seq),[cv2.IMWRITE_JPEG_QUALITY,97])
            print(fn)
if __name__=='__main__':
    verify_paths()
    for a in sys.argv[1:]:
        if a=='strips':strips()
        if a=='before':
            archived=TMP/'dev'/'oldImpact.mp4'
            if archived.exists():inspect(archived,'before')
            else:
                with (TMP/'检查'/'局部连续性_before.csv').open('r',encoding='utf-8-sig') as fp:
                    for row in csv.DictReader(fp):
                        if row['scores']!='{}':print(row['frame'],row['scores'])
        if a=='after':inspect(ROOT/'样片'/'碎海　瓷裂水生.mp4','after')
        if a=='master':inspect(ROOT/'镜头'/'P15.mov','master')
        if a=='rim':inspect(ROOT/'镜头'/'P14.mov','rim',14)
