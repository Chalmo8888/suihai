"""Review the change in the water and verify that the foreground seal,
framing, lettering, and time stamps are retained after the optical pickup.
Compare in 10-bit luma and also compare the title's encoded data packets.
"""
import csv,cv2
from conform import *
from deliver import packets
from morningpickup import box,changes
out=TMP/'检查'/'纸舟倒影'
cv2.setNumThreads(2)
def plane(frame):
    y=frame.planes[0]
    assert frame.format.name=='yuv422p10le'
    return np.frombuffer(y,dtype='<u2').reshape(y.height,y.line_size//2)[:,:y.width]
def crop(i):
    if i==25:return (0,566,3680,1920)
    if i==30:return (1536,764,2722,1652)
    return (1350,677,2636,1646)
def pair(a,b,dest,s,n):
    x,y,x1,y1=crop(s)
    res=[]
    for fr in (a,b):
        img=fr.reformat(format='bgr24',src_colorspace='ITU709').to_ndarray()
        box0=img[y:y1,x:x1]
        w=1060 if s==25 else 818
        res.append(cv2.resize(box0,(w,int((y1-y)*w/(x1-x))),interpolation=cv2.INTER_AREA))
    writecv(dest/f'{s:02d}_{n:04d}.jpg',np.vstack(res),[cv2.IMWRITE_JPEG_QUALITY,97])
def scan(s):
    assert s in changes
    out.mkdir(exist_ok=True,parents=True)
    p=HEADERS[s]
    old=box/p.name
    if old.samefile(p):raise RuntimeError('Before optical pickup')
    ids={25:(0,24,44,58,72,91,107),30:(0,44,89,143,167),31:(0,32,78,142,178,205,236)}[s]
    with av.open(str(old)) as a,av.open(str(p)) as b:
        for c in (a,b):
            st=c.streams.video[0]
            assert st.frames==FRAMES[s] and st.width==W and st.height==H
            st.thread_count=2
        scores=[]
        for n,(x,y) in enumerate(zip(a.decode(video=0),b.decode(video=0),strict=True)):
            assert x.pts*x.time_base==y.pts*y.time_base==Fraction(n,24)
            assert not x.is_corrupt and not y.is_corrupt
            delta=cv2.absdiff(plane(x),plane(y))
            top=delta[:int(H*.442)]
            amax=cv2.minMaxLoc(delta)
            hit=delta>25
            scores.append([n,round(float(delta.mean()),6),int(amax[1]),*amax[3],int(cv2.countNonZero(hit.astype('u1'))),round(float(top.mean()),6),int(top.max())])
            if n in ids:pair(x,y,out,s,n)
    m=np.array(scores)
    with (out/f'P{s:02d}.csv').open('w',encoding='utf8',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['frame','mad','max','x','y','change_px','upper_mad','upper_max'])
        w.writerows(scores)
    print('Compared',s,len(scores),'10-bit, upper crop max MAD',np.max(m[:,6]),'max above 44.2%',int(np.max(m[:,7])),'peak pixels changed >25',int(np.max(m[:,5])),flush=True)
    assert len(scores)==FRAMES[s] and np.max(m[:,5])>0
    if s==31:
        with av.open(str(old)) as a,av.open(str(p)) as b:
            same=np.array([memoryview(f)==memoryview(g) for f,g in zip(packets(a),packets(b),strict=True)])
            assert same.size==FRAMES[31]
            print('Final 71 frames, matching encoded packets',same[229:].sum(),'unchanged from',int(np.where(~same)[0][-1])+1,flush=True)
            assert same[229:].all()
        print('After the sea',m[229:,2].max(),flush=True)
    assert np.max(m[:,6])<.6
if __name__=='__main__':
    for i in (map(int,sys.argv[1:]) if len(sys.argv)>1 else changes):scan(i)
