"""The last ink runs through the fibres. The arrival time follows cost
along the fibres. The two characters provide line sources for the diffusion.
"""
from brush import *
from scipy.ndimage import map_coordinates
from skimage.graph import MCP_Geometric
def absorb():
    import cv2
    cv2.setNumThreads(2)
    rng=np.random.default_rng(567811)
    W=1792;H=W//2
    ky,kx=np.mgrid[:H,:W].astype('f')
    def fbm(f,octaves=4):
        v=np.zeros((H,W),'f')
        for i in range(octaves):
            m=int(f*2**i)
            a=rng.normal(size=(m,2*m)).astype('f')
            v+=map_coordinates(a,(ky*(m/H),kx*(m/H)),order=3,mode='grid-wrap')*.541**i
        return v
    wash=fbm(7,6)
    wash2=fbm(33,4)
    capillary=fbm(128,3)
    base=np.zeros((H,W),np.uint8)
    for j,stroke in enumerate(STONE+SEA):
        for x,y,r,t in trajectory(stroke,80):
            ix=round(W*(.4992+.374*(x/1774.-.5)))
            iy=round(H*(.49865+.374*(y/887.-.5)))
            sr=round(r*W*.374/1774.*.76)
            cv2.circle(base,(ix,iy),max(sr,1),255,-1)
    seeds=np.stack(np.where(base>0),1)[::19]
    # Variations of fibre density and the direction of the paper's grain
    cost=(1.071+.413*wash+.427*wash2+.394*capillary)
    cost*=np.exp(-np.clip((kx/W-.471)**2*5.,0.,.97))
    field=MCP_Geometric(np.maximum(.147,cost))
    front,_=field.find_costs(seeds)
    tau=front/np.percentile(front,99.77)
    tau+=.054*(kx/W-.5)+.013*wash+.006*wash2+.003*capillary
    tau+=.031*np.sin(14.*ky/H+1.68*wash2)*np.minimum(1.,tau*2.61)
    tau=np.clip(tau*1.002,-.153,1.141)
    print('Transfer',np.percentile(tau,[.01,.5,10,25,50,75,90,98,100]))
    np.save(ART/'bleed.npy',np.ascontiguousarray(tau[::-1],dtype='f2'))
if __name__=='__main__':absorb()
