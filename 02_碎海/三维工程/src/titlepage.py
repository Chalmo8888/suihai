"""The closing title. Stroke timing is authored here, inside a static ink mask.
All light, ink, reflections and moving particles are drawn in the film renderer.
"""
from world import *
import moderngl as gl
from lens import QUAD,uniforms
import numpy as np
from brush import OPEN,CLOSE,LEAD
def routes():
    p=ART/'timetable.npy'
    if not p.exists():
       from brush import bake
       bake()
    return np.load(p)
class Title:
    def __init__(self,renderer):
        from lagoon import map2d,src
        self.r=renderer
        ctx=self.ctx=renderer.ctx
        self.ink=map2d(ctx,'lettering.png')
        self.ink.repeat_x=self.ink.repeat_y=False
        a=routes()
        self.start=ctx.texture(a.shape[:2][::-1],4,a,dtype='f2')
        self.start.repeat_x=self.start.repeat_y=False
        self.start.filter=gl.LINEAR,gl.LINEAR
        if not (ART/'carbon.npy').exists():
            from carbon import bake as run_carbon
            run_carbon()
        wet=np.load(ART/'carbon.npy')
        self.bleed=ctx.texture(wet.shape[1::-1],4,wet,dtype='f2')
        self.bleed.repeat_x=self.bleed.repeat_y=False
        self.bleed.filter=gl.LINEAR,gl.LINEAR
        notes=src('weather.glsl','inkwell.glsl')
        self.card=renderer.program(QUAD,notes+src('gold.glsl','paper.frag'))
        self.first=renderer.program(QUAD,notes+src('gold.glsl','calligraphy.frag'))
        self.kw=dict(plate=0,letters=1,timeMap=2,imbibe=4,washi=14,seal=15,gildClock=16,sparkles=17)
        self.empty=self.ctx.texture((1,1),4,bytes(4))
        self.empty.repeat_x=self.empty.repeat_y=False
    def gold_pass(self,time):
        ctx=self.ctx
        if not hasattr(self,'pollen'):
            if not (ART/'aurum.npy').exists() or not (ART/'leaf.npy').exists():
                from tidefoil import bake as bake_gold
                bake_gold()
            g=np.load(ART/'aurum.npy')
            self.ignition=ctx.texture(g.shape[:2][::-1],4,g,dtype='f2')
            self.ignition.repeat_x=self.ignition.repeat_y=False
            self.ignition.filter=gl.LINEAR,gl.LINEAR
            self.layer=ctx.texture(self.r.size,4,dtype='f2')
            self.layer.repeat_x=self.layer.repeat_y=False
            self.flecks=ctx.framebuffer([self.layer])
            self.flakes=ctx.buffer(np.load(ART/'leaf.npy'))
            sh=ctx.program(vertex_shader=(SRC/'aurum.vert').read_text(encoding='utf8'),
                           fragment_shader=(SRC/'aurum.frag').read_text(encoding='utf8'))
            self.pollen=(sh,ctx.vertex_array(sh,[(self.flakes,'4f 4f','place','motion')]))
        self.flecks.use()
        self.flecks.clear()
        sh,vao=self.pollen
        uniforms(sh,t=float(time),size=self.r.size)
        ctx.enable_only(gl.BLEND|gl.PROGRAM_POINT_SIZE)
        ctx.blend_func=gl.ONE,gl.ONE
        vao.render(mode=gl.POINTS)
        self.layer.build_mipmaps(0,7)
        self.layer.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        self.layer.use(17)
        self.ignition.use(16)
        ctx.enable_only(0)
    def expose(self,film,seconds,frame,style=0):
        r=self.r
        ctx=self.ctx
        ctx.enable_only(0)
        if style==0 and 7.18<seconds<10.54:self.gold_pass(seconds)
        else:
            self.empty.use(16)
            self.empty.use(17)
        draw=r.post.fx
        draw.use()
        film.use(0);self.ink.use(1);self.start.use(2);self.bleed.use(4)
        r.images[14].use(14);r.images[15].use(15)
        extra=dict(self.kw,sec=float(seconds),tick=float(frame),layoutMode=style)
        r.draw(self.first if style in (0,3) else self.card,extra,verts=3)
        return np.frombuffer(draw.read(components=3,alignment=1,dtype='f2'),dtype='f2').reshape(r.size[1],r.size[0],3)
