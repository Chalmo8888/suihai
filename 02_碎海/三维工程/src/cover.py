"""One landscape key frame and the film's own calligraphy pass."""
from front import Desk
from finish import *
from pace import cool_gate
import argparse
def source(s):
    return ROOT/'剧照'/f'P{s:02d}　{SHOT[s][0]}.png'
def still(s,n):
    import av
    from fractions import Fraction
    with av.open(str(path(s))) as c:
        v=c.streams.video[0]
        c.seek(int(Fraction(n,24)/v.time_base),stream=v)
        f=next(c.decode(v))
        assert f.pts*v.time_base==Fraction(n,24)
        rgb=f.reformat(format='rgb48le',src_colorspace='ITU709').to_ndarray()
        return np.ascontiguousarray(rgb[:,:,::-1])
def proof(frames,styles,final,n=None):
    if final:assert len(frames)==len(styles)==1
    size=(W,H) if final else (1088,544)
    cool_gate(True)
    r=Desk(size)
    try:
        for s in frames:
            photo=source(s)
            negative=readcv(photo,-1) if n is None else still(s,n)
            assert negative.shape==(H,W,3) and negative.dtype==np.uint16
            if not final:negative=cv2.resize(negative,size,interpolation=cv2.INTER_AREA)
            film=negative[:,:,::-1].astype('f')/65535.
            for mode in styles:
                cool_gate(True)
                image=r.cover(film,mode)
                color=rgb48(image)
                if final:
                    (ROOT/'成片').mkdir(exist_ok=True)
                    name=ROOT/'成片'/'碎海　封面.jpg'
                    writecv(ROOT/'剧照'/'碎海　封面.png',color[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
                    thumb=np.rint(color.astype('f')/257.).astype('u1')[:,:,::-1]
                else:
                    tagno='' if n is None else f'_{n:04d}'
                    name=PRE/f'Cover_P{s:02d}{tagno}_{mode}.jpg'
                    thumb=np.rint(color.astype('f')/257.).astype('u1')[:,:,::-1]
                writecv(name,thumb,[cv2.IMWRITE_JPEG_QUALITY,98,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
                print('COVER',name,flush=True)
    finally:r.ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('frames',nargs='+',type=int)
    p.add_argument('--style',nargs='+',type=int,default=[1,4])
    p.add_argument('--final',action='store_true')
    p.add_argument('--frame',type=int)
    args=p.parse_args()
    proof(args.frames,args.style,args.final,args.frame)
