"""Combine the registered lighting on the boat before tonemapping.
Reuse P10 frames [0,45) packet for packet. Nothing is ever rescaled.
"""
from harbour import *
from expose import Guard,BUDGET,SeaStudio,frameok,temp
from desk import join
from lens import fbo,bgr8,uniforms
from pace import cool_gate
import finish,pickup,time,shutil,cv2,subprocess,argparse
from time import monotonic
SHOT=10
original=finish.path(SHOT)
piece=HOME/'crane.mov'
joined=HOME/'matched.mov'
def publish():
    negatives=[finish.framefile(SHOT,i) for i in range(FIRST,END)]
    assert all(frameok(SHOT,i) for i in range(FIRST,END))
    with subprocess.Popen(finish.prores_cmd(piece),stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as p:
        for neg in negatives:
            with neg.open('rb') as f:shutil.copyfileobj(f,p.stdin,length=1024*1024*4)
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding P10')
    assert finish.probe(piece)==(finish.W,finish.H,END-FIRST,24)
    pickup.glue(piece,HOME,original,FIRST,END,joined)
    backup=HOME/'first.mov'
    if not backup.exists():os.link(original,backup)
    os.replace(joined,original)
    (HOME/'done').write_text('P10 tracked crane v1\n',encoding='utf8')
    for neg in negatives:neg.unlink()
    piece.unlink()
    print('READY',original,flush=True)
class Join:
    def __init__(self,r,check=False):
        self.r=r;self.check=check
        self.mix=r.post.program('harbour.glsl')
        self.combine,self.result=fbo(r.ctx,r.size,4,'f4')
        if r.quality<2:self.ocean,self.copy=fbo(r.ctx,r.size)
    def plate(self,n):
        b=surface(n,self.check)
        assert b.with_suffix('.ready').exists(),b
        im,data=join(b,self.r.size[0])
        return self.r.post.studio(im,data,time=((CUT[SHOT]+n)/FPS-48.)*.499)
    def expose(self,center):
        n=int(center.u*END)
        r=self.r
        w=tint(n)
        r.ctx.enable_only(0)
        if r.quality<2:
            r.ctx.copy_framebuffer(self.ocean,r.accum)
            ocean=self.copy
        else:ocean=r.integral
        room=self.plate(n)
        ocean.use(1);room.use(0)
        r.post.quad(self.mix,self.combine,ocean=1,room=0,amount=w,exposure=center.ev)
        return r.post.curve(self.result,mode=1,stage=w,frame=float(n-END))
    def render(self,n):
        r=self.r
        if n>CLEAR:
            self.plate(n)
            r.guard()
            return r.post.curve(frame=float(n-END))
        uniforms(r.water[0],realWindow=step(FIRST-.92,FIRST+5,n))
        return r.render(lambda dt:take(SHOT,(n+.5+dt)/END),*((3,3) if self.check else BUDGET[SHOT]),frame=float(n-END))
def expose(check=False,frames=None):
    if not check and (HOME/'done').exists():return
    if not check:assert not frames
    assert finish.probe(original)==(finish.W,finish.H,END,24)
    cool_gate(force=True,park=True)
    w=864 if check else finish.W
    r=SeaStudio((w,w//2),0 if check else 2)
    r.unsteady='required';r.cull=True;r.guard=guard=Guard()
    r.harbour=Join(r,check)
    t=monotonic()
    try:
        for n in (frames or range(FIRST,END)):
            if (HOME/'hold').exists():return
            if not check and frameok(SHOT,n):continue
            st=monotonic()
            assert shutil.disk_usage(ROOT).free>12*1024**3
            rgb=r.harbour.render(n)
            assert np.isfinite(rgb[::12,::12]).all() and rgb[::12,::12].max()>.1
            if check:
                writecv(PRE/f'Home_{n:04d}.jpg',bgr8(rgb),[cv2.IMWRITE_JPEG_QUALITY,97])
            else:finish.storeframe(rgb,SHOT,n,False)
            guard()
            d=monotonic()
            print(time.strftime('%H:%M:%S'),f'P10_{n:04d}',f'{d-st:.2f}s elapsed {d-t:.1f} hold {guard.total:.1f} T',temp(),flush=True)
    finally:r.ctx.release()
    if not check:publish()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--trial',action='store_true')
    p.add_argument('--splice',action='store_true')
    p.add_argument('frames',nargs='*',type=int)
    a=p.parse_args()
    if a.splice:pickup.test(HOME,original,FIRST,END,joined)
    else:expose(a.trial,a.frames)
