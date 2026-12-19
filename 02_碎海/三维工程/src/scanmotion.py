"""Moving-picture QC, independent of the 3D animation data.

Compensate inter-frame displacement in each direction, allow a narrow margin
around occlusions, then find compact contrast changes that cannot be tracked.
Review candidates in 3-frame strips, never interpolate or change the movie.
"""
from conform import *
import cv2, csv
from collections import deque
cv2.setNumThreads(2)
width=864
height=432
grid=np.indices((height,width),dtype=np.float32)[::-1].transpose(1,2,0).copy()
kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
def image(f):
    x=f.planes[0];d=2 if f.format.name=='yuv422p10le' else 1
    a=np.frombuffer(x,dtype='<u2' if d==2 else 'u1').reshape(x.height,x.line_size//d)[:,:x.width]
    q=cv2.resize(a,(width,height),interpolation=cv2.INTER_AREA)
    if d==2:q=(q>>2).astype('u1')
    return cv2.GaussianBlur(q,(3,3),.71)
def describe(im):
    small=cv2.resize(im,(width//2,height//2),interpolation=cv2.INTER_AREA)
    return im,small,cv2.erode(im,kernel),cv2.dilate(im,kernel)
def unmatched(im,mate,dis):
    flow=dis.calc(im[1],mate[1],None)
    field=grid+cv2.resize(flow,(width,height),interpolation=cv2.INTER_LINEAR)*2.
    def bounds(low,high):
        return cv2.max(cv2.subtract(im[0],high),cv2.subtract(low,im[0]))
    def shift(a):
        return cv2.remap(a,field,None,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    static=bounds(mate[2],mate[3])
    moved=bounds(shift(mate[2]),shift(mate[3]))
    e=cv2.min(static,moved)
    e[:8]=0;e[-8:]=0;e[:,:8]=0;e[:,-8:]=0
    return cv2.blur(e.astype('f'),(11,11))
def inspect(path,first,idx):
    out=TMP/'检查'/('运动_'+idx)
    out.mkdir(exist_ok=True)
    dis=cv2.DISOpticalFlow_create(0)
    rows=[]
    peak={}
    last=deque(maxlen=3)
    def key(matrix):
        _,score,_,(x,y)=cv2.minMaxLoc(matrix)
        return round(score,2),x,y
    with av.open(str(path)) as f:
        st=f.streams.video[0];st.thread_count=3
        for r,frame in enumerate(f.decode(st)):
            g=r+ENTRY[first]
            s=int(np.searchsorted(CUT,g-LEAD,side='right'))-1
            n=g-ENTRY[s]
            if n==0:last.clear()
            last.append(describe(image(frame)))
            if len(last)<3:continue
            a,b,c=last
            back=unmatched(b,a,dis)
            fwd=unmatched(b,c,dis)
            burst=key(np.minimum(back,fwd))
            one=key(np.maximum(back,fwd))
            rows.append([s,n-1,*burst,*one])
            def record(label,item):
                m,x,y=item
                k=(s,label)
                if k not in peak or peak[k][0]<m:
                    mid=int(np.clip(y,64,height-64));left=int(np.clip(x,103,width-103))
                    p=np.hstack([j[0][mid-64:mid+64,left-103:left+103] for j in (a,b,c)])
                    peak[k]=(m,n-1,x,y,p)
            record('one',one);record('burst',burst)
            if r%300==0:print('motion',r,s,n,flush=True)
    with (out/'检测.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f)
        w.writerow(['镜头','段内帧','双向差','横','纵','单向差','横','纵'])
        w.writerows(rows)
    table=np.array(rows)
    for s in sorted(set(table[:,0].astype(int))):
        views=[]
        for k,j in [('one',5),('burst',2)]:
            m,n,x,y,p=peak[(s,k)]
            subset=table[table[:,0]==s,j]
            r=m/max(1.,float(np.percentile(subset,90)))
            if m>=18. or r>2.4:
                print('candidate',s,k,'frame',n,'peak',m,'ratio',round(r,2),'at',x,y,flush=True)
            views.append(p)
        writecv(out/('check_%02d.png'%s),np.vstack(views))
    print('Done',idx,len(rows),flush=True)
if __name__=='__main__':
    cmds={
      'impact':(ROOT/'样片'/'碎海　瓷裂水生　修订版.mp4',15),
      'closing':(ROOT/'样片'/'碎海　片尾定稿.mp4',30),
      'film':(FILES['4k'],-1)}
    for key in sys.argv[1:] or ['film']:inspect(*cmds[key],key)
