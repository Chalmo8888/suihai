"""Decouple visibility, material and cloud light when lighting the stacks."""
from lagoon import *
from take import take
def debug():
    from coast import Ridges
    r=SeaStudio((1120,560),0)
    w=src('weather.glsl')
    def shade(j,land=None,sea=None,mist=None,s=29,f=137):
        if temp()>83:
            c=time.time()
            while time.time()-c<31 and temp()>82:time.sleep(.5)
        original=r.land.primary
        if land:
            code=r.land.fcode.replace('color=vec4(lit,1.);','color=vec4('+land+'+.000001*lit,1.);')
            r.land.primary=r.program(r.land.tcode,code,[(r.land.mesh[0],'3f 3f 2f 1f 1f 1f','position','normal','uv','material','ao','bend')],r.land.mesh[1])
        wm=r.water;ve=r.land.veil
        if sea:
            code=src('swells.glsl','origami.glsl','china.glsl','dawn.glsl','surf.glsl').replace('recede(col,p,rd,d)',sea+'+.000001*col')
            r.water=r.program(w+src('swells.glsl','ocean.vert'),w+code,[(r.waterBuffers[0],'2f','horizontal')],r.waterBuffers[1])
        if not mist:
            r.land.veil=r.program(QUAD,r.land.dawn+src('drizzle.frag').replace('result=c*tau+sum','result=c'))
        grab=lambda dt:take(s,(f+.5+dt)/DUR[s])
        rgb=r.render(grab,1,2,frame=CUT[s]+f)
        writecv(PRE/('ridges%d.jpg'%j),bgr8(rgb),[cv2.IMWRITE_JPEG_QUALITY,97])
        print(j,flush=True)
        r.land.primary=original;r.water=wm;r.land.veil=ve
    r.prepare(take(29,.5))
    shade(0,None,None)
    shade(1,'vec3(.5)+raw*.5','vec3(strength)')
    shade(2,'vec3(key)','vec3(ridge)')
    shade(3,'c','vec3(nearShore(p.xy,3.)/6.)')
    shade(4,'lit','vec3(.15)',1)
    shade(5,'c','vec3(strength)',None,24,131)
    r.ctx.release()
if __name__=='__main__':debug()
