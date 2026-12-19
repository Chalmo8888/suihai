"""Shadow, mirror and primary draws of the dawn archipelago."""
from lagoon import *
def sunFrame(p,dir,w,h,d):
    f=normal(vc(dir))
    x=normal(np.cross(-f,vc((0.,0.,1.))))
    y=normal(np.cross(x,-f))
    basis=vc([x/w,y/h,-f/d])
    mat=np.eye(4)
    mat[:3,:3]=basis
    mat[:3,3]=-basis@vc(p)
    return mat
class Ridges:
    def __init__(self,r,src,quality):
        self.r=r
        c=self.ctx=r.ctx
        self.q=q=quality
        self.dawn=src('weather.glsl','dawn.glsl')
        self.mesh=None
        self.images={}
        maps=(('rock_face_03_Diffuse',True),('rock_face_03_nor_gl',False),
              ('mossy_rock_Diffuse',True),('knotted_pine_bark_Diffuse',True),
              ('marble_cliff_05_Diffuse',True),('rock_wall_09_Diffuse',True))
        msize=[768,1280,2048,2048][q]
        for n,(name,rgb) in enumerate(maps):
            self.images[19+n]=map2d(c,name+'_2k.jpg',rgb,msize)
        self.maps=[];self.casts=[]
        for j in ([2304,1408],[3072,2048],[4480,3072],[5632,3584])[q]:
            dep=c.depth_texture((j,j))
            dep.repeat_x=dep.repeat_y=False
            dep.compare_func='<='
            dep.filter=(gl.LINEAR,gl.LINEAR)
            self.maps.append(dep)
            self.casts.append(c.framebuffer(depth_attachment=dep))
        d=[.5,.64,.75,.89][q]
        shape=tuple(max(96,round(n*d)) for n in r.size)
        self.color=tex(c,shape)
        self.depth=c.depth_renderbuffer(shape)
        self.mirror=c.framebuffer([self.color],self.depth)
        s=[704,1024,1536,2048][q]
        self.shadeTex=c.texture((s,s),1)
        self.shadeTex.repeat_x=self.shadeTex.repeat_y=False
        self.shadePass=c.framebuffer([self.shadeTex])
        self.lightpath=r.program(QUAD,self.dawn+"""
        in vec2 vUV;
        out float lum0;
        void main(){
           vec3 position=vec3(vUV*vec2(157.,262.)-vec2(67.,47.),.037);
           lum0=sunlight(position,vec3(.0,.0,1.),.026);
        }
        """)
        self.zcode=src('weather.glsl','hill.vert')
        self.tcode=self.dawn+src('hill.vert')
        self.fcode=self.dawn+src('hill.frag')
        fog_header='#define AIR_BOUNDS\n' if getattr(r,'air_bounds',False) else ''
        self.veil=r.program(QUAD,fog_header+self.dawn+src('drizzle.frag'))
        self.landQuality=-1
        self.drops=r.program(src('weather.glsl','motes.vert'),src('weather.glsl','motes.frag'))
    def activate(self,lod):
        if self.landQuality==lod:return
        if self.mesh is not None:
            for g in (self.mesh,self.primary,self.shadows):
                for o in g:o.release()
        self.landQuality=lod
        ctx=self.ctx
        v=np.load(ART/f'shoal{lod}.npy')
        if 28 in self.images:self.images[28].release()
        tex=self.images[28]=ctx.texture(v.shape[::-1],1,v)
        tex.build_mipmaps()
        tex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        tex.repeat_x=False;tex.repeat_y=False
        a,b=(np.load(ART/f'coast{lod}{k}.npy',mmap_mode='r') for k in ('v','i'))
        p,f=self.mesh=(ctx.buffer(a),ctx.buffer(b))
        al=a[:min(len(a),2090000)]
        sel=al[(al[:,8]==4.)&(al[:,2]>12.417)&(al[:,0]<-7.981)&(al[:,0]>-15.28)&(al[:,1]<1.37)&(al[:,9]>.7)]
        rng=np.random.default_rng(428119)
        subset=sel[rng.integers(0,len(sel),854)][:,[0,1,2,10]]
        twig=self.twig=ctx.buffer(np.ascontiguousarray(subset))
        self.primary=self.r.program(self.tcode,self.fcode,
            [(p,'3f 3f 2f 1f 1f 1f','position','normal','uv','material','ao','bend')],f)
        self.shadows=self.r.program(self.zcode,'void main(){}',
            [(p,'3f 28x 1f','position','bend')],f)
    def bind(self):
        for i,v in self.images.items():v.use(i)
        self.color.use(25)
        self.shadeTex.use(29)
        for j,m in enumerate(self.maps):m.use(26+j)
    def pause(self):
        if self.q>=2 and hasattr(self.r,'guard'):
            self.ctx.finish()
            self.r.guard()
    def prepare(self,st):
        r=self.r;c=self.ctx
        self.active=int(24<=st.s<30 and getattr(st,'land',True))
        if self.active:self.activate(min(2,self.q))
        self.cull=self.active and getattr(r,'cull',False)
        if self.cull and not hasattr(self,'bounds'):
            from frustum import Terrain,Draws
            lod=self.landQuality
            a,b=(np.load(ART/f'coast{lod}{k}.npy',mmap_mode='r') for k in ('v','i'))
            self.bounds=Terrain(a,b)
            self.runs=Draws(c)
        self.bind()
        near=sunFrame((.0,1.3,7.87),st.sun,23.7,17.4,117.)
        far=sunFrame((1.,56.,19.2),st.sun,131.,81.,644.)
        inv=st.vp@np.diag([1.,1.,-1.,1.])
        self.kw=dict(nearSun=near,farSun=far,bottomView=inv,islandMode=self.active,reflection=0,
                     shadowPass=0,waterline=28,penumbraMap=29,stone=19,sand=20,moss=21,bark=22,granite=23,strata=24)
        c.enable_only(gl.DEPTH_TEST)
        if self.active:
            for fb,t in zip(self.casts,[near,far]):
                fb.use();fb.clear(depth=1.)
                kw=dict(shadowPass=1,sunView=t)
                if self.cull:
                    self.runs.update(self.bounds.get(t,st,r.size,False))
                    self.runs.draw(r,self.shadows,kw)
                else:r.draw(self.shadows,kw)
            c.enable_only(0)
            self.shadePass.use()
            r.draw(self.lightpath,self.kw,verts=3)
            self.shadeTex.build_mipmaps()
            self.shadeTex.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
            c.enable_only(gl.DEPTH_TEST)
            self.pause()
            self.mirror.use();self.mirror.clear(.0,.0,.0,.0,depth=1.)
            eye=st.eye*vc([1.,1.,-1.])
            kw=dict(self.kw,VP=inv,eye=eye,reflection=1,jitter=(.0,.0))
            if self.cull:
                self.runs.update(self.bounds.get(inv,st,r.size,False))
                self.runs.draw(r,self.primary,kw)
                self.runs.update(self.bounds.get(st.vp,st,r.size,True))
            else:r.draw(self.primary,kw)
            self.color.build_mipmaps()
            self.color.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
            self.pause()
        c.enable_only(0)
        self.bind()
    def draw(self):
        if self.active:
            if self.cull:self.runs.draw(self.r,self.primary,self.kw)
            else:self.r.draw(self.primary,self.kw)
            self.pause()
    def shine(self):
        if self.active:
            self.twig.bind_to_storage_buffer(6)
            c=self.ctx
            c.enable_only(gl.BLEND|gl.DEPTH_TEST)
            c.blend_func=gl.ONE,gl.ONE
            self.r.draw(self.drops,verts=6,instances=2261)
    def mist(self):
        r=self.r
        r.post.fx.use()
        r.light.use(16);r.Z.use(17)
        # Preserve the full camera, aperture and derivatives. A scissor
        # bounds short GPU submissions to a few horizontal bands on laptops.
        stripes=getattr(r,'fog_stripes',1)
        kw=dict(self.kw,screen=16,Z=17)
        if stripes<2:r.draw(self.veil,kw,verts=3)
        else:
            w,h=r.size
            self.pause()
            try:
                for j in range(stripes):
                    y=j*h//stripes
                    r.ctx.scissor=(0,y,w,(j+1)*h//stripes-y)
                    r.draw(self.veil,kw,verts=3)
                    if j<stripes-1:self.pause()
            finally:r.ctx.scissor=None
        return r.post.m
