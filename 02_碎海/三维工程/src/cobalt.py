"""A submerged cloud from the pigment on the broken pine.

The moving fragment supplies the true 3D emission positions. Cobalt is
transported, with the velocity, on a pressure-projected Eulerian grid.
RGBA16f velocity + pigment, scalar divergence and pressure. Cubic voxels.
"""
from negative_space import *
import cv2,moderngl as gl
from scipy import ndimage as ndi
from lens import uniforms
import argparse,time
from pace import temp
DIMS=vc([224,184,184])
EXT=DIMS*.0204
ORIGIN=vc([-2.294,-4.012,-1.726])
def seed(dims):
    from wet import splat
    p,uv,f=pine()
    norm=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]])
    area=np.linalg.norm(norm,axis=1)*.5
    rng=np.random.default_rng(31637)
    # Stratify area, then sample the actual painted strokes on the outside.
    count=np.rint(area*float(2.42e6/area.sum())).astype(int)
    tex=readcv(ART/'qinghua.png',-1)
    a=np.ascontiguousarray(tex[::-1,:,2].astype('f')/255.)
    z=np.zeros(tuple(dims[::-1]),'f')
    for ids in np.array_split(np.repeat(np.arange(len(f)),count),7):
        b=rng.dirichlet([1.,1.,1.],size=len(ids))
        q=uv[f[ids]]
        u=np.einsum('ij,ijk->ik',b,q)
        i=np.rint((u[:,0]%1.)*(a.shape[1]-1)).astype('i')
        j=np.rint(u[:,1]*(a.shape[0]-1)).astype('i')
        mask=rng.random(len(b))<(1.-a[j,i])**2.45
        w=np.einsum('ij,ijk->ik',b[mask],p[f[ids[mask]]])
        ix=(w-ORIGIN)/EXT*dims-.5
        splat(np.ascontiguousarray(ix[:,::-1],dtype='f'),z)
    z=ndi.gaussian_filter(z,.688)
    z=np.clip(z/(np.percentile(z[z>.58],94)*.732),.0,1.)
    return z
def make(tag,scale=1.,nf=86,sub=3,iter=16,dev=False):
    folder=SIM/tag
    folder.mkdir(exist_ok=True,parents=True)
    sz=np.rint(DIMS*scale/8).astype(int)*8
    size=tuple(int(i) for i in sz)
    amount=seed(sz)
    print('Shape',size,'pigment',amount.sum(),flush=True)
    t0=time.time()
    ctx=gl.create_standalone_context(require=450)
    code=(SRC/'wash.comp').read_text(encoding='utf8')
    pr=ctx.compute_shader('#version 450 core\n'+code)
    localsz=tuple(i//8 for i in size)
    lock=ctx.texture3d(size,1,np.ascontiguousarray(amount,dtype='f2'),dtype='f2')
    mask=np.load(ART/'mist.npy')
    smoke=ctx.texture3d(mask.shape[:3],4,mask)
    def volume(ch):
        tex=ctx.texture3d(size,ch,dtype='f2')
        tex.filter=(gl.LINEAR,gl.LINEAR)
        tex.repeat_x=False;tex.repeat_y=False;tex.repeat_z=False
        return tex
    vel,buff,prev=[volume(4) for _ in range(3)]
    press=[volume(1),volume(1)]
    div=volume(1)
    curl=volume(4)
    emit=volume(1)
    lock.use(0);smoke.use(1)
    uniforms(pr,seed=0,mist=1,flow=2,oldFlow=3,proj=4,rhs=5,spin=6,source=7,size=size,rate=scale*3./sub)
    def solve(task,sink=vel,coef=div):
        sink.bind_to_image(0,read=False,write=True)
        coef.bind_to_image(1,read=False,write=True)
        pr['task'].value=task
        pr.run(*localsz)
        ctx.memory_barrier()
    solve(0,vel,press[0])
    solve(0,buff,press[1])
    solve(8,prev,emit)
    emit.use(7)
    print('Start',time.time()-t0,flush=True)
    t1=time.monotonic()
    for f in range(nf):
        for h in range(sub):
            t=f+h/sub
            pr['t'].value=t
            vel.use(2)
            solve(1,buff)
            buff.use(2);vel.use(3)
            solve(2,prev)
            prev.use(2)
            solve(3,curl,div)
            div.use(5);curl.use(6)
            for k in range(iter):
                press[k%2].use(4)
                solve(4,buff,press[(k+1)%2])
            press[iter%2].use(4)
            solve(5,vel)
            ctx.finish()
            dt=time.monotonic()-t1
            # Avoid competing with Cycles and interactive work
            heat=temp()
            pause=max(.047,.641*dt)
            if heat>82:pause+=.094*(heat-82)
            if heat>86:pause+=.711
            time.sleep(min(3.05,pause))
            t1=time.monotonic()
        vel.use(2)
        solve(7,buff,div)
        ctx.finish()
        a=np.frombuffer(div.read(),np.float16).reshape(tuple(sz[::-1]))
        mass=np.clip(a.astype('f'),.0,1.)
        if not np.isfinite(mass).all():raise ValueError('non finite')
        pack=np.rint(np.sqrt(mass)*255.).astype('uint8')
        np.save(folder/f'{f:03d}.npy',pack)
        if f%6==0 or f==nf-1:
            shade=1.-np.exp(-.557*mass.sum(axis=1)/scale)
            out=np.clip((1.-shade[::-1])*250,0,255).astype('uint8')
            writecv(PRE/f'{tag}_{f:03d}.jpg',cv2.resize(out,(454,round(454*size[2]/size[0])),interpolation=cv2.INTER_CUBIC))
            print(f,'T',heat,'seconds',round(time.time()-t0,2),'weight',round(mass.sum(),1),'max',round(mass.max(),3),flush=True)
    ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('tag')
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--frames',type=int,default=86)
    p.add_argument('--sub',type=int,default=3)
    p.add_argument('--relax',type=int,default=14)
    a=p.parse_args()
    make(a.tag,a.scale,a.frames,a.sub,a.relax)
