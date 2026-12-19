"""Look tests for the folded paper's radiance as seen in the water."""
from expose import *
from daypace import Gate
from pace import cool_gate
import cv2
styles={
 1:(.74,.183,.78,.54),
 2:(.94,.293,1.06,.63),
 3:(1.12,.463,1.41,.78),
 4:(.94,.0,.0,.63),
 5:(.94,.512,3.984,.63),
 6:(.94,.347,2.718,.63),
 7:(.91,.352,1.67,.63),
 8:(.91,.352,1.67,.63),
 9:(.91,.352,1.67,.63),
 10:(.891,.349,1.82,.644),
 11:(.891,.349,1.82,.644),
 12:(.891,.349,1.82,.644),
}
def select(r,i):
    from lap import choose
    r.mirrorTest=True
    curl={7:.731,8:1.412,9:2.32,10:1.245,11:1.731,12:.86}.get(i,.0)
    choose(r,(styles[i],curl) if i else None)
def test(a):
    cool_gate(True,park=True)
    w=a.width
    r=SeaStudio((w,w//2),a.quality)
    r.cull=True;r.unsteady='required';r.air_bounds=True;r.fog_stripes=8 if w>=2560 else 4 if w>=1640 else 2
    r.guard=g=Gate()
    try:
        for item in a.frames:
            s,n=map(int,item.split('/'))
            assert 0<=n<DUR[s] and s in (25,27,28,29,30)
            grab=lambda dt:take(s,(n+.5+dt)/DUR[s])
            for i in a.styles:
                tick=monotonic()
                cool_gate(True,park=True)
                select(r,i)
                img=r.render(grab,a.temporal,a.lens,float(CUT[s]+n))
                assert np.isfinite(img).all()
                name=a.label+f'_{s:02d}_{n:04d}_{i}.jpg'
                writecv(PRE/name,bgr8(img),[cv2.IMWRITE_JPEG_QUALITY,98,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
                print(name,round(monotonic()-tick,3),temp(),flush=True)
    finally:r.ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('frames',nargs='+')
    p.add_argument('--label',default='Lap')
    p.add_argument('--width','-w',type=int,default=1440)
    p.add_argument('--temporal',type=int,default=2)
    p.add_argument('--lens',type=int,default=6)
    p.add_argument('--quality',type=int,default=2)
    p.add_argument('--styles',type=int,nargs='+',default=[0,1,2,3])
    test(p.parse_args())
