"""An instant either side of a renderer branch must have continuous light.
Freeze all other clocks, the camera, shutter, meshes, LUT and subpixel
sequence; compare at production shader quality before codec quantisation.
"""
from expose import *
from pace import cool_gate
import argparse
def probe(width,stops,count,reference):
    cool_gate(True,park=True)
    studio=r=SeaStudio((width,width//2),2)
    r.guard=Guard()
    try:
        for u in stops:
            n=int(u*DUR[23])
            st=take(23,u)
            r.warmroom(st)
            r.prepare(st)
            def render(left):
                st.u=u+(-1 if left else 1)*4.e-8
                c=r.ctx
                r.bands.bind()
                r.accum.use()
                r.accum.clear()
                for sample in optics(1,count):
                    r.values=st.uniforms(r.size,sample)
                    hdr=r.scene(st)
                    r.accum.use()
                    hdr.use(0)
                    c.enable_only(gl.BLEND)
                    c.blend_func=gl.ONE,gl.ONE
                    r.draw(r.sum,dict(bufferA=0,wt=1./count),verts=3)
                    c.enable_only(0)
                    r.bands.textures[0][1].use(0)
                    c.finish();r.guard()
                w=r.roomWeight
                rgb=r.post.curve(r.integral,mode=2,ev=st.ev*(1.-w),halation=blend(st.neon,1.,w),stage=w,frame=float(CUT[23]+n))
                return bgr8(rgb[::-1].copy())
            a=render(True);b=render(False)
            diff=cv2.absdiff(a,b).max(axis=-1)
            thick=cv2.blur(diff.astype('f'),(7,7))
            _,peak,_,pos=cv2.minMaxLoc(thick)
            x,y=pos
            positive=np.nonzero(diff>3)
            print('threshold',u,'frame %.3f'%(u*DUR[23]),'peak',int(diff.max()),'7px mean',round(peak,3),pos,'above3',len(positive[0]),'above12',int((diff>12).sum()),flush=True)
            if peak>0.:
                x=int(np.clip(x,197,width-197));y=int(np.clip(y,124,width//2-124))
                crop=np.s_[y-124:y+124,x-197:x+197]
                panel=np.hstack([a[crop],b[crop],np.repeat(np.clip(diff[crop].astype('i')*8,0,255)[:,:,None],3,2).astype('u1')])
                writecv(PRE/(reference+str(round(u*1000))+'.jpg'),panel,[cv2.IMWRITE_JPEG_QUALITY,97])
    finally:studio.ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stops',nargs='*',type=float)
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--count',type=int,default=3)
    p.add_argument('--name',default='Edge')
    a=p.parse_args()
    probe(a.width,a.stops or [.091,.135,.167,.322,.572,.734],a.count,a.name)
