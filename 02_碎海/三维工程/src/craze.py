"""Glaze rupture map in lathe coordinates. Use the actual fracture boundaries.
The red channel stores normalized travel distance from the first contact.
The green & blue channels are two scales of local surface damage."""
from world import *
import cv2
from shivers import R,P,STRIKE
cv2.setNumThreads(4)
def lines():
    d=dict(np.load(ART/'shards.npz'))
    # An edge belongs to the rupture if and only if the raw cross section
    # and the outer shell share it. Index by the original vertex pair.
    # Projecting diagonals from the raw sidewalls would leave a perforated band.
    def edges(which):
        tri=d['f'][which]
        a,b=np.sort(tri[:,[0,1,1,2,2,0]].reshape(-1,2).astype(np.int64),axis=1).T
        return np.unique((a<<32)+b)
    outer=edges((d['mat']==0)&(d['uv'][d['f'],2]==0).all(1))
    rim=np.intersect1d(outer,edges(d['mat']>0))
    pairs=np.c_[rim>>32,rim&0xffffffff]
    points=d['p'][pairs]
    indices=np.unique(points.reshape(-1,3),axis=0,return_inverse=True)[1].reshape(-1,2)
    _,unique=np.unique(np.sort(indices,axis=1),axis=0,return_index=True)
    pairs=pairs[unique]
    print('Interface segments',len(pairs))
    return d['uv'][pairs,:2],d['p'][pairs]@R.T+P
def main():
    uv,world=lines()
    # Supersample a continuous, wavy hairline. Branching increases towards
    # the point of contact. Local chipping remains confined to the cut edge.
    w,h=8192,2048
    rng=np.random.default_rng(312)
    pix=(uv*np.array([w,-h])+np.array([w*.5,h]))
    pix[...,0]-=np.floor(pix[:,0:1,0]/w)*w
    distance=np.linalg.norm(world.mean(1)-STRIKE,axis=1)
    def draw(m,q,width,value):
        for off in (0,1,-1):
            x=q[:,0]+off*w
            if x.min()>w+2. or x.max()<-2.:continue
            pts=np.rint(16.*(q+vc([off*w,0]))).astype('i')
            cv2.polylines(m,[pts],False,int(value),max(1,int(round(width*2))),cv2.LINE_AA,shift=3)
    fringe=np.zeros((h*2,w*2),'uint8')
    main=np.zeros_like(fringe)
    for v,dist in zip(pix,distance):
        a,b=v
        delta=b-a
        length=np.linalg.norm(delta)
        if not .001<length<w*.34:continue
        un=delta/length
        side=vc([-un[1],un[0]])
        shock=exp(-dist*1.432)
        count=max(3,int(np.ceil(length/3.)))
        t=np.linspace(0.,1.,count+1)[:,None]
        offsets=rng.normal(0.,.23,(count+1,1))
        offsets+=rng.uniform(-.46,.46)*np.sin(pi*t)
        q=a+t*delta+offsets*side*np.sin(pi*t)**.48
        width=1.4+.48*shock+.27*np.sin(v[0,0]*.028-v[0,1]*.035)+rng.uniform(-.21,.16)
        draw(main,q,width,253)
        if rng.random()<.27+.26*shock:
            j=int(rng.integers(1,count))
            draw(main,q[j-1:j+2],width+rng.uniform(.32,1.65),255)
        if rng.random()<min(.53,(.112+shock*.32)*length/23.):
            angle=atan2(*un[::-1])+rng.choice([-1,1])*rng.uniform(.67,1.58)
            root=q[int(rng.integers(0,count+1))]
            a=root
            m=int(rng.integers(3,9))
            for j in range(m):
                angle+=rng.normal(0,.366)
                b=a+rng.uniform(2.,8.3)*vc([cos(angle),sin(angle)])
                draw(fringe,np.array([a,b]),.71 if j<2 else .37,194*(1.-j/m)**.66)
                a=b
    m=cv2.resize(cv2.max(main,fringe),(w,h),interpolation=cv2.INTER_AREA)
    del main,fringe
    ext=profile(np.linspace(0.,1.,5000),0)
    u=(np.arange(w)+.5)/w-.5
    out=np.zeros((h,w,3),dtype='uint8')
    for i in range(0,h,64):
        z=1.-(np.arange(i,i+64)+.5)/h
        r=np.interp(z,ext[:,1],ext[:,0])[:,None]
        a=(u-.25)*pi*2
        p=xyz(np.cos(a)*r,np.sin(a)*r,z[:,None])
        d=np.linalg.norm(p@R.T+P-STRIKE,axis=-1)
        step=(np.sin(u*57.-z[:,None]*12.)*.007+np.sin(u*153.+z[:,None]*42.)*.002)
        out[i:i+64,:,2]=np.clip((d/2.11+step)*255,0,255).astype(np.uint8)
    haze=cv2.GaussianBlur(m,(13,13),1.85)
    out[:,:,1]=m
    out[:,:,0]=np.clip(haze.astype('f')*1.63,0,255).astype('uint8')
    writecv(ART/'rupture.png',out)
if __name__=='__main__':main()
