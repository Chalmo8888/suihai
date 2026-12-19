from world import *
import cv2
cv2.setNumThreads(3)
maps=[]
for p in sorted(ART.glob('*.hdr')):
    a=readcv(str(p),-1)
    b=cv2.resize(a[:512],(620,155),interpolation=cv2.INTER_AREA)
    print(p.name,np.percentile(b,[5,50,90,99,100]),np.unravel_index(a[...,1].argmax(),a.shape[:2]))
    b=b/np.median(b)*.33
    b=np.clip(255*(b/(1+b))**.46,0,255).astype(np.uint8)
    cv2.putText(b,p.stem,(14,20),0,.5,(255,210,35),1,16)
    maps.append(b)
a=np.vstack(maps)
b=np.vstack([cv2.resize(readcv(str(p)),(212,212),interpolation=3) for p in sorted(ART.glob('*Diffuse*.jpg'))])
writecv(str(PRE/'sources.jpg'),np.hstack((a,cv2.copyMakeBorder(b,0,len(a)-len(b),0,0,0))))
