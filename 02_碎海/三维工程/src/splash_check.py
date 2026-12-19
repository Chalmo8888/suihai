from drop import *
import cv2,json
tag=sys.argv[1]
info=json.loads((SIM/tag/'splash.json').read_text())
impact,pt=touchdown()
def shot(tick):
    t=tick*info['dt']
    m=np.zeros((268,436,3),np.uint8)
    r,p=rigid(min(t,impact))
    zc=max(.983,p[2]+.5)
    xc=p[0]+max(0.,min(.5,t*1.62))
    amount=115 if t<=impact+.04 else 75
    def pt(p):
        return np.stack(((p[...,0]-xc)*amount+218,(p[...,2]-zc)*(-amount)+134),axis=-1).astype('i')
    def draw(a,col):
        cv2.polylines(m,[pt(a)],False,col,1,cv2.LINE_AA)
    draw(np.array([[-5.,0.,0.],[5.,0.,0.]]),(108,108,108))
    try:
        a=read(tag,tick)
    except Exception:return m
    b=pt(a)
    x,y=b.T
    mask=(x>=0)&(x<436)&(y>=0)&(y<268)
    splat=np.bincount((x+y*436)[mask],minlength=436*268).reshape(m.shape[:2])
    z=1.-np.exp(-splat*696.*info['dx']**2)
    m=np.clip(m+z[...,None]**.33*vc((252,201,120)),0,255).astype('uint8')
    if t<impact+.0005:
        for s in [-1,1]:
            for arr in [EXT,INT]:
                q=vc(arr);draw(xyz(s*q[:,0],0.,q[:,1])@r.T+p,(35,142,225))
    cv2.putText(m,f'{t:+.3f}',(8,20),0,.52,(255,255,255),1,16)
    return m
ts=[-.23,-.12,0.,.083,.165,.254,.312,.338,.348,.36,.373,.39,.42,.456,.511]
ts=[round((t/info['dt']-info['start'])/info['every'])*info['every']+info['start'] for t in ts]
writecv(PRE/(tag+'.jpg'),cv2.resize(np.vstack([np.hstack([shot(k) for k in ts[j:j+3]]) for j in range(0,len(ts),3)]), (812,832),interpolation=3))
