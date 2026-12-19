"""Weather fields. Periodic 3D noise, capillary breakup and a microfoam atlas.
Generate once. All the moving sea surfaces are computed in brine.py and on the GPU.
"""
from world import *
import cv2
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates,gaussian_filter
import time
cv2.setNumThreads(3)
def field(n,rg,f,dim=3,order=3):
    p=np.arange(n,dtype='f')*f/n
    coords=np.meshgrid(*([p]*dim),indexing='ij')
    return map_coordinates(rg.normal(size=(f,)*dim).astype('f'),coords,mode='grid-wrap',order=order)
def voro(n,rg,f,ndims=3,second=False):
    v=rg.uniform(0,1,(f**ndims,ndims))
    p=np.arange(n,dtype='f')/n
    u=np.stack(np.meshgrid(*([p]*ndims),indexing='ij'),axis=-1)
    d=cKDTree(v,boxsize=1.).query(u,k=2 if second else 1,workers=5)[0]*f
    return d.astype('f')
def writecloud(n=128):
    rg=np.random.default_rng(34836)
    per=field(n,rg,4)+field(n,rg,8)*.53+field(n,rg,16)*.29+field(n,rg,32)*.138+field(n,rg,64)*.073
    a=np.clip(1.1-voro(n,rg,5),0,1)
    b=np.clip(1.-voro(n,rg,11),0,1)
    c=np.clip(1.-voro(n,rg,25),0,1)
    d=np.clip(1.-voro(n,rg,49),0,1)
    volume=np.stack([.49+per*.208,a*.62+b*.26+c*.12,b*.6+c*.31+d*.09,c*.664+d*.336],axis=-1)
    np.save(ART/'mist.npy',np.clip(volume*255,0,255).astype('uint8'))
def writefoam(n=2048):
    rg=np.random.default_rng(46804)
    X=field(n,rg,4,2)*.48+field(n,rg,12,2)*.32+field(n,rg,32,2)*.204+field(n,rg,72,2)*.139+field(n,rg,148,2)*.118+field(n,rg,318,2)*.087
    print('Microcells',flush=True)
    # lace interrupted by cross-scale bubble populations
    maps=[]
    for j,f in enumerate([29,83,224,526]):
        a,b=np.moveaxis(voro(n,rg,f,2,True),-1,0)
        gap=b-a
        line=np.exp(-gap*(11 if j<2 else 7.6))
        spots=np.exp(-a*a*34.)
        maps.append(np.clip(line+.48*spots,0.,1.))
    m0,m1,m2,m3=maps
    veil=np.clip(.49+.223*X+.084*m3+.112*field(n,rg,641,2),0.,1.)
    lace=np.clip(.46*m0+.45*m1+.31*m2+.212*m3,0.,1.)
    seed=np.clip(.42+field(n,rg,412,2)*.177+field(n,rg,898,2)*.123+.18*m3-.22*m2+.23*m1,0.,1.)
    writecv(ART/'spindrift.png',np.clip(255*np.stack([seed,lace,veil],-1),0,255).astype('uint8'))
if __name__=='__main__':
    a=time.time()
    writecloud()
    print('Cloud',time.time()-a,flush=True)
    writefoam()
    print('Foam',time.time()-a,flush=True)
