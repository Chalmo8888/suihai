"""Compare spatial and shutter integration against dense reference stills.
Only optical sample count changes between exposures. Keep the motion, grade,
film grain seed, pixel grid and surface caches identical."""
from expose import *
import cv2
cv2.setNumThreads(3)
tests={
   0:(42,(6,9),(9,13),(15,18)),
   2:(75,(7,4),(11,6),(19,9)),
   3:(71,(6,4),(10,5),(17,10)),
   9:(51,(5,6),(9,9),(15,15)),
   10:(82,(5,6),(14,5),(25,9)),
   23:(74,(5,8),(9,10),(15,14)),
   25:(54,(4,9),(7,11),(11,17)),
   26:(71,(4,8),(7,10),(13,15)),
   27:(97,(4,6),(7,7),(11,13)),
   28:(94,(4,8),(7,10),(11,16))}
def proof(fields):
    guard=Guard()
    studio=SeaStudio((finish.W,finish.H),2)
    studio.unsteady='required'
    studio.guard=guard
    try:
        for s in fields:
            n,*samples=tests[s]
            reference=[]
            photos=[]
            grab=lambda dt:take(s,(n+.5+dt)/DUR[s])
            for band,(nT,nD) in enumerate(samples):
                t=monotonic()
                rgb=studio.render(grab,nT,nD,float(CUT[s]+n))
                print('EXPOSE',s,n,band,nT,nD,round(monotonic()-t,2),'sec',temp(),flush=True)
                display=finish.rgb48(rgb)
                reference.append(cv2.cvtColor(display,cv2.COLOR_RGB2GRAY).astype('f')/257.)
                photos.append((display[:,:,::-1]>>8).astype('u1'))
            a,b,c=reference
            diff=[]
            for k,y in enumerate((a,b)):
                error=cv2.absdiff(y,c)
                diff.append(error)
                small=cv2.resize(y-c,(1920,960),interpolation=cv2.INTER_AREA)
                print('Q',s,k,'rms %.3f HD %.3f p99.9 %.3f over 8 %d'%(
                    np.mean(error**2)**.5,np.mean(small**2)**.5,np.percentile(error[::3,::3],99.9),(error>8).sum()),flush=True)
            energy=cv2.blur(diff[0],(320,180))
            k,j=np.unravel_index(energy.argmax(),energy.shape)
            k=min(finish.H-158,max(158,k))
            j=min(finish.W-210,max(210,j))
            square=np.hstack([p[k-158:k+158,j-210:j+210] for p in photos])
            writecv(PRE/f'opt_{s:02d}.png',square)
            writecv(PRE/f'optview_{s:02d}.jpg',cv2.resize(photos[2],(960,480),interpolation=3),[cv2.IMWRITE_JPEG_QUALITY,96])
            del photos,reference,diff,display,a,b,c,energy,rgb
    finally:studio.ctx.release()
if __name__=='__main__':proof([int(x) for x in sys.argv[1:]] or list(tests))
