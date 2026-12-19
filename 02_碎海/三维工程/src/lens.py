"""HDR finishing on linear OpenEXR / linear OpenGL buffers, before the film curve."""
from world import *
import moderngl as gl
import json,OpenEXR
import cv2
cv2.setNumThreads(3)
OpenEXR.set_global_thread_count(4)
QUAD="""#version 450 core
out vec2 vUV;
void main(){
 vec2 p=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
 vUV=p;
 gl_Position=vec4(p*2.-1.,0.,1.);
}
"""
def read(frame):
    f=OpenEXR.File(str(frame))
    ch={k:v.pixels for part in f.parts for k,v in part.channels.items()}
    im=ch['ViewLayer.Combined']
    d=ch['ViewLayer.Mist.Z']
    im[...,3]=d
    m=frame.with_suffix('.json')
    cam=json.loads(m.read_text()) if m.exists() else None
    return im,cam
def tex(ctx,size,n=4,tp='f2'):
    t=ctx.texture(size,n,dtype=tp)
    t.repeat_x=False;t.repeat_y=False
    return t
def fbo(ctx,size,n=4,tp='f2'):
    a=tex(ctx,size,n,tp)
    return ctx.framebuffer([a]),a
def uniforms(shader,**kv):
    for k,v in kv.items():
        if k not in shader:continue
        if isinstance(v,np.ndarray):v=tuple(v.T.reshape(-1))
        elif isinstance(v,list):v=tuple(v)
        shader[k].value=v
class Post:
    def __init__(self,size,ctx=None):
        self.size=size
        self.ctx=ctx or gl.create_standalone_context(require=450)
        ctx=self.ctx
        self.inp=tex(ctx,size)
        self.fx,self.m=fbo(ctx,size)
        self.output,self.out=fbo(ctx,size)
        self.atm=self.program('lantern.glsl')
        p=ctx.program(vertex_shader=(SRC/'dust.vs').read_text(),fragment_shader=(SRC/'dust.fs').read_text())
        self.dust=(p,ctx.vertex_array(p,[]))
        self.grade=self.program('grade.glsl')
    def program(self,path):
        prog=self.ctx.program(vertex_shader=QUAD,fragment_shader='#version 450 core\n'+(SRC/path).read_text(encoding='utf8'))
        return (prog,self.ctx.vertex_array(prog,[]))
    def quad(self,p,fb,**kw):
        shader,vao=p
        uniforms(shader,res=self.size,**kw)
        fb.use();vao.render(mode=gl.TRIANGLES,vertices=3)
    def studio(self,im,data,time=0.,**kw):
        self.ctx.enable_only(0)
        self.inp.write(np.ascontiguousarray(im))
        self.inp.use(0)
        if data:
            mat=vc(data['camera'])
            self.quad(self.atm,self.fx,img=0,origin=mat[:3,3],rot=mat[:3,:3],lens=data['lens'],
                      aperture=data['aperture'],d_f=np.linalg.norm(vc(data['focus'])-mat[:3,3]),
                      time=time,**kw)
            self.ctx.enable(gl.BLEND)
            self.ctx.blend_func=gl.ONE,gl.ONE
            uniforms(self.dust[0],img=0,res=self.size,origin=mat[:3,3],rot=mat[:3,:3],lens=data['lens'],
                      aperture=data['aperture'],d_f=np.linalg.norm(vc(data['focus'])-mat[:3,3]),time=time)
            self.dust[1].render(vertices=6*12828)
            self.ctx.disable(gl.BLEND)
        else:self.ctx.copy_framebuffer(self.fx,self.ctx.framebuffer([self.inp]))
        return self.m
    def curve(self,hdr=None,mode=0,ev=0.,halation=1.,fade=1.,frame=0.,sepia=0.,grain=1.,read=True,stage=0.,submerged=0.):
        src=self.m if hdr is None else hdr
        src.build_mipmaps(0,8)
        src.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
        src.use(0)
        self.quad(self.grade,self.output,img=0,mode=mode,ev=ev,halation=halation,fade=fade,frame=frame,sepia=sepia,grain=grain,stage=stage,submerged=submerged)
        if read:return np.frombuffer(self.output.read(components=3,alignment=1,dtype='f2'),dtype='f2').reshape(self.size[1],self.size[0],3)
        return self.out
def bgr8(rgb):
    return np.clip(rgb[...,::-1].astype('f')*255.+.5,0,255).astype('uint8')
def look(files,stem,small=False,ev=0.):
    ctx=gl.create_standalone_context(require=450)
    proc={}
    for file in files:
        a,b=read(file)
        shape=a.shape[:2][::-1]
        if shape not in proc:proc[shape]=Post(shape,ctx)
        g=proc[shape]
        g.studio(a,b)
        im=bgr8(g.curve(ev=ev))
        if small:im=cv2.resize(im,(896,448),interpolation=3)
        writecv(PRE/(stem+file.stem+'.jpg'),im,[cv2.IMWRITE_JPEG_QUALITY,96])
    ctx.release()
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('--stem',default='L')
    p.add_argument('--small',action='store_true')
    p.add_argument('--ev',type=float,default=0.)
    p.add_argument('masks',nargs='+')
    args=p.parse_args()
    names=[v for a in args.masks for v in sorted(PRE.glob(a+'.exr'))]
    look(names,args.stem,args.small,args.ev)
