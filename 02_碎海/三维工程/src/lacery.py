"""Secondary ejecta sheets below the PBF cell size.
An annular pressure pulse emits ballistic fans. Each fan has a smooth
front, a rounded free edge, and a decoupled family of lenslets.
"""
from world import *
import kiln as k

def crown(time,material,dyn):
    tau=time-.3441
    if tau<=.0001:return
    # azimuth, angle span, outward speed, launch, lateral wind, breakup time
    specs=[(.326,1.55,13.3,24.54,5.7,.065),(2.50,1.82,12.4,20.7,-.88,.049),
           (1.382,1.21,9.,30.6,2.2,.06),(-1.17,1.57,10.31,6.56,4.5,.053),(-2.431,1.10,13.,10.6,-1.28,.034)]
    from impact import cluster,sphere_template
    rng=np.random.default_rng(21321)
    for i,(az,span,r_speed,speed,wind,release) in enumerate(specs):
        delta=max(0.,tau-.0008*i)
        if delta<=0.:continue
        # Swept film with time-varying rollup and a folded perimeter
        def shape(u,v,tpp=0.):
            a=az+span*(u-.5)
            t=delta
            h=(.49+.51*np.sin(u*pi)**.82)
            h*=1.+.126*np.sin(14.*a+7.27*i)+.096*np.sin(27.*a-.42*i)+.046*np.sin(56.*a-i*.41)+.017*np.sin(123.*a+.94*i)
            h*=np.minimum(1.,np.maximum(.22,2.62-1.66*(t/release)**.86))
            q=v*h
            fin=q*(.97+.032*np.sin(33.*u+17.*v+delta*73.)+.024*np.cos(57.*a-5.*v*2.))
            ball=t*speed*fin-.5*gravity*t*t*v*v
            height=ball+.023+.025*np.sin(q*11.+a*28.)*v
            ray=a+.127*np.sin(3.*a+1.1*i)*q+.033*v*np.cos(15*a+6*q)+.63*t
            arc=(.105+.327*step(0,.046,t))+r_speed*t*(.53+.42*q+.221*q*q)
            arc+=.088*np.sin(18.*a+4.1*v+t*32.)*q+.031*np.sin(9*a-6*q)+.014*np.sin(37.*a+3.*v)
            # curl the leading edge
            arc+=.088*np.cos(8.*a+4.*q)*v**3
            shear=wind*t*fin
            return xyz(1.108+np.cos(ray)*arc+shear, .032+np.sin(ray)*arc, height)
        uu,vv=np.meshgrid(np.linspace(0.,1.,149),np.linspace(0.,1.,30))
        V=shape(uu,vv)
        # jagged tapered gaps from the trailing film, leave rolled edge
        w=step(.004,.042,delta)
        gaps=np.zeros_like(uu)
        for _ in range(12):
            x,y=rng.uniform(.02,.98),rng.uniform(.36,1.)
            val=np.exp(-((uu-x)/rng.uniform(.012,.075))**2-((vv-y)/rng.uniform(.026,.19))**2)
            gaps=np.maximum(gaps,val)
        holes=(gaps*w>.56)
        # Collapse the edge over the low sectors
        f=lattice(uu.shape)
        select=np.max(holes.ravel()[f],axis=1)==False
        ob=k.mesh('湿幕　｜　扇 '+str(i+1),V,f[select],material,smooth=True)
        mod=ob.modifiers.new('表面张力','SOLIDIFY')
        mod.thickness=.0075;mod.offset=0.
        mod=ob.modifiers.new('液膜','SUBSURF');mod.render_levels=1;mod.levels=1
        dyn.append(ob)
        # smooth rim built as a tube
        ang=np.linspace(0,2*pi,10)[:,None]
        upper=V[-1]
        A=normal(np.gradient(upper,axis=0))
        B=normal(np.cross(A,vc([0.,0.,1.])))
        C=np.cross(A,B)
        th=uu[0]
        r=.0125+.005*np.sin(92*th)*np.sin(59*th+1.1)+.007*np.cos(47*th+.75*i+t_beat(tau))
        tube=upper[None,:,:]+(B[None,:,:]*np.cos(ang)[:,:,None]+C[None,:,:]*np.sin(ang)[:,:,None])*r[None,:,None]
        ob=k.mesh('水舌',tube,lattice(tube.shape,-1),material,smooth=True)
        dyn.append(ob)
        # Loose spray has its own trajectory
        u=rng.uniform(.012,.988,338)
        reach=rng.uniform(.48,1.72,len(u))
        q=shape(u,reach)
        q+=rng.normal(0.,1.,q.shape)*vc([.104,.106,.082])*w
        q[:,2]=np.maximum(q[:,2],.018)
        rad=.0021+.015*rng.uniform(0,1,len(u))**4.8
        rad[::33]*=1.5
        rad*=step(.001,.009,tau)
        v,f=sphere_template(2)
        spin=u*2*pi*3.
        normal_v=normal(q-vc((1.15,0.,0.)))
        tile=v[None,:,:]+normal_v[:,None,:]*np.sum(v[None,:,:]*normal_v[:,None,:],-1,keepdims=True)*(.154+.15*np.sin(spin)[:,None,None])
        ob=cluster(q[:,None,:]+tile*rad[:,None,None],f,'水舌　｜　凝珠',material)
        dyn.append(ob)
def t_beat(t):
    return t*29.
