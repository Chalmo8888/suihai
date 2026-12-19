"""Cull spray on the GPU and sort 8-byte depth keys for stable transparency."""
from world import *
from lens import uniforms
from brine import SWELL,PERIODS
import moderngl as gl
class Breakers:
    def __init__(self,studio,getsrc):
        ctx=self.ctx=studio.ctx
        self.quality=q=studio.quality
        self.limit=688000+79200+5592+15000
        self.depth=ctx.buffer(reserve=self.limit*8)
        self.ordered=ctx.buffer(reserve=self.limit*4)
        self.peak=0
        self.packed=ctx.buffer(reserve=48*self.limit)
        self.cmd=ctx.buffer(reserve=16)
        weather=getsrc('weather.glsl')
        self.emit=c=ctx.compute_shader('#version 450 core\n'+weather+getsrc('swells.glsl','fly.comp'))
        uniforms(c,d0=0,n0=1,d1=2,n1=3,d2=4,n2=5,d3=6,n3=7,period=PERIODS,limit=self.limit)
        c['sw'].write(np.ascontiguousarray(SWELL[:,:4],dtype='f'))
        c['phase'].write(np.ascontiguousarray(SWELL[:,4:],dtype='f'))
        self.shader,self.vao=studio.program(weather+getsrc('spray.vert'),weather+getsrc('spray.frag'))
    def compute(self,q,cam):
        ctx=self.ctx
        self.packed.bind_to_storage_buffer(0)
        self.cmd.bind_to_storage_buffer(1)
        self.depth.bind_to_storage_buffer(2)
        self.cmd.write(np.array([6,0,0,0],dtype='u4'))
        n,r,b,f=(688000,79200,5592,15000)
        if q.s==0 and q.u<=.52:n=r=b=0
        if q.day:n=r=b=f=0
        if q.flurries<.0001:f=0
        if not q.showBoat:b=0
        self.count=n+r+b+f
        scale=1.
        if self.count==0:return
        uniforms(self.emit,**cam,no=n,rn=r,bw=b,heroCount=f,shutterSpan=.0041*(1.-.81*q.flurries),rescale=scale)
        self.emit.run((self.count+127)//128)
        ctx.memory_barrier()
        self.alive=int.from_bytes(self.cmd.read(4,offset=4),'little')
        self.peak=max(self.peak,self.alive)
        assert self.alive<=self.count<=self.limit
        if self.alive:
            keys=np.frombuffer(self.depth.read(self.alive*8),dtype='<u8')
            order=np.argsort(keys).astype('<u4')
            self.ordered.write(order)
    def draw(self,cam):
        if self.count==0 or self.alive==0:return
        self.ordered.bind_to_storage_buffer(2)
        c=self.ctx
        c.enable_only(gl.BLEND|gl.DEPTH_TEST)
        c.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        uniforms(self.shader,**cam)
        self.packed.bind_to_storage_buffer(0)
        self.vao.render_indirect(self.cmd,count=1)
        c.enable_only(0)
