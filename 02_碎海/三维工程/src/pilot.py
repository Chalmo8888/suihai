"""Lagrangian surface support for the tiny paper boat during the pull-back."""
from drop import read
from world import *
import json
from scipy.ndimage import gaussian_filter1d as smooth
def center(t):
    # broadside visible on the high-angle reveal
    f=t+.22
    return np.array([-.254+f*1.388+step(-.02,.21,t)*.197,.142-.7*f])
def process():
    meta=json.loads((SIM/'pearl/splash.json').read_text())
    data=[]
    for i in range(meta['start'],int(.342/meta['dt']),2):
        t=i*meta['dt']
        q=read('pearl',i)
        x,y=center(t)
        r2=(q[:,0]-x)**2+(q[:,1]-y)**2
        p=q[r2<.102**2]-vc([x,y,0.])
        a=[]
        for ix in [-.04,0,.04]:
            for iy in [-.027,0,.027]:
                z=p[(p[:,0]-ix)**2+(p[:,1]-iy)**2<.028**2,2]
                a.append(np.percentile(z,99.18) if len(z)>5 else (p[:,2].max() if len(p) else 0))
        h=vc(a).reshape(3,3)
        front=(h[2,:]-h[0,:]).mean()/.08
        side=(h[:,2]-h[:,0]).mean()/.054
        data.append([t,x,y,h.mean()+.0108,np.clip(front,-.615,.615),np.clip(side,-.665,.665),-.32+(t+.22)*1.39])
    data=vc(data)
    for i in [3,4,5]:
        data[:,i]=smooth(data[:,i],1.86 if i==3 else 3.48,mode='nearest')
    print(len(data));print(np.round(data[::26],3))
    np.save(ART/'pilot.npy',data)
if __name__=='__main__':process()
