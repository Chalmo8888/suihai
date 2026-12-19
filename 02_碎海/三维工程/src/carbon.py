"""Carbon in water. A first-arrival surface follows the timed strokes and
is folded by a hierarchy of incompressible eddies. The front slows near the
brushwork and fans out rapidly on open water. No blank sheet behind it.
"""
from world import *
import cv2,time
cv2.setNumThreads(3)
def bake(W=2304):
    if not (ART/'aurum.npy').is_file():
        from tidefoil import bake as flames
        flames()
    H=W//2
    rng=np.random.default_rng(641923)
    y,x=np.mgrid[:H,:W].astype('f')
    origin=x*0+21.
    plate=np.load(ART/'aurum.npy').astype('f')
    phase=cv2.resize(plate[:,:,0],(round(.374*W),round(.374*H)),interpolation=cv2.INTER_AREA)+7.50
    inside=cv2.resize(plate[:,:,1],(phase.shape[1],phase.shape[0]),interpolation=cv2.INTER_AREA)
    lo=round(W*(.4992-.187));by=round(H*(.50135-.187))
    region=np.s_[by:by+phase.shape[0],lo:lo+phase.shape[1]]
    # Multi-source travel from regions of the brush as they begin to glow.
    cost=np.full((H,W),9.256,'f')
    origin[region]=np.where(inside>-.03,phase,21.)
    def fluid(n):
        return cv2.resize(rng.normal(0.,1.,(n,2*n)).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC)
    def pull(a,u=x,v=y):
        return cv2.remap(a,np.ascontiguousarray(u,dtype='f'),np.ascontiguousarray(v,dtype='f'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101)
    density=fluid(5)*.072+fluid(12)*.041
    for t in np.arange(7.665,9.02,.045):
        k=(origin>=t)&(origin<t+.045)
        if not k.any():continue
        d=cv2.distanceTransform(np.uint8(~k),cv2.DIST_L2,5)/H
        value=(t-.023)+d**.736*(1.306+density-.183*d)
        cost=np.minimum(cost,value)
    # Concentric time contours would look like a circular wipe. Advect them
    # back across a stack of counter-rotating stream functions. Small eddies
    # wrap around larger ones; the thin resist lines come from flow stretch.
    m=1.-np.exp(-np.maximum(0.,(cost-7.681))*5.3)
    twist=fluid(18)
    base=cost.copy()
    A=fluid(47)
    B=fluid(19)
    for n,drift,count in [(6,.0177,6),(13,.0108,6),(37,.0049,4),(77,.00205,4),(163,.0011,4),(349,.00057,3)]:
        flow=fluid(n)
        vy,vx=np.gradient(flow)
        gain=(drift*H)/np.sqrt(np.mean(vy**2+vx**2))
        v1=vy*gain;v2=-vx*gain
        u=x.copy();v=y.copy()
        for _ in range(count):
            u0=pull(v1,u,v)
            v0=pull(v2,u,v)
            u+=u0;v+=v0
        cost=pull(cost,u,v)
        A=pull(A,u,v);B=pull(B,u,v);twist=pull(twist,u,v)
    # Preserve wisps on the trailing edge while keeping the very first bloom
    # anchored to the left-most attack of the lettering.
    travel=np.maximum(0.,base-7.647)
    w=np.minimum(1.,travel*4.)*.736
    tau=np.maximum(7.628+travel*.526,base+w*(cost-base))
    tau=tau+.013*A+.006*B+.008*fluid(321)+.003*fluid(559)
    tau=np.minimum(9.268,tau)
    extra=(tau+.041*twist+.043*B+.031*A+.021*fluid(181))
    bright=(np.clip(.49+.139*A+.21*B,.0,1.))
    flow=np.stack([tau-7.5,extra-7.5,bright,twist],axis=2)
    print('Plume',np.percentile(tau,[0,.05,.2,.5,1,10,50,80,98,100]),flow.shape)
    np.save(ART/'carbon.npy',np.ascontiguousarray(flow,dtype='f2'))
if __name__=='__main__':bake()
