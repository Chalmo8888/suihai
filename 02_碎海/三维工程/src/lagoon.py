"""GPU studio for the inlaid sea and dawn: linear HDR, 3D waves and solid props."""
from world import *
from lens import uniforms,tex,fbo,Post,QUAD,bgr8
from brine import *
import cv2,os,json,argparse,time
from functools import lru_cache
import moderngl as gl
from pace import pace,temp
from timeline import CUT,DUR,SHOT,ROOM,SEA
from dataclasses import dataclass
from vessel import boatmesh,panels
cv2.setNumThreads(2)
def src(*names):
    return '\n'.join((SRC/n).read_text(encoding='utf8') for n in names)
def square(ctx,k=1):
    f=lattice((k+1,k+1));f=f[:,[0,1,2,0,2,3]].reshape(-1,3).copy()
    r=np.linspace(-1.,1.,k+1,dtype='f')
    verts=np.stack(np.meshgrid(r,r),-1)
    return ctx.buffer(verts),ctx.buffer(f)
def map2d(ctx,file,srgb=False,sz=0,components=3):
    a=readcv(ART/file,-1)
    if sz and sz<a.shape[1]:a=cv2.resize(a,(sz,round(a.shape[0]*sz/a.shape[1])),interpolation=cv2.INTER_AREA)
    if components==3:a=a[::-1,:,::-1]
    if components==1:a=a[::-1]
    kw=dict(internal_format=0x8C41) if srgb else {}
    im=ctx.texture(a.shape[:2][::-1],components,np.ascontiguousarray(a),**kw)
    im.build_mipmaps()
    im.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR;im.anisotropy=6.
    return im
def hmap(ctx,day,quality):
    tag=('8k' if day and quality>=2 else '4k' if quality>0 else '2k')
    a=readcv(ART/(['approaching_storm','kloppenheim_06_puresky'][day]+f'_hdri_{tag}.hdr'),-1)
    a=np.ascontiguousarray(a[:len(a)//2,:,::-1].clip(0,32000).astype('f2'))
    im=ctx.texture(a.shape[:2][::-1],3,a,dtype='f2')
    im.build_mipmaps()
    im.repeat_y=False
    return im
def camera(eye,at,zoom,roll=0.,far=1350.,near=.025,aspect=2.):
    forward=normal(vc(at)-vc(eye))
    right=normal(np.cross(forward,vc([0.,0.,1.])))
    up=normal(np.cross(right,forward))
    axes=np.stack([right,up,-forward],axis=1)@rz(roll)
    view=np.eye(4);view[:3,:3]=axes.T
    view[:3,3]=-axes.T@vc(eye)
    pp=np.array([[zoom*2./aspect,0,0,0],[0,zoom*2.,0,0],[0,0,-(far+near)/(far-near),-2.*far*near/(far-near)],[0,0,-1.,0.]])
    return axes,pp@view
@dataclass
class State:
    day:int=0
    s:int=1
    u:float=.52
    tm:float=26.13
    x:float=0.
    y:float=0.
    heading:float=.13
    L:float=2.45
    cover:float=.046
    burst:float=0.
    strength:float=1.
    eye:tuple=(2.83,-5.74,1.74)
    target:tuple=(0.,0.,.26)
    lens:float=50.
    roll:float=.0
    sun:tuple=(.44,.93,.382)
    f:float=0.
    ap:float=.026
    showBoat:int=1
    ev:float=.21
    wide:int=0
    slider:float=0.
    wall:tuple=(0.,0.,0.,0.)
    wallAz:float=.619
    wind:float=1.
    rain:float=.85
    mist:float=.8
    curtain:float=1.
    arc:float=0.
    arcAge:float=0.
    heave:float=0.
    pitch:float=0.
    bank:float=0.
    tilt:float=0.
    shutter:float=.42
    light:float=1.
    airspeed:float=1.
    fade:float=1.
    neon:float=1.
    flurries:float=0.
    def place(self,ocean):
        self.ag=vc([1.,1.,1.,1.])*self.strength if not self.day else vc([.083,.119,.172,.21])*self.strength
        ocean.update(self.tm,self.ag)
        h,pitch,bank=ocean.buoyancy(self.x,self.y,self.heading,self.L,self.day)
        self.pos=vc((self.x,self.y,h+self.heave))
        self.rot=rz(self.heading)@ry(pitch+self.pitch)@rx(bank+self.bank)
        if hasattr(self,'rig'):self.rig(self,ocean)
        if self.s<11 and getattr(self,'stabilise',False):
            from inertia import stabilised
            stabilised(self,ocean)
        self.model=np.eye(4);self.model[:3,:3]=self.rot*self.L;self.model[:3,3]=self.pos
        self.sun=normal(vc(self.sun))
        self.eye=vc(self.eye);self.target=vc(self.target)
        self.focus=(np.linalg.norm(self.pos-self.eye) if self.f==0 else self.f)
    def uniforms(self,size,delta=(0.,0.,0.,0.)):
        zoom=self.lens/18.
        axis,vp=camera(self.eye,self.target,zoom,self.roll,aspect=size[0]/size[1])
        pupil=vc(delta[2:4])*self.ap
        offset=axis[:,:2]@pupil
        moved=self.eye+offset
        vp[:3,3]-=vp[:3,:3]@offset
        vp[3,3]-=vp[3,:3]@offset
        jitter=vc(delta[:2])-pupil*(size[1]*zoom/self.focus)
        self.axis=axis;self.vp=vp
        return dict(day=self.day,tm=float(self.tm),burst=float(self.burst),sun=vc(self.sun),cover=float(self.cover),ag=self.ag,res=size,zoom=zoom,
                    eye=moved,axis=axis,VP=vp,jitter=jitter,roll=float(self.roll),model=self.model,inverseBoat=self.rot.T,
                    wind=self.wind,rain=self.rain,mist=self.mist,curtain=self.curtain,arc=self.arc,arcAge=self.arcAge,tilt=self.tilt,light=self.light,airspeed=self.airspeed,
                    flurries=self.flurries,shot=self.s,unit=self.u,
                    boat=self.pos,boatLen=float(self.L),focus=float(self.focus),ap=float(self.ap),showBoat=self.showBoat,wakeDist=3.4,wakeCourse=getattr(self,'course',(0.,0.,1.,0.)),slider=self.slider,wall=self.wall,wallAz=self.wallAz,
                    waterCenter=linear2(self.pos[:2],self.eye[:2],.427),extent=(2.65,5.69) if self.wide else (1.431,5.286))
def linear2(a,b,h):return a+(b-a)*h
SKY_FRAG="""in vec2 vUV;
out vec4 color;
void main(){
 vec3 rd=eye_ray(vUV);
 vec3 c=viewsky(rd,0.);
 float altitude=rd.z;
 if(day==1){
   float sn=length(sun-rd);
   float limit=sm(.41,2.12,lum(c));
   c+=vec3(25.,17.,6.7)*(.46+.54*limit)*sm(.0128,.0118,sn)+vec3(1.,.437,.065)*1.54*exp(-sn*37.);
   c+=vec3(1.3,.51,.12)*.461*exp(-abs(rd.z-sun.z)*31.)*exp(-sn*8.);
 }
 c=mix(airColor(rd),c,day==1?sm(-.051,.018,altitude):sm(-.055,.062,altitude));
 color=vec4(c,1.);
}
"""
class SeaStudio:
    def __init__(self,size,quality=0):
        self.size=size;self.quality=quality
        self.ctx=ctx=gl.create_standalone_context(require=450)
        self.post=Post(size,ctx)
        self.images={}
        # Accumulate small increments in 32-bit float. The 16-bit film
        # curve is applied once, after the whole exposure is integrated.
        self.integral=tex(ctx,size,4,'f4') if quality>=2 else self.post.inp
        self.accum=ctx.framebuffer([self.integral])
        cloud=np.load(ART/'mist.npy')
        self.cloud=ctx.texture3d(cloud.shape[:3],4,cloud);self.cloud.build_mipmaps()
        self.foam=map2d(ctx,'spindrift.png')
        if not (ART/'keel.npy').exists():
            import keel
            keel.bake()
        flow=np.load(ART/'keel.npy')
        self.images[30]=ctx.texture(flow.shape[1::-1],4,flow,dtype='f2')
        self.images[30].repeat_x=False;self.images[30].repeat_y=False
        self.images[30].build_mipmaps()
        self.steady=self.images[30]
        self.transient=None
        self.last_wake=None
        self.unsteady=os.environ.get('WAKE_FIELD','preview')
        self.cull=False
        self.wake_limit=None
        self.hdr=[hmap(ctx,i,quality) for i in [0,1]]
        # Atmospheric hemisphere radioance cache, stored in equirectangular coordinates
        sw=[2048,3072,4352,5120][quality]
        self.vault,self.dome=fbo(ctx,(sw,sw//4))
        self.dome.repeat_x=True
        self.dome.repeat_y=False
        self.Z=ctx.depth_texture(size)
        self.Z.compare_func=''
        self.Z.repeat_x=False;self.Z.repeat_y=False
        self.light=tex(ctx,size)
        self.image=ctx.framebuffer([self.light],self.Z)
        self.bands=Sea(ctx)
        self.wallBuffers=square(ctx,192)
        self.lastJet=None
        self.jetBuffers=(ctx.buffer(reserve=24*470000),ctx.buffer(reserve=12*940000))
        self.waterBuffers=square(ctx,[564,916,1376,1700][quality])
        zeus=np.load(ART/'zeus.npy')
        self.images[18]=ctx.texture(zeus.shape[1::-1],4,zeus)
        self.images[18].repeat_x=False;self.images[18].repeat_y=False
        self.images[18].build_mipmaps()
        self.images.update({12:map2d(ctx,'qinghua.png',True),13:map2d(ctx,'kiln.png'),14:map2d(ctx,'washi.png'),15:map2d(ctx,'vermilion.png')})
        vv,ff,_=boatmesh()
        self.boatBuffers=ctx.buffer(vv),ctx.buffer(ff)
        records=[]
        for v,side,k,n in panels():
            for a in range(len(v)-2):
                records.extend([[*v[0],k],[*(v[a+1]-v[0]),0],[*(v[a+2]-v[0]),0]])
        self.rayData=ctx.buffer(np.array(records,dtype='f'))
        self.faceCount=len(records)//3
        self.init()
        from breakers import Breakers
        self.breakers=Breakers(self,src)
    def program(self,vert,frag,buf=None,index=None):
        header='#version 450 core\n#define QUALITY %d\n#define CLOUD_STEPS %d\n'%(self.quality,[35,48,64,84][self.quality])
        sh=self.ctx.program(vertex_shader=header+vert if '#version' not in vert else vert,fragment_shader=header+frag)
        const=dict(faceCount=self.faceCount,d0=0,n0=1,d1=2,n1=3,d2=4,n2=5,d3=6,n3=7,vapor=8,foam=9,vault=10,sky=11,period=PERIODS,
                   qing=12,kilnTex=13,washi=14,seal=15,zeus=18,mirror=25,nearMap=26,farMap=27,shipWave=30,arcFoam=31)
        uniforms(sh,**const)
        if 'sw' in sh:
            sh['sw'].write(np.ascontiguousarray(SWELL[:,:4],dtype='f'))
            sh['phase'].write(np.ascontiguousarray(SWELL[:,4:],dtype='f'))
        vao=self.ctx.vertex_array(sh,buf or [],index)
        return sh,vao
    def init(self):
        weather=src('weather.glsl')
        self.flax=self.program(weather+src('flax.vert'),weather+src('origami.glsl','flax.frag'),[(self.boatBuffers[0],'3f 3f 8x 1f','position','normal','kind')],self.boatBuffers[1])
        self.thunder=self.program(QUAD,weather+src('thunder.glsl'))
        self.cliff=self.program(weather+src('china.glsl','cliff.vert'),weather+src('china.glsl','cliff.frag'),[(self.wallBuffers[0],'2f','horizontal')],self.wallBuffers[1])
        self.jet=self.program(weather+src('fountain.vert'),weather+src('fountain.frag'),[(self.jetBuffers[0],'3f 3f','position','normal')],self.jetBuffers[1])
        self.back=self.program(QUAD,weather+SKY_FRAG)
        self.squall=self.program(QUAD,weather+src('squall.frag'))
        self.sum=self.program(QUAD,weather+"""in vec2 vUV;out vec4 color;
uniform sampler2D bufferA; uniform float wt;
void main(){vec3 c=min(texelFetch(bufferA,ivec2(gl_FragCoord.xy),0).rgb,vec3(112.));color=vec4(c*wt,1.);}
""")
        self.water=self.program(weather+src('swells.glsl','ocean.vert'),weather+src('swells.glsl','origami.glsl','china.glsl','dawn.glsl','surf.glsl'),
                                [(self.waterBuffers[0],'2f','horizontal')],self.waterBuffers[1])
    def bind(self,st):
        self.bands.bind()
        self.rayData.bind_to_storage_buffer(4)
        self.cloud.use(8);self.foam.use(9);self.hdr[st.day].use(10);self.dome.use(11)
        for n,t in self.images.items():t.use(n)
    def draw(self,program,kw=None,verts=-1,instances=-1):
        sh,v=program
        uniforms(sh,**self.values)
        if kw:uniforms(sh,**kw)
        v.render(vertices=verts,instances=instances)
    def moving_surface(self,st):
        if st.s not in (25,27,28,29,30,31) or self.unsteady=='off':
            self.images[30]=self.steady
            return
        from wakefield import axes,file
        s=st.s;n=min(int(DUR[s])-1,max(0,int(st.u*DUR[s])))
        if self.last_wake!=(s,n):
            path=file(s,n)
            if not path.exists():
                if self.unsteady=='required':raise FileNotFoundError(str(path))
                self.images[30]=self.steady
                return
            data=np.load(path)
            if self.transient is None:
                self.transient=tex(self.ctx,data.shape[1::-1])
            self.transient.write(data)
            self.wake_limit=float(np.max(np.abs(data[...,0].astype('f'))))*1.28*abs(axes(st.s)[2])+.001
            self.transient.build_mipmaps(0,4)
            self.last_wake=(s,n)
        self.images[30]=self.transient
        st.course=tuple(axes(st.s))
    def prepare(self,st):
        st.place(self.bands)
        self.moving_surface(st)
        if st.s>=24:
            from lap import optics as reflected_view
            reflected_view(self,st)
        if st.s==7 and 31 not in self.images:
            if not (ART/'eddy.npy').exists():
                import eddy
                eddy.bake()
            a=np.load(ART/'eddy.npy')
            arc=self.ctx.texture3d(a.shape[2::-1],2,a)
            arc.repeat_x=False;arc.repeat_y=False;arc.repeat_z=False
            arc.filter=gl.LINEAR,gl.LINEAR
            self.images[31]=arc
        if st.s in (9,10) and st.flurries>.001:
            key=(st.s,min(int(DUR[st.s])-1,max(0,int(DUR[st.s]*st.u))))
            if key!=self.lastJet:
                from fountain import prepare
                with np.load(prepare(*key)) as record:
                    p,f=record['p'],record['f']
                for b,array in zip(self.jetBuffers,(p,f)):
                    if b.size<array.nbytes:b.orphan(array.nbytes)
                    b.write(array)
                self.jetCount=f.size
                self.lastJet=key
        self.values=st.uniforms(self.size)
        self.bind(st)
        if st.s==23:
            if not hasattr(self,'ink'):
                from undertow import Ink
                self.ink=Ink(self,src)
                self.bind(st)
            self.ink.prepare(st)
            return
        self.cutwater=self.cull and self.quality==2 and (not st.day or not st.showBoat or (self.wake_limit is not None and st.course[-1]>.0))
        if self.cutwater:
            if not hasattr(self,'oceanRuns'):
                from frustum import Water,Draws
                self.oceanBounds,self.oceanRuns=Water(),Draws(self.ctx)
            self.oceanBounds.wake_limit=self.wake_limit
            self.oceanRuns.update(self.oceanBounds.get(self.bands,st,self.values,self.size))
        self.ctx.enable_only(0)
        self.vault.use()
        self.draw(self.thunder,verts=3)
        self.dome.build_mipmaps()
        self.dome.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        self.breakers.compute(st,self.values)
        if st.s>=24:
            if not hasattr(self,'land'):
                from coast import Ridges
                self.land=Ridges(self,src,self.quality)
                self.bind(st)
            self.land.prepare(st)
    def scene(self,st):
        if st.s==23:return self.ink.draw(st)
        c=self.ctx
        self.image.use();self.image.clear(0.,0.,0.,1.,depth=1.)
        c.enable_only(0)
        self.draw(self.back,verts=3)
        c.enable_only(gl.DEPTH_TEST)
        if st.wall[3]>.05:self.draw(self.cliff)
        if st.s>=24:self.land.draw()
        waterKw=self.land.kw if st.s>=24 else dict(islandMode=0)
        if self.cutwater:self.oceanRuns.draw(self,self.water,waterKw)
        else:self.draw(self.water,waterKw)
        if st.showBoat:self.draw(self.flax)
        if st.s in (9,10) and st.flurries>.001 and self.jetCount>3:
            c.enable_only(0)
            self.post.fx.use()
            self.light.use(16)
            self.draw(self.sum,dict(wt=1.,bufferA=16),verts=3)
            self.image.use()
            c.enable_only(gl.DEPTH_TEST)
            self.post.m.use(16)
            self.draw(self.jet,dict(bufferA=16),verts=self.jetCount)
        self.image.depth_mask=False
        self.breakers.draw(self.values)
        if st.s>=24:self.land.shine()
        self.image.depth_mask=True
        c.enable_only(0)
        if st.s>=24:return self.land.mist()
        if not st.day and st.s!=0 and st.mist>.001:
            self.post.fx.use()
            self.light.use(16);self.Z.use(17)
            self.draw(self.squall,dict(screen=16,Z=17),verts=3)
            return self.post.m
        return self.light
    def warmroom(self,center):
        """Linear-light match of the moving set into the underwater macro."""
        self.roomWeight=0.
        if center.s!=23:return
        from relay import stem,weight
        w=weight(center.u)
        if w==0.:return
        from desk import join
        n=int(center.u*DUR[23])
        b=stem(n)
        size=3840
        if self.size[0]!=size and getattr(self,'testplates',False):
            b=b.parent/'check'/b.name
            size=self.size[0]
        if not b.with_suffix('.ready').exists():
            if self.size[0]==3840 and not getattr(self,'ignoreplates',False):
                raise RuntimeError('Missing matching exposure '+str(b))
            return
        im,data=join(b,size)
        if size==3840 and n<9:
            from specular import refine
            refine(im,n)
        if size!=self.size[0]:
            im=cv2.resize(im.astype('f'),self.size,interpolation=cv2.INTER_AREA).astype('f2')
        self.post.studio(im,data,time=((CUT[23]+n)/FPS-48.)*.499)
        if not hasattr(self,'matchFB'):
            self.matchFB,self.matchTex=fbo(self.ctx,self.size)
        self.ctx.copy_framebuffer(self.matchFB,self.post.fx)
        self.roomWeight=w
    def exposure(self,getstate,n,d,ticks,smooth):
        center=getstate(0.)
        samples=optics(n,d)
        self.warmroom(center)
        c=self.ctx
        self.accum.use()
        self.accum.clear()
        for i,sample in enumerate(samples):
            if i%d==0:
                ft=((i//d+.5)/n-.5)*center.shutter*ticks
                st=getstate(ft)
                self.prepare(st)
            self.values=st.uniforms(self.size,sample)
            hdr=self.scene(st)
            self.accum.use()
            hdr.use(0)
            c.enable_only(gl.BLEND)
            c.blend_func=gl.ONE,gl.ONE
            self.draw(self.sum,dict(bufferA=0,wt=1./len(samples)),verts=3)
            c.enable_only(0)
            self.bands.textures[0][1].use(0)
            if self.quality>=2 and smooth:
                c.finish()
                if hasattr(self,'guard'):self.guard()
                else:pace(1.6)
    def surface_transition(self,getstate,n,d,frame,ticks,smooth):
        from take import take
        center=getstate(0.)
        j=center.u*DUR[24]
        if not hasattr(self,'caps'):
            self.caps=(fbo(self.ctx,self.size),fbo(self.ctx,self.size,4,'f4'),self.post.program('daybreak.glsl'))
        (water,deep),(pool,mixed),program=self.caps
        def ascent(dt):return take(23,1.+(j+dt)/DUR[23])
        # Even after the cut the old camera still travels through water.
        # Both shutters are integrated independently. In particular this
        # is not a freeze frame or an optical-flow retiming of the exit.
        if self.quality>=2:
            from expose import BUDGET
            tn,td=BUDGET[23]
        else:tn,td=n,d
        self.exposure(ascent,tn,td,ticks,smooth)
        self.ctx.copy_framebuffer(water,self.accum)
        self.exposure(getstate,n,d,ticks,smooth)
        weight=step(-.15,21.9,j)
        old=ascent(0.)
        deep.use(0);self.integral.use(1)
        self.post.quad(program,pool,seaExposure=0,skyExposure=1,values=(old.ev,center.ev),progress=weight)
        rgb=self.post.curve(mixed,mode=3,submerged=1.-weight,frame=float(frame),halation=blend(old.neon,center.neon,weight))
        return rgb[::-1].copy()
    def render(self,getstate,n=4,d=1,frame=0.,ticks=1.,smooth=True):
        center=getstate(0.)
        if center.s==24 and center.u*DUR[24]<22. and not getattr(self,'bare',False):
            return self.surface_transition(getstate,n,d,frame,ticks,smooth)
        self.exposure(getstate,n,d,ticks,smooth)
        if center.s==10 and hasattr(self,'harbour'):return self.harbour.expose(center)
        w=self.roomWeight
        rgb=self.post.curve(self.integral,mode=3 if center.s>=24 else 1+center.day,ev=center.ev*(1.-w),halation=blend(center.neon,1.,w),stage=w,fade=center.fade,frame=float(frame),read=center.s!=31)
        if center.s==31:
            if not hasattr(self,'title'):
                from titlepage import Title
                self.title=Title(self)
            rgb=self.title.expose(rgb,center.u*(DUR[31]/FPS),frame)
            rgb=rgb.clip(0.,1.)
        return rgb[::-1].copy()
    def preview(self,st):
        self.prepare(st)
        q=self.scene(st)
        rgb=self.post.curve(q,mode=1+st.day,ev=st.ev)
        return bgr8(rgb[::-1])
@lru_cache(None)
def optics(n,d=1):
    """Pixel and pupil samples stratified independently, across shutter times."""
    N=n*d
    if N==1:return np.zeros((1,4))
    i=np.arange(N)
    r=np.sqrt((i+.5)/N);t=i*2.39996322972865
    # permute radial strata over time
    rng=np.random.default_rng(35111)
    p=rng.permutation(N)
    q=np.stack([np.mod(.5+.7548776662466927*i,1.),np.mod(.5+.569840290998*i,1.)],1)
    q=(q-np.mean(q,axis=0))*1.135
    return np.c_[q,(r*np.cos(t))[p],(r*np.sin(t))[p]]
def test(j):
    q=State()
    if j==1:
        q.tm=28.42;q.eye=(1.33,-6.4,.671);q.target=(0,0,-.36);q.lens=28.;q.sun=(.263,1.,.212)
    if j==2:
        q.tm=29.809;q.eye=(1.,-6.,1.911);q.target=(0.,0.,.23);q.lens=39.;q.sun=(.1,.86,.258)
    if j==3:
        q.tm=34.12;q.eye=(3.,-10.,2.84);q.target=(0.,0.,1.831);q.lens=32.;q.cover=.127;q.sun=(-.49,1.,.318)
    if j==4:
        q.tm=12.37;q.eye=(1.38,-3.01,1.119);q.target=(0,0,.46);q.lens=46.;q.cover=-.008;q.sun=(-.24,1.,.246)
    if j>=5:
        q.tm=14.48+j;q.day=1;q.sun=(.055,1.,.043);q.cover=.1;q.eye=(0,-7.,.97);q.target=(0,0,.29);q.lens=42.;q.ev=-1.
        if j==6:q.eye=(-2.,-5.,3.);q.target=(0,0,1.85);q.lens=32.;q.sun=(.43,1.,.094)
        if j==7:q.eye=(1.,-15.,4.2);q.target=(0.,0.,-2.8);q.lens=36.;q.sun=(-.08,1.,.051)
    return q
def cli():
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('shots',nargs='*',type=int)
    p.add_argument('--w',type=int,default=1040)
    p.add_argument('--q',type=int,default=0)
    args=p.parse_args()
    c=time.time();r=SeaStudio((args.w,args.w//2),args.q)
    print('START',time.time()-c,flush=True)
    for j in args.shots or range(8):
        start=time.time()
        st=test(j)
        rgb=r.preview(st)
        name='%s_%02d.jpg'%(args.name,j)
        writecv(PRE/name,rgb,[cv2.IMWRITE_JPEG_QUALITY,96])
        print(name,st.pos.round(3),round(time.time()-start,3),temp(),flush=True)
        pace(0.)
    r.ctx.release()
if __name__=='__main__':cli()
