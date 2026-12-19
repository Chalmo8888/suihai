"""Inspect lighting on the same material points as they pass from the sea to the room.
Nothing from this diagnostic enters the negative. All taps are in paper coordinates.
"""
import harbour as h
from timeline import *
from conform import HEADERS
import cv2,csv
cv2.setNumThreads(2)
CHECK=TMP/'检查'/'退镜'
CHECK.mkdir(exist_ok=True)
def probes():
    # Four hem lines on each side and small triangles high on the raised central fold.
    groups=[]
    for v,s,k in foldpattern():
        if k==2:
            t,u=np.mgrid[.04:.76:17j,.12:.88:17j]
            a=v[np.argmax(v[:,2])]
            b,c=v[np.argsort(v[:,2])[:2]]
            groups.append((a*(1.-t[:,:,None])+t[:,:,None]*(u[:,:,None]*b+(1.-u[:,:,None])*c)).reshape(-1,3))
        if k==1 and len(v)==4 and np.min(v[:,2])>.056:
            t,u=np.mgrid[.07:.93:37j,.22:.78:5j]
            t=t[:,:,None];u=u[:,:,None]
            points=(1.-u)*(v[0]*(1.-t)+v[1]*t)+u*(v[3]*(1.-t)+v[2]*t)
            groups.append(points.reshape(-1,3))
    return np.concatenate(groups)
def trace(n,p,old=False):
    if old and n<84:
        W,d,l,ap,q,A=h.before(n)
        a=(q.pos+p@q.rot.T*q.L-q.eye)@A
    else:
        g=h.capture(n)
        t,C,Q=h.pose(n)
        a=(C+p@Q.T*.1-g['eye'])@g['rot']
        l=g['lens']
    return h.screen(a)*l*np.array([1,-1])+[1920.,960.]
def source(trial=False,old=False):
    if trial:
        for n in range(h.FIRST,h.END):yield n,readcv(PRE/f'Home_{n:04d}.jpg')
    for s in ([11] if trial else [10,11]):
        f=HEADERS[s]
        if s==10 and old and (h.HOME/'first.mov').exists():f=h.HOME/'first.mov'
        reader=cv2.VideoCapture(str(f))
        if s==10:reader.set(cv2.CAP_PROP_POS_FRAMES,h.FIRST)
        for n in (range(h.FIRST,h.END) if s==10 else range(h.END,h.END+6)):
            ok,img=reader.read()
            assert ok
            yield n,img
        reader.release()
def measure(key):
    rows=[]
    pts=probes()
    last=None;frames=[]
    for n,img in source(key=='trial',key=='old'):
        loc=trace(n,pts,key=='old')*(img.shape[1]/3840.)-.5
        samples=cv2.remap(img,loc.astype('f').reshape(-1,1,2),None,cv2.INTER_LINEAR).astype('f')[:,0,::-1]
        Y=samples@vc([.2126,.7152,.0722])
        if last is not None:
            delta=np.abs(Y-last)
            rows.append([n,np.median(Y),np.mean(delta),np.median(delta),np.percentile(delta,90)])
        last=Y
        if n>=81 and n<=86:
            scale=img.shape[1]/864
            img=img[round(151*scale):round(274*scale),round(320*scale):round(544*scale)]
            frames.append(cv2.resize(img,(448,246),interpolation=cv2.INTER_AREA if scale>2 else cv2.INTER_CUBIC))
    with (CHECK/(key+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        s=csv.writer(f);s.writerow(['段内帧','采样点明度中位数','平均变化','变化中位数','变化九成分位']);s.writerows(rows)
    print(key,'samples',len(pts),'worst and cross-cut changes',np.round([max(rows,key=lambda r:r[2]),rows[84-h.FIRST-1]],2),flush=True)
    print('Last 12 pairs',np.round(rows[-12:],2),flush=True)
    writecv(CHECK/(key+'.jpg'),np.vstack([np.hstack(frames[:3]),np.hstack(frames[3:])]),[cv2.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':
    for k in sys.argv[1:] or ['old','new']:measure(k)
