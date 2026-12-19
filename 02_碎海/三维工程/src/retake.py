"""Check the two corrected events again in the actual delivery encodes.
The reference is always the 10-bit, 4K camera cut. Seek via timestamps and
test all 84 frames of the water macro as well as both fracture landmarks.
"""
from conform import *
from continuity import inspect,verify_paths
import cv2,csv
cv2.setNumThreads(2)
STUDY=TMP/'检查'/'重拍'
STUDY.mkdir(exist_ok=True)
def read(path,start,end):
    with av.open(str(path)) as c:
        st=c.streams.video[0]
        st.thread_count=3
        if start:c.seek(int(Fraction(start,24)/st.time_base),stream=st)
        i=start
        for f in c.decode(st):
            if f.pts*st.time_base*24<start:continue
            assert f.pts*st.time_base==Fraction(i,24) and not f.is_corrupt
            yield f
            i+=1
            if i>=end:break
        assert i==end,(i,end)
def sample(f):
    x=f.planes[0]
    d=2 if f.format.name=='yuv422p10le' else 1
    y=np.frombuffer(x,dtype='<u2' if d==2 else 'u1').reshape(x.height,x.line_size//d)[:,:x.width]
    a=cv2.resize(y,(1920,960),interpolation=cv2.INTER_AREA)
    return a.astype('f')*(.25 if d==2 else 1.)
def check(key,p,first):
    peaks=inspect(p,key,15,ENTRY[15]-first)
    assert peaks[61]['scores'][127]<16.,peaks[61]
    rows=[]
    for s,n,x,y in [(15,62,905,308),(18,42,735,380),(19,32,598,503)]:
        a,b=(0,84) if s==15 else (n-9,n+10)
        og=read(HEADERS[s],a,b)
        off=ENTRY[s]-first
        frames=read(p,off+a,off+b)
        strips=[]
        for i,(ref,take) in enumerate(zip(og,frames,strict=True),a):
            l,r=sample(ref),sample(take)
            ext=np.s_[y-148:y+148,x-213:x+213]
            err=np.abs(l[ext]-r[ext])
            psnr=10.*np.log10(255.**2/max(float(np.mean(err**2)),1.e-9))
            rows.append([s,i,i+off,round(psnr,3),round(float(err.mean()),4),round(float(err.max()),4)])
            if n-1<=i<=n+1:
                q=take.to_ndarray(format='bgr24')
                scale=q.shape[1]//1920
                roi=q[(y-143)*scale:(y+191)*scale,(x-218)*scale:(x+218)*scale]
                strips.append(cv2.resize(roi,(436,334),interpolation=cv2.INTER_AREA))
        writecv(STUDY/('%s_%02d.jpg'%(key,s)),np.hstack(strips),[cv2.IMWRITE_JPEG_QUALITY,97])
        line=min((k for k in rows if k[0]==s),key=lambda a:a[3])
        print(key,'P%02d'%s,'worst local PSNR',line[3],'frame',line[1],'at event',n+off,flush=True)
        assert line[3]>28.,line
    with (STUDY/('%s.csv'%key)).open('w',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(['shot','local_frame','frame','psnr','mae','max'])
        w.writerows(rows)
    print('Water lens 127 at 62:',peaks[61]['scores'][127],flush=True)
if __name__=='__main__':
    verify_paths()
    versions={k:(v,0) for k,v in FILES.items()}
    for k,title in [('clip4k','超清'),('cliphd','修订版')]:
        versions[k]=(ROOT/'样片'/f'碎海　瓷裂水生　{title}.mp4',ENTRY[15])
    for key in sys.argv[1:] or list(versions):
        check(key,*versions[key])
