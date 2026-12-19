"""Conservative culling of whole, contiguous runs of off-camera triangles.

No resampling, no changing LOD. Original triangle order is retained. Bound
the motion of all vertices, the full pupil and a subpixel guard. Build one
multi-draw command per exposed interval for each shutter step. Compare
retained results with the complete mesh before applying this to production.
"""
from world import *
def planes(vp,st=None,size=None):
    # Positive values on the camera side of the four clip planes.
    if st is not None:
        w,h=size
        j=2.*(1.1+abs(st.ap)*h*st.lens/18./st.focus)/np.array([w,h])
    else:j=np.zeros(2)
    a=vp[3]*(1.003+j[:,None])
    return np.vstack([a+vp[:2],a-vp[:2]])
def visible(c,h,vp,st=None,size=None):
    p=planes(vp,st,size)
    # The camera may be anywhere inside the physical lens.
    radius=.008 if st is None else abs(st.ap)+.008
    f=p[:,:3].T.copy()
    m=c@f+(h+radius)@np.abs(f)+p[:,3]
    return np.all(m>-.001,axis=1)
def spans(ix,flat):
    a=np.flatnonzero(np.diff(flat,prepend=False,append=False))
    return ix[a].reshape(-1,2)
class Terrain:
    def __init__(self,a,b):
        group=512
        n=len(b)
        self.ix=np.minimum(np.arange((n+group-1)//group+1)*group,n)
        lo=[];hi=[];bend=[]
        # Keep CPU construction bounded even on a system low on memory.
        for x in range(0,n,group*128):
            p=b[x:x+group*128].reshape(-1)
            v=a[p]
            ids=np.arange(0,len(p),3*group)
            lo.append(np.minimum.reduceat(v[:,:3],ids,axis=0))
            hi.append(np.maximum.reduceat(v[:,:3],ids,axis=0))
            bend.append(np.maximum.reduceat(np.abs(v[:,10]),ids,axis=0))
        self.lo=np.concatenate(lo).astype(float)
        self.hi=np.concatenate(hi).astype(float)
        self.flex=np.concatenate(bend)[:,None]*np.array([1.94,.51,.76])
    def get(self,vp,st,size,primary):
        # Only the emergence shot lowers the mountains below the sea.
        down=16.0 if st.s==24 else 0.
        lo=self.lo-[.0,.0,down]
        center=(self.hi+lo)*.5
        bound=(self.hi-lo)*.5+self.flex*abs(st.wind)
        keep=visible(center,bound,vp,st if primary else None,size)
        return spans(self.ix,keep)
class Water:
    def __init__(self,N=1376,tile=32):
        self.N=N
        self.tile=tile
        assert N%tile==0
        self.M=N//tile
        self.u=np.linspace(-1.,1.,self.M+1)
        self.lines=np.arange(tile)[None,:]
        self.swellBound=None
        self.wake_limit=.54  # standalone tests, production uses the measured wake envelope
    def limit(self,sea,st):
        if self.swellBound is None:
            from brine import SWELL
            w=SWELL
            self.swellBound=np.r_[np.sum(np.abs(w[:,0:2]*(w[:,3]*w[:,5])[:,None]),axis=0),np.sum(np.abs(w[:,3]))]
        r=abs(st.ag[0])*self.swellBound
        # Mip levels and linear interpolation never increase the envelope
        # of the three spectrum bands in the vertex displacement shader.
        for i,curl in enumerate([1.136,1.08,.925]):
            q=sea.cp[i].reshape(3,-1)
            r+=np.maximum(-q.min(axis=1),q.max(axis=1))*[curl,curl,1.]*abs(st.ag[i])
        # Leave generous clearance for the wake texture and half floats.
        if st.day and st.showBoat:r[2]+=self.wake_limit
        return r*1.04+.012
    def get(self,sea,st,values,size):
        e,f=values['extent']
        u=e*np.sign(self.u)*np.expm1(f*np.abs(self.u))
        mid=(u[1:]+u[:-1])*.5
        half=(u[1:]-u[:-1])*.5
        x,y=values['waterCenter']
        center=xyz(mid[None,:]+x,mid[:,None]+y,.0).reshape(-1,3)
        h=xyz(half[None,:],half[:,None],.0).reshape(-1,3)+self.limit(sea,st)
        keep=visible(center,h,st.vp,st,size).reshape(self.M,self.M)
        # A row of the regular grid has exactly two triangles per cell.
        # Keeping the whole visible interval also covers disconnected lobes.
        mask=keep.any(axis=1)
        first=np.argmax(keep,axis=1)*self.tile
        last=self.N-np.argmax(keep[:,::-1],axis=1)*self.tile
        y=np.nonzero(mask)[0].reshape(-1,1)
        rows=(y*self.tile+self.lines)*self.N
        start=2*(rows+first[mask,None])
        end=2*(rows+last[mask,None])
        return np.stack([start,end],-1).reshape(-1,2)
class Draws:
    def __init__(self,ctx):
        self.cmd=ctx.buffer(reserve=20*16384,dynamic=True)
        self.count=0
    def update(self,rows):
        if len(rows):
            a,b=rows.T
            # Coalesce adjacent runs. A tiny hidden gap can be drawn too.
            cut=a[1:]-b[:-1]>48
            a,b=a[np.r_[True,cut]],b[np.r_[cut,True]]
            self.count=len(a)
            cmds=np.zeros((len(a),5),np.uint32)
            cmds[:,0]=(b-a)*3
            cmds[:,1]=1
            cmds[:,2]=a*3
            assert cmds.nbytes<=self.cmd.size
            self.cmd.write(cmds)
        else:self.count=0
    def draw(self,studio,program,kw):
        if not self.count:return
        sh,vao=program
        from lens import uniforms
        uniforms(sh,**studio.values)
        uniforms(sh,**kw)
        vao.render_indirect(self.cmd,count=self.count)
def measure():
    from take import take
    from brine import Sea,Band,SETS
    a,b=[np.load(ART/f'coast2{k}.npy',mmap_mode='r') for k in ('v','i')]
    T=Terrain(a,b)
    water=Water()
    sea=Sea()
    sea.bands=[Band(i,n) for i,n in enumerate(SETS[0][:3])]
    sea.ts=[None]*3
    sea.cp=[None]*3
    def total(r):return np.sum(r[:,1]-r[:,0])
    sz=(3840,1920)
    for s in list(range(11))+list(range(24,30)):
        result=[]
        for u in (.071,.375,.663,.947):
            st=take(s,u)
            st.place(sea)
            q=st.uniforms(sz)
            w=total(water.get(sea,st,q,sz))/(water.N**2*2)
            t=total(T.get(st.vp,st,sz,True))/len(b) if s>=24 else 0.
            result.append((w,t))
        print(s,'throughput fraction',np.round(np.mean(result,axis=0),3))
if __name__=='__main__':measure()
