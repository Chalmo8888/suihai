"""Sparse windswept scrub and small umbrella pines along granite ledges."""
from terrain import *
from pine import woodsprays
def sprays(data,rng,axes,w,H,seed):
    n=len(axes)
    # Each small pad has a ramified core and an uneven, down-turned skirt
    level=6
    a=np.linspace(0.,2*pi,level+1)
    radial=vc([.24,1.,.52,.0])[:,None]
    u=np.sin(a)*radial
    v=np.cos(a)*radial
    ph=rng.uniform(.0,2*pi,(n,1,1))
    cs,sn=np.cos(ph),np.sin(ph)
    rnd=rng.uniform(.67,1.39,(n,len(radial),level+1))
    thick=H[:,None,None]
    jitter=rng.normal(size=rnd.shape)
    x=(cs*u-sn*v*.623)*w[:,None,None]*rnd
    y=(sn*u+cs*v*.623)*w[:,None,None]*rnd
    z=thick*(vc([-.31,-.107,.516,.849])[None,:,None]+.114*jitter)
    p=axes[:,None,None]+xyz(x,y,z)
    p[:,:,:1]=p[:,:,-1:]
    p[:,-1,:,2]=np.mean(p[:,-1,:,2],axis=1,keepdims=True)
    nrm=normal(xyz(cs*u-sn*v,sn*u+cs*v,vc([-.44,.071,.817,1.2])[None,:,None]+.41*jitter))
    f=triangles(lattice(u.shape))
    f=(f[None]+np.arange(n,dtype='i')[:,None,None]*u.size).reshape(-1,3)
    color=rng.uniform(.056,.832,(n,1,1))+.143*jitter
    uv=np.stack([np.clip(color,.0,1.),rng.uniform(.14,.914,color.shape)],-1)
    ao=np.clip(.571+.31*nrm[...,2]+.137*rnd,.21,1.17)
    wind=thick*(.021+.019*nrm[...,2])
    data.push(p,nrm,uv,NEEDLE,ao,wind,faces=f)
def grove(data,p,n,seed,width,height,lod):
    rng=np.random.default_rng(seed*4751+2963)
    slope=n[:,:,2]
    stable=(slope>.287)&(p[...,2]>.323)&(p[...,2]<height*.917)
    shift=vc([1.871,.821,.17])*seed
    fleck=fb(p*vc([.169,.153,.337])+shift)
    wet=fb(p*vc([1.131,1.042,2.62])+shift*.81)
    weight=np.where(stable, np.maximum(.0,.47+fleck*.56+wet*.222),.0).ravel()
    count=int(np.clip(np.sqrt(height*width)*(2.42 if lod==0 else 5.328),3,128))
    count=min(np.sum(weight>.0),count)
    if count<1:return
    k=rng.choice(len(weight),count,replace=False,p=weight/weight.sum())
    p0=p.reshape(-1,3)[k]
    a=vc(rng.uniform(-1.43,1.33,count))
    scale=np.clip(height*.057,.186,.85)*rng.uniform(.346,1.038,count)*(.71+.581*rng.random(count))
    tall=rng.random(count)>.55
    scale*=np.where(tall,1.,.578)
    stem=p0-vec3(0.,0.,1.)*scale[:,None]*.094
    crown=stem+xyz(-.28*np.cos(a)+.051*rng.normal(size=count),.34*np.sin(a),1.)*scale[:,None]
    woodsprays(data,stem,crown,scale*.047,rng)
    pad_count=3 if lod==0 else 6
    k0=np.arange(count).repeat(pad_count)
    w=(np.arange(len(k0))%pad_count)/(pad_count-1)
    az=rng.uniform(-.14,.14,len(k0))+1.996*np.arange(len(k0))+a[k0]
    a0=stem[k0]+(crown[k0]-stem[k0])*(.331+.652*w)[:,None]
    length=scale[k0]*(1.-w)**.36*rng.uniform(.26,.635,len(w))
    end=a0+xyz(length*np.cos(az),length*np.sin(az)*.74,length*.237)
    woodsprays(data,a0,end-vec3(.0,.0,.01),scale[k0]*.021,rng)
    w=scale[k0]*rng.uniform(.381,.757,len(w))*(1.-.427*w)
    h=w*rng.uniform(.37,.69,len(w))
    sprays(data,rng,end,w,h,seed)
def reed(data,seed,lod):
    # Little clumps of rock plants rooted on the torn, sunlit rim
    rng=np.random.default_rng(seed)
    selection=[v[(v[:,8]==0)&(v[:,5]>.43)&(v[:,2]>11.444),:3] for v in data.chunks[:18]]
    a=np.concatenate(selection)
    if not len(a):return
    count=min(len(a),[122,262,462][lod])
    p=a[rng.choice(len(a),count,replace=False)]
    w=rng.uniform(.023,.087,len(p))
    sprays(data,rng,p,w,w*.769,seed+295)
    count=10 if lod==0 else 21
    root=np.repeat(p,count,0)
    off=rng.normal(size=root.shape)
    off[:,2]=np.abs(off[:,2])*.912+.271
    d=normal(off)*rng.uniform(.031,.219,(len(root),1))
    side=normal(np.cross(d,vec3(.0,.0,1.)))*rng.uniform(.0021,.013,(len(d),1))
    blades=np.stack([root+side,root-side,root+d],1)
    f=np.arange(len(root)*3,dtype='i').reshape(-1,3)
    uv=rng.uniform(.331,1.,(len(d),1,2))
    data.push(blades,normal(d)[:,None],uv,NEEDLE,vc([.59,.61,1.049]),vc([.0,.0,.0087]),faces=f)

def moss(data,ledge,lod):
    rng=np.random.default_rng(113725)
    long,radial=[(97,34),(192,54),(277,75)][lod]
    zz=np.linspace(.838,.992,long)
    mid=vc([ledge(z,.023) for z in zz])
    s,t=np.meshgrid(np.linspace(0.,2.*pi,radial),zz)
    d=np.exp(-((t-.934)/.027)**2)
    bulk=(.16+.83*d)*np.maximum(.0001,np.sin((t-zz[0])/(zz[-1]-zz[0])*pi))**.372
    wid=.38+.543*bulk
    bottom=np.sin(s)
    vert=(.337+.27*np.where(bottom<0.,1.,0.))*bulk
    p=mid[:,None]+xyz(-.361*wid*np.cos(s),.986*wid*np.cos(s),vert*bottom-.08)
    g=fb(p*vec3(2.91,3.731,4.862))
    e=fb(p*vec3(9.26,6.653,8.419)+.43)
    a=fb(p*vec3(21.21,18.511,26.147)-.97)
    r=1.+.14*g+.069*e+.041*a
    p=mid[:,None]+(p-mid[:,None])*r[...,None]
    p[...,2]+=bulk*(.079*g+.038*e+.023*a)
    p[:,-1]=p[:,0]
    n=norm_grid(p,True,1.)
    ao=np.clip(.771+.173*g+.132*e+.081*a+.093*n[...,2],.317,1.)
    data.push(p,n,np.stack([.939+.057*g,.79+.047*e],-1),ROCK,ao)
    # Juniper and grass sown only where the stone is facing upward
    ok=(n[...,2]>.094)&(p[:,:,2]>11.06)&(e+g*.713>-.06)
    a=p[ok]
    if len(a):
        count=[88,169,318][lod]
        plant=a[rng.integers(0,len(a),count)]
        width=rng.uniform(.038,.143,count)
        sprays(data,rng,plant,width,width*rng.uniform(.43,.731,count),31)
        tall=11 if lod else 6
        base=np.repeat(plant,tall,0)
        d=rng.normal(size=base.shape)
        d[:,2]=np.abs(d[:,2])+.48
        tip=base+normal(d)*rng.uniform(.031,.181,(len(base),1))
        width=normal(np.cross(d,vec3(.0,.0,1.)))*rng.uniform(.0021,.007,(len(d),1))
        blades=np.stack([base+width,base-width,tip],1)
        f=np.arange(len(base)*3,dtype='i').reshape(-1,3)
        data.push(blades,normal(d)[:,None],rng.uniform(.431,1.,(len(d),1,2)),NEEDLE,vc([.671,.716,1.31]),vc([.0,.0,.011]),faces=f)
    # Dry and living tendrils spilling off the lower face
    start=p[(bottom<-.39)&(np.cos(s)<-.46)&(t>.891)&(t<.976)]
    if len(start):
        N=[23,56,93][lod]
        base=start[rng.integers(0,len(start),N)]
        origin=base
        speed=rng.uniform(.021,.105,N)
        ph=rng.uniform(-3.,3.,N)
        for k in range(6):
            end=origin+xyz(speed*.33*np.cos(.81*k+ph),-.126*speed,-speed)
            woodsprays(data,origin,end,speed*.064,rng)
            if k<5:sprays(data,rng,end,speed*.45,speed*.41,k)
            origin=end
    return ledge(.935,.023)+vec3(-.031,-.103,.041)
