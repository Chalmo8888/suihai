"""Synthesize microstructure maps for the fired glaze and washi paper."""
from world import *
import cv2
from scipy.spatial import cKDTree
cv2.setNumThreads(4)
rng=np.random.default_rng(163)
def tile(n,x,y,c=1):
    z=rng.normal(0,1,(y,x)).astype('f')
    z=np.pad(z,3,'wrap')
    return cv2.resize(z,None,fx=n/x,fy=n/y,interpolation=cv2.INTER_CUBIC)[int(3*n/y):int(3*n/y)+n,int(3*n/x):int(3*n/x)+n]
def voro(n=2048):
    def cell(q):
        tree=cKDTree(rng.uniform(0,1,(q*q,2)),boxsize=1.)
        a,b=np.mgrid[:n,:n].astype('f')/n
        for v in (a,b):
            for k,w in [(4,.0024),(16,.0015),(64,.00082),(128,.00026),(512,.00016),(1024,.000094)]:
                v+=tile(n,k,k)*w
        d,i=tree.query(np.stack([a,b],axis=-1),k=2,workers=6)
        l=(d[...,1]-d[...,0]).astype('f')*n
        v=np.exp(-l*l*1.35)*(.25+.75*rng.random(q*q)[i[...,1]])*np.clip(.72+tile(n,16,16)*.25,.2,1.)
        return v.astype('f')
    cr=cell(21)+.46*cell(39)*np.clip(.46+tile(n,8,8)*.7,0,1)
    cr=.5*cr+.45*cv2.GaussianBlur(cr,(3,3),.9)+.14*cv2.GaussianBlur(cr,(11,11),2.3)
    tiny=rng.standard_normal((n,n)).astype('f')
    iron=cv2.GaussianBlur(np.maximum(0.,tiny-3.32)*9,(5,5),.8)
    lights=.47+tile(n,64,64)*.055+tile(n,256,256)*.089+tile(n,512,512)*.044-.24*cr-.19*iron+tiny*.018
    # R staining in fissures, G surface displacement, B iron inclusions
    arr=np.stack([iron,lights,cr],axis=-1)
    writecv(str(ART/'kiln.png'),np.clip(255*arr,0,255).astype('uint8'))
def paper(n=2048):
    grain=rng.normal(0,1,(n,n)).astype('f')
    fibres=np.zeros_like(grain);veins=np.zeros_like(grain)
    for group in range(3):
        for i in range([79800,11900,1200][group]):
            p=rng.uniform(0,n,2)
            length=(rng.exponential(.6)+.45)*[7.,21.,41.][group]
            a=rng.uniform(-pi,pi);j=rng.normal(0,.09)
            vec=np.array([cos(a),sin(a)])*length
            d=rng.normal(0,[.18,.14,.18][group])
            vv=np.array([p,p+.43*vec+j*vc([-vec[1],vec[0]]),p+vec])
            for x0 in ([0,n] if vv[:,0].min()<0 else ([0,-n] if vv[:,0].max()>n else [0])):
                for y0 in ([0,n] if vv[:,1].min()<0 else ([0,-n] if vv[:,1].max()>n else [0])):
                    cv2.polylines(fibres if group!=2 else veins,[(vv+[x0,y0]).astype(np.int32)],False,float(d),1+int(rng.random()<.24))
    low=tile(n,8,8)*.14+tile(n,32,32)*.085+tile(n,128,128)*.069+tile(n,512,512)*.054
    veins=cv2.GaussianBlur(veins,(7,7),1.0)
    h=.52+grain*.112+low*.45+fibres+veins
    al=.53+grain*.07+low*.55+fibres*.63+veins
    # screen patterns of mould & deckle
    y,x=np.mgrid[:n,:n]/n
    chain=(np.cos((x*350+tile(n,8,8)*.155)*2*pi)+np.cos((y*30+tile(n,8,8)*.03)*2*pi)**35)*.064
    writecv(str(ART/'washi.png'),np.clip(255*np.stack([.5+low+veins+chain,h-chain,al+chain],axis=-1),0,255).astype('uint8'))
def chop(n=1024):
    """The boat's single square vermilion stamp. A stylised 舟 in reserve."""
    m=np.zeros((n,n),np.uint8)
    def line(x,w,c=255,close=False):
        a=np.array(x)*n/1000
        cv2.polylines(m,[a.astype(np.int32)],close,c,round(n*w/1000),cv2.LINE_AA)
        for v in a:cv2.circle(m,tuple(v.astype(int)),int(n*w/2000),c,-1,cv2.LINE_AA)
    line([(94,96),(901,86),(914,899),(88,911)],45,255,True)
    line([(172,816),(179,171),(386,166),(479,104)],50)
    line([(275,770),(283,254),(724,249),(728,822),(586,820)],51)
    line([(176,496),(828,490)],52)
    line([(434,348),(545,412)],52)
    line([(444,592),(557,670)],52)
    line([(555,163),(828,168),(827,811)],45)
    line([(93,894),(270,781)],41)
    x,y=np.mgrid[:n,:n].astype('f')
    mask=cv2.remap(m,y+tile(n,32,32)*2+tile(n,256,256)*4,x+tile(n,32,32)*2+tile(n,256,256)*4,cv2.INTER_LINEAR)
    texture=tile(n,16,16)*.11+tile(n,64,64)*.135+tile(n,256,256)*.18+rng.normal(0,.15,m.shape)
    out=np.clip(mask*(1.-np.maximum(0,texture-.14)*1.27),0,255)
    writecv(str(ART/'zhou.png'),out.astype('uint8'))
if __name__=='__main__':chop();voro();paper()
