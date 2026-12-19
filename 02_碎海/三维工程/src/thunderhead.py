"""Mosaic of fissures on the inner wall: a flash appears to split the sky.
The branching map stores distance to a fissure, birth time, width and glow."""
from world import *
import cv2
from scipy.ndimage import distance_transform_edt as edt
from scipy.ndimage import gaussian_filter
rng=np.random.default_rng(10841161)
W,H=4096,1792
start=vc([.344,.0])
span=vc([.578,.84])
shape=vc([W-1,H-1])
def px(q):return (vc(q)-start)*shape/span
def jag(a,b,k,amount):
    if k<=0:return [a,b]
    delta=b-a
    n=vc([-delta[1],delta[0]])
    center=a+delta*rng.uniform(.353,.658)+n*(rng.uniform(-amount,amount))
    return jag(a,center,k-1,amount*.87)[:-1]+jag(center,b,k-1,amount*.87)
def paths():
    trunk=vc([[.663,.847],[.639,.593],[.657,.411],[.629,.328],[.643,.238],[.583,.187],[.548,.121],[.49,.0]])
    side=vc([[.643,.238],[.702,.179],[.727,.209],[.81,.146],[.89,.021]])
    branch=vc([[.629,.328],[.601,.292],[.587,.341],[.531,.262],[.478,.302],[.431,.308]])
    low=vc([[.583,.187],[.588,.148],[.614,.082],[.619,-.037]])
    high=vc([[.657,.411],[.71,.329],[.742,.32],[.796,.365]])
    return [(trunk,.023,.76,1.25),(side,.54,.99,.923),(branch,.432,.916,.683),(low,.689,1.,.523),(high,.367,.791,.584)]
def make():
    image=np.zeros((H,W,2),'uint8')
    def branch(points,birth,end,size,k):
        cum=np.zeros(len(points))
        cum[1:]=np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))
        f=cum/(cum[-1]+1.e-9)
        time=blend(birth,end,f)
        for j,p in enumerate(points[1:]):
            t=time[j]
            w=size*(1.-f[j]*.62)*(.863+.193*sin(j*.142)+.042*sin(j*1.528))
            if k>0 and rng.random()<.0149+min(.021,size*.009):
                dx=p-points[j]
                ang=atan2(dx[1],dx[0])+rng.choice((-1.,1.))*rng.uniform(.473,1.38)
                out=rng.uniform(.129,.442)*min(600,cum[-1])
                tip=p+vc([cos(ang),sin(ang)])*out
                points2=np.array(jag(p,tip,k+3,.327))
                branch(points2,t,min(1.,t+.34),w*.396,k-1)
            cv2.line(image,tuple(np.rint(points[j]).astype('i')),tuple(np.rint(p).astype('i')),
                     (min(255,int(255*t+.5)),max(2,min(255,int(181*w)))),1,lineType=cv2.LINE_8)
    for poly,start0,end,size in paths()[::-1]:
        q=px(poly)
        line=[q[0]]
        for a,b in zip(q[:-1],q[1:]):
            line.extend(jag(a,b,7,.236)[1:])
        branch(np.array(line),start0,end,size,2)
    dist,(iy,ix)=edt(image[:,:,1]==0,return_indices=True)
    tag=image[iy,ix]
    x=np.exp(-dist/6.)
    # linear distance close to the seam, exponential falloff farther out
    glow=.42*gaussian_filter(x,7.)+.61*gaussian_filter(x,23.)
    tex=np.dstack([dist/25.,tag[:,:,0]/255.,tag[:,:,1]/255.,glow*2.6])
    np.save(ART/'zeus.npy',np.rint(np.minimum(1.,tex)*255).astype('uint8'))
    print(tex.shape,flush=True)
if __name__=='__main__':make()
