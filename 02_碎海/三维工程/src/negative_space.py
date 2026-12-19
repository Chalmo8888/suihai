"""One coordinate change between the flying fragment and the cloud of cobalt.
No projective matte. The vertices below are the actual 113 moving shells.
"""
from timeline import *
from lagoon import camera
SCALE=10.132
@lru_cache(None)
def filmframe():
    u=1.-.5/DUR[22]
    t=timefield(22,u)
    eye,target,lens,ap,focus,roll=studio_cam(22,u)
    axis,_=camera(eye,target,lens/18.,roll)
    orientation=axis@vc([[1,0,0],[0,0,1],[0,-1,0]])
    distance=np.linalg.norm(eye-target)*SCALE
    return orientation,target,t,distance,lens
def unwrap(q):
    theta,z,inside=q.T
    u=np.where(inside>.5,.45-(theta-.5)*3.,.493+theta*3.)
    v=np.clip(np.where(inside>.5,(z-.435)/.412,(z-.112)/.744),.003,.997)
    return np.c_[u,v,z]
@lru_cache(None)
def negatives():
    db=dict(np.load(ART/'shards.npz'))
    O,T,t,D,l=filmframe()
    ix=np.repeat(np.arange(len(db['count'])),db['count'])
    ids=db['f']
    M=np.array([np.c_[a,p] for a,p,b in [shard(t,j) for j in range(len(db['count']))]])
    p=np.einsum('nij,nj->ni',M[ix,:,:3],db['p']-db['center'][ix])+M[ix,:,3]
    p=(p-T)@O*SCALE
    uv=unwrap(db['uv'])
    return p,uv,ids,db['mat'],ix,db['uv'][:,2]
def pine():
    p,uv,f,mat,ix,inside=negatives()
    keep=(ix[f[:,0]]==0)&(mat==0)&(inside[f].mean(1)<.5)
    return p,uv,f[keep]
def hit(x,z):
    O,T,t,D,l=filmframe()
    p,uv,f=pine()
    o=vc([0.,-D,0.])
    direction=normal(vc([(x-.5)*36/l,1.,(z-.5)*18/l]))
    a,b,c=[p[f[:,i]] for i in range(3)]
    q=np.stack([a-b,a-c,np.broadcast_to(direction,a.shape)],axis=-1)
    inv=np.linalg.inv(q)
    beta,gamma,t=np.einsum('nij,nj->ni',inv,a-o).T
    i=np.nonzero((t>0)&(beta>=-.00001)&(gamma>=-.00001)&(beta+gamma<=1.00001))[0]
    if not len(i):return None,None
    j=i[0]
    chart=vc([1.-beta[j]-gamma[j],beta[j],gamma[j]])@uv[f[j]]
    return o+t[j]*direction,chart
if __name__=='__main__':
    p,uv,f=pine()
    print('Limits',p[f].reshape(-1,3).min(0),p[f].reshape(-1,3).max(0))
    print('Camera',filmframe()[3:])
    for y in (.4,.5,.587,.673,.75):
        a,b=hit(.496,y)
        print(y,a.round(3) if a is not None else 'x',b.round(4) if b is not None else '')
