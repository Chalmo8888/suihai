"""Locate the waterline by slicing the actual surfaces, including the glaze."""
from world import *
import cv2
cv2.setNumThreads(2)
def shoal(lod):
    n=(1536,2816,4096)[lod]
    p,f=(np.load(ART/f'coast{lod}{k}.npy',mmap_mode='r') for k in ('v','i'))
    z=p[:,2]
    out=np.ones((n,n),'uint8')
    for i in range(0,len(f),100000):
        fs=f[i:i+100000]
        signs=z[fs]>.0
        mixed=signs.any(1)&~signs.all(1)
        if not mixed.any():continue
        xf=fs[mixed]
        xx=signs[mixed]
        odd=xx==(xx.sum(-1,keepdims=True)==1)
        k=np.nonzero(odd)[1][:,None]
        order=(k+np.arange(3)[None])%3
        j=xf[np.arange(len(xf))[:,None],order]
        y=p[j,:3]
        l=y[:,:1];h=y[:,1:]
        t=l+(h-l)*(l[:,:,2:3]/(l[:,:,2:3]-h[:,:,2:3]))
        xy=(t[:,:,:2]-vc([-37.,-21.]))*(n/74.)
        cv2.polylines(out,(xy*16+.5).astype('i'),False,0,1,8,4)
    d=cv2.distanceTransform(out,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)*74./n
    a=np.round(np.clip(d*42.5,0,255)).astype('uint8')
    np.save(ART/f'shoal{lod}.npy',a)
    print(lod,n,(a<8).sum())
if __name__=='__main__':
    for lod in sys.argv[1:]:shoal(int(lod))
