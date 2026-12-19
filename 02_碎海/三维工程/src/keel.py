"""Steady gravity/capillary waves driven by an origami hull.

In a frame where water flows along +s, nondimensional material derivative
is i Fr k_s. Solve for a moving, softly shouldered pressure footprint in
a large padded basin. The radiation condition is imposed by weak frequency-
dependent damping. Units are one boat length and g = 1. The far field is
cropped before the repeating boundary in the computational basin.
"""
from world import *
from scipy import fft,ndimage
def build(fr=.353):
    ds=1./128
    nx=3072;ny=1536
    ax=(np.arange(nx,dtype='f')-nx//2)*ds
    ay=(np.arange(ny,dtype='f')-ny//2)*ds
    x=ax[None,:]
    y=ay[:,None]
    H=np.clip(1.-(x/.438)**2,0.,1.)**1.7
    radius=.027+.057*H
    stem=np.exp(-.5*((x+.283)/.059)**2-.5*(y/.0413)**2)
    stern=np.exp(-.5*((x-.247)/.084)**2-.5*(y/.0513)**2)
    # More buoyancy below the centre folds, very little at the points.
    pressure=(H*np.exp(-.5*(y/radius)**2)+.352*stem+.172*stern)*.0111
    p=fft.rfft2(pressure.astype('f'),workers=2)
    kx=(2*pi*fft.rfftfreq(nx,d=ds)).astype('f')[None,:]
    ky=(2*pi*fft.fftfreq(ny,d=ds)).astype('f')[:,None]
    K=np.hypot(kx,ky)
    d=fr*kx
    rad=.062+.00177*K+.0000171*K*K
    dispersion=K*(1.+.0000091*K*K)
    denom=dispersion-d*d+2j*rad*d
    denom[0,0]=1.
    surface=-K*p/denom
    left=nx//2-128
    bottom=ny//2-256
    def channel(m):
        q=fft.irfft2(m,s=(ny,nx),workers=2)
        return np.ascontiguousarray(q[bottom:bottom+512,left:left+1024])
    h=channel(surface)
    hx=channel(1j*kx*surface)
    hy=channel(1j*ky*surface)
    curl=channel(K*K*surface)
    result=np.stack((h,hx,hy,curl),-1)
    print(fr,'height',h.min(),h.max(),'slope',np.max(np.hypot(hx,hy)),'curvature',curl.min(),curl.max())
    for j in [0,.25,.5,1.,2.,3.,4.,6.]:
        s=round((j+1.)*128)
        print('aft',j,np.round(np.abs(result[:,s]).max(0),4))
    return result.astype('f2')
def bake():
    a=build()
    np.save(ART/'keel.npy',a)
if __name__=='__main__':bake()
