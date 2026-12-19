"""A warm white sheet, ten strokes, then the wet prow. Also set the poster."""
from titlepage import *
from lagoon import map2d,bgr8
from types import SimpleNamespace
import argparse,time,cv2,subprocess,finish,os
from pace import temp
cv2.setNumThreads(2)
class Desk:
    def __init__(self,size):
        self.size=size
        c=self.ctx=gl.create_standalone_context(require=450)
        self.images={14:map2d(c,'washi.png'),15:map2d(c,'vermilion.png')}
        self.values={'res':size}
        self.post=SimpleNamespace(fx=c.framebuffer([c.texture(size,4,dtype='f2')]))
        self.empty=c.texture((2,2),3,bytes(12))
        self.title=Title(self)
    def program(self,vert,frag):
        header='#version 450 core\n'
        g=self.ctx.program(vertex_shader=vert if vert.startswith('#version') else header+vert,fragment_shader=header+frag)
        return g,self.ctx.vertex_array(g,[])
    def draw(self,card,kw,verts=3,instances=1):
        sh,vao=card
        uniforms(sh,**dict(self.values,**kw))
        vao.render(vertices=verts,instances=instances)
    def shot(self,n):
        rgb=self.title.expose(self.empty,(n+.5)/24.,n,style=3)
        return rgb[::-1]
    def cover(self,rgb,mode=1):
        t=self.ctx.texture(self.size,3,np.ascontiguousarray(rgb[::-1],dtype='f2'),dtype='f2')
        rgb=self.title.expose(t,6.44,147,style=mode)
        t.release()
        return rgb[::-1]
    def backdrop(self,n=0):
        t=self.ctx.texture(self.size,3,np.zeros((self.size[1],self.size[0],3),'f2'),dtype='f2')
        rgb=self.title.expose(t,(n+.5)/24.,n,style=0)
        t.release()
        return rgb[::-1]
def preview(args):
    r=Desk((args.w,args.w//2))
    for n in args.frames or range(0,LEAD,9):
        rgb=r.backdrop(n) if args.end else r.shot(n)
        buf=bgr8(rgb)
        writecv(PRE/f'{args.name}_{n:04d}.jpg',buf,[cv2.IMWRITE_JPEG_QUALITY,97])
    r.ctx.release()
    print('PREVIEW',args.name)
def master(args):
    size=(finish.W,finish.H)
    filename=finish.RUSH/'序　海.mov'
    if filename.exists() and finish.probe(filename)==(*size,LEAD,24) and not args.again:
        print('OK',filename)
        return
    r=Desk(size)
    start=time.time()
    part=filename.with_suffix('.part.mov')
    ctx=r.ctx
    with subprocess.Popen(finish.prores_cmd(part),stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as p:
        for n in range(LEAD):
            if n%4==0:
                tick=time.time()
                while temp()>=84 and time.time()-tick<17.:time.sleep(.281)
            full=r.shot(n)
            rgb=finish.rgb48(full)
            assert np.isfinite(full[::12,::12].astype('f')).all()
            if n%12==0:
                writecv(PRE/('Lead_%04d_master.jpg'%n),cv2.resize(rgb[:,:,::-1],(864,432),interpolation=3).__floordiv__(257).astype('uint8'))
                print(n,'of',LEAD,round(time.time()-start,2),temp(),flush=True)
            if n==138:
                writecv(ROOT/'剧照'/'序　海.png',rgb[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
            p.stdin.write(rgb.data)
        p.stdin.close()
        if p.wait():raise RuntimeError('opening encode error')
    ctx.release()
    print('CHECK',part,finish.probe(part))
    assert finish.probe(part)==(*size,LEAD,24)
    os.replace(part,filename)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name',nargs='?',default='first')
    p.add_argument('--w',type=int,default=960)
    p.add_argument('--end',action='store_true')
    p.add_argument('--frames',nargs='+',type=int)
    p.add_argument('--master',action='store_true')
    p.add_argument('--again',action='store_true')
    a=p.parse_args()
    if a.master:master(a)
    else:preview(a)
