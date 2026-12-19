from lagoon import *
from take import take
def test(s=24,f=131,n=960,quality=0):
    r=SeaStudio((n,n//2),quality)
    grab=lambda dt:take(s,(f+.5+dt)/DUR[s])
    st=grab(0)
    r.prepare(st)
    st=r.values
    r.scene(grab0) if False else None
    def save(src0,j,samples=1):
        if src0 is not None:r.land.veil=r.program(QUAD,r.land.dawn+src0)
        rgb=r.render(grab,1,samples,frame=CUT[s]+f)
        writecv(PRE/('fog%d.jpg'%j),bgr8(rgb),[cv2.IMWRITE_JPEG_QUALITY,98])
        print(j,flush=True)
    code=src('drizzle.frag')
    save(code,0)
    save(code.replace('c*tau+sum','c'),1)
    save(code.replace('sunGate(p)','1.'),2)
    save(code.replace('c*tau+sum','vec3(tau*.921+.017)'),3)
    save(code.replace('c*tau+sum','vec3(27./(d+.1))'),4)
    save(code.replace('c*tau+sum','vec3(.92*float(d>232.))'),5)
    save(code.replace('den+=deck','den+=.0*deck'),6)
    save(code.replace('den+=deck','den+=.0*deck').replace('sunGate(p)','1.'),7)
    r.ctx.release()
if __name__=='__main__':test()
