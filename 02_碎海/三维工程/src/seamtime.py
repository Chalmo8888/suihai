"""Register the dark fracture lines to the flight of the ceramic edges.

Each pair of co-located outer vertices belongs to two neighbouring fragments.
Measure the gap on the stored rigid-body motion curves. A third vertex can
share the same junction. Store the opening window as a static per-vertex
attribute for both the shot and the editor. Time is in ms from first contact.
"""
from timeline import *
from scipy.spatial import cKDTree
from itertools import combinations
def bake():
    with np.load(ART/'shards.npz') as d:
        pos=d['p'].astype(float)
        uv=d['uv'];motion=d['motion'].astype(float)
        ids=np.repeat(np.arange(len(d['count'])),d['count'])
        local=pos-d['center'][ids]
        times=1000.*float(d['dt'])*np.arange(len(motion))
    outer=np.flatnonzero(uv[:,2]<.5)
    points,ix,count=np.unique(pos[outer],axis=0,return_inverse=True,return_counts=True)
    sel=np.argsort(ix)
    ends=np.cumsum(count)
    twins=np.flatnonzero(count>=2)
    joins=[outer[sel[ends[i]-count[i]:ends[i]]] for i in twins]
    pairs=np.array([ab for joint in joins for ab in combinations(joint,2)],int)
    assert np.all(ids[pairs[:,0]]!=ids[pairs[:,1]])
    assert np.max(abs(pos[pairs[:,0]]-pos[pairs[:,1]]))<1.e-7
    a,b=pairs.T
    def displace(indices):
        m=motion[:36,ids[indices]]
        return np.einsum('tnab,nb->tna',m[:,:,:,:3],local[indices])+m[:,:,:,3]
    sep=np.linalg.norm(displace(a)-displace(b),axis=2)
    assert np.max(sep[0])<.00001
    # The leading tear cannot run backwards when a tilting shard swings
    # back into the projective silhouette of its neighbour.
    sep=np.maximum.accumulate(sep,axis=0)
    def cross(radius):
        q=sep>radius
        k=np.argmax(q,axis=0)
        indices=np.arange(len(a))
        k=np.maximum(1,k)
        f=np.clip((radius-sep[k-1,indices])/np.maximum(sep[k,indices]-sep[k-1,indices],1e-9),0.,1.)
        return np.where(np.any(q,axis=0),blend(times[k-1],times[k],f),times[35])
    # A light-catching bevel and the width of a dark contact shadow remain
    # visible after initial separation. Hand shading over gradually to the
    # actual rough cross section. Every handoff extends over several frames.
    ta=np.clip(cross(.0031),2.6,9.5)
    tb=np.clip(np.maximum(ta+5.35,cross(.032)+2.38),8.4,18.5)
    counts=count[twins]
    ixpair=np.repeat(np.arange(len(twins)),counts*(counts-1)//2)
    timing=np.zeros((len(twins),2),float)
    np.add.at(timing,ixpair,np.stack([ta,tb],1))
    timing/=np.bincount(ixpair)[:,None]
    # Average over just a few tenths of a millimetre close to a junction.
    # Coincident faces on opposite sides of a tear get identical data.
    d,j=cKDTree(points[twins]).query(pos,k=3)
    w=1./(.0009+d)**2.7
    uvtime=(timing[j]*w[:,:,None]).sum(1)/w.sum(1)[:,None]
    uvtime=uvtime.astype('f')
    assert (uvtime[:,1]-uvtime[:,0]).min()>5.30
    assert np.allclose(uvtime[a],uvtime[b])
    print('Pairs',len(a),'edge sites',len(twins),'UV clock',np.percentile(uvtime,[0,10,50,90,100],axis=0))
    np.save(ART/'seamtime.npy',uvtime)
    last=None
    rate=[]
    for n in range(DUR[19]):
        t=timefield(19,(n+.5)/DUR[19])
        x=1000.*(t-TP[7])
        phase=np.clip((x-uvtime[a,0])/(uvtime[a,1]-uvtime[a,0]),0.,1.)
        coverage=1.-phase*phase*(3.-2.*phase)
        if last is not None:
            change=last-coverage
            assert change.min()>=-1.e-6
            rate.append(change.max())
        if n%8==0:print('glaze',n,round(float(coverage.mean()),4))
        last=coverage
    assert np.max(last)==0. and max(rate)<.083
    print('Peak opacity change per frame',max(rate))
if __name__=='__main__':bake()
