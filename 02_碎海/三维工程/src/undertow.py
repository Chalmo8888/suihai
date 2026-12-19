"""Eroding porcelain, drifting fragments, caustics, and 3D pigment transfer."""
from negative_space import *
from relay import remap
from lens import QUAD,uniforms
from cobalt import ORIGIN,EXT
import moderngl as gl
import os
def build():
    p,uv,f,mat,ix,inside=negatives()
    N=np.zeros_like(p)
    r=p[f]
    n=np.cross(r[:,1]-r[:,0],r[:,2]-r[:,0])
    for a in range(3):np.add.at(N,f[:,a],n*(mat[:,None]==0))
    N=normal(N)
    g=ix[f[:,0]]
    centers=np.array([p[ix==j].mean(0) for j in range(len(np.unique(ix)))])
    rad=np.array([np.max(np.linalg.norm(p[ix==j]-c,axis=1)) for j,c in enumerate(centers)])
    meshes=[];idx=[];base=0
    # Original camera space, preserving the broken contours
    rng=np.random.default_rng(93071)
    records=[]
    for i,c in enumerate(centers):
        if i==0 or (abs(c[0])<7. and abs(c[2])<5.3 and c[1]>-5.):records.append((i,c,np.eye(3),1.,i))
    options=np.where((rad>.341)&(rad<2.37))[0]
    for i in range(56):
        j=rng.choice(options)
        y=rng.uniform(2.1,24.7)
        x=rng.uniform(-.687,.687)*(6.+y)
        z=rng.uniform(-1.63,11.),
        c=vc([x,y,z[0]])
        if abs(x)<1.921 and y<10.:c[0]+=3.246*(-1 if x<0 else 1)
        scale=rng.uniform(.34,1.38)/rad[j]
        if y>9.7 and abs(x)>3.1:scale*=1.6
        T=rz(rng.uniform(-pi,pi))@rx(rng.uniform(-2.31,2.38))@ry(rng.uniform(-pi,pi))
        if y<8.14 and abs(c[0])<4.41:continue
        records.append((j,c,T,scale,128+i))
    # Large silhouettes with just a little air around the centre
    for i,l in enumerate([(-2.051,5.96,3.836,1.848), (3.12,6.31,3.86,1.72),(-4.22,11.52,6.83,2.27),(4.28,10.36,5.24,1.537),(-.271,8.73,5.17,.23)]):
        x,y,z,scale=l
        j=[0,2,4,7,11][i]
        T=ry([.163,-.421,-.37,.31,.212][i])@rz([-.096,-.491,.117,-.953,.683][i])
        records.append((j,vc([x,y,z]),T,scale/rad[j],231+i))
    for j,c,T,scale,i in records:
        which=np.where(ix==j)[0]
        start=which[0]
        p0=(p[which]-centers[j])@T.T*scale
        n0=N[which]@T.T
        f0=f[g==j]-start
        mat0=mat[g==j]
        for k in (0,1):
            face=f0[mat0==k]
            if not len(face):continue
            vert,rev=np.unique(face.ravel(),return_inverse=True)
            V=np.c_[p0[vert],n0[vert],uv[which[vert]],np.tile(vc([*c,i,k]),(len(vert),1))]
            idx.append(rev+base)
            meshes.append(V)
            base+=len(V)
    return np.ascontiguousarray(np.vstack(meshes),dtype='f'),np.ascontiguousarray(np.concatenate(idx),dtype='i')
class Ink:
    def __init__(self,studio,src):
        self.r=r=studio
        ctx=self.ctx=r.ctx
        p,f=build()
        self.mesh=ctx.buffer(p),ctx.buffer(f)
        self.changes=ctx.buffer(remap(0))
        self.bin=SIM/os.environ.get('UNDERWATER','cobalt')
        self.volumes={}
        w=src('weather.glsl','oath.glsl')
        self.sky=r.program(QUAD,w+src('under.frag'))
        self.cap=r.program(w+src('swells.glsl','ceiling.vert'),w+src('swells.glsl','ceiling.frag'),
                            [(r.waterBuffers[0],'2f','horizontal')],r.waterBuffers[1])
        self.glaze=r.program(w+src('ash.vert'),w+src('ash.frag'),[(self.mesh[0],'3f 3f 3f 3f 1f 1f','pos','nor','uv','pivot','id','kind')],self.mesh[1])
        self.ink=r.program(QUAD,w+src('ink.frag'))
        self.air=r.program(w+src('air.vert'),w+src('air.frag'))
    def prepare(self,q):
        self.changes.write(remap(q.u*DUR[23]-.5))
        self.changes.bind_to_storage_buffer(7)
        a=min(84.994,max(.0,q.u*120.))
        j=int(a)
        for k in list(self.volumes):
            if not (j<=k<=j+1):
                self.volumes.pop(k).release()
        for n in (j,j+1):
            if n not in self.volumes:
                d=np.load(self.bin/f'{n:03d}.npy')
                t=self.ctx.texture3d(d.shape[::-1],1,d)
                t.repeat_x=t.repeat_y=t.repeat_z=False
                self.volumes[n]=t
            self.volumes[n].use(19+n-j)
        self.kw=dict(pigment=19,pigmentB=20,blot=a-j,origin=ORIGIN,span=EXT,screen=16,Z=17)
    def draw(self,q):
        r=self.r
        c=self.ctx
        r.image.use()
        r.image.clear(0.,0.,0.,1.,depth=1.)
        c.enable_only(0)
        r.draw(self.sky,self.kw,verts=3)
        c.enable_only(gl.DEPTH_TEST)
        if q.u>.135:r.draw(self.cap,self.kw)
        r.draw(self.glaze,self.kw)
        c.enable_only(gl.BLEND|gl.DEPTH_TEST)
        c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        r.image.depth_mask=False
        # IDs 0..26000 are water and air, only 26001..43099 are pigment.
        r.draw(self.air,self.kw,verts=6*(43100 if q.u<.572 else 26001))
        r.image.depth_mask=True
        c.enable_only(0)
        r.post.fx.use()
        r.light.use(16);r.Z.use(17)
        w=getattr(r,'roomWeight',0.)
        (r.matchTex if w else r.light).use(21)
        self.kw.update(studioWeight=w,studioCapture=21)
        r.draw(self.ink,self.kw,verts=3)
        return r.post.m
