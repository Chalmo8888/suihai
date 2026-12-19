"""Native Blender study of the sea set. Dimensions, trajectory and
camera paths come from the actual outside shoot. Blender 5.2+.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cutkeys import *
from claypack import *
import flight
ARCH=DCC/'缓存'
DAY='群山'
NIGHT='风暴'
N=181
def shorten(values):
    idx=[0]+[i for i in range(1,len(values)) if values[i]!=values[i-1]]
    return [i+1 for i in idx],[values[i] for i in idx]
def camera(q,s,day):
    frames=np.arange(1,len(q['n'])+1)
    move(k.cam,frames,q['axis'],q['eye'])
    keys(k.cam.data,'lens',frames,q['lens'])
    k.cam.data.passepartout_alpha=1.
    k.cam.data.clip_start=.0025
    k.cam.data.clip_end=1800.
    k.cam.data.sensor_fit='HORIZONTAL'
    keys(k.cam.data,'dof.aperture_fstop',frames,np.maximum(.62,q['lens']/(2000.*q['ap'])))
    keys(k.focus,'location',frames,q['eye']-q['axis'][:,:,2]*q['focus'][:,None])
    s.frame_start=1;s.frame_end=len(frames)
    for j in np.flatnonzero(q['n']==0):
        x=q['shot'][j]
        s.timeline_markers.new(f'{x:02d}　{SHOT[x][0]}',frame=int(j+1))
    s.render.resolution_percentage=50
    s.render.resolution_x=3840;s.render.resolution_y=1920
    s.render.use_motion_blur=False
    s.unit_settings.scale_length=1.
    s.cycles.samples=48
    s.cycles.adaptive_min_samples=7
    s.world.name='天穹　｜　全景光'
    nodes=s.world.node_tree.nodes
    env=nodes.new('ShaderNodeTexEnvironment')
    name='kloppenheim_06_puresky' if day else 'approaching_storm'
    env.image=bpy.data.images.load(str(ART/f'{name}_hdri_4k.hdr'))
    bg=nodes['Background']
    s.world.node_tree.links.new(env.outputs['Color'],bg.inputs[0])
    bg.inputs['Strength'].default_value=.614 if day else .757
    k.group('01　镜头')
    sun=k.light('太阳　｜　天光','SUN',(0,0,20),(0,0,0),3.2,(1.,.621,.311) if day else (.647,.804,1.),1.14 if day else 3.)
    dirs=[]
    for d in q['sun']:
        r=Vector(d).to_track_quat('Z','Y')
        if dirs:r.make_compatible(dirs[-1])
        dirs.append(r)
    sun.rotation_mode='QUATERNION'
    keys(sun,'rotation_quaternion',frames,dirs)
    keys(sun.data,'energy',frames,(3.91 if day else 1.94)*q['fill']+q['flash']*4.23)
    s.view_settings.exposure=.0 if day else -.16
    return frames
def water(close=False):
    if close:
        m=k.Mat('水镜　｜　露珠',(.795,.922,.998),.026)
        m.set('Transmission Weight',1.);m.set('IOR',1.333)
        m.set('Coat Weight',.21);m.set('Coat Roughness',.031)
        return m.done()
    m=k.Mat('海水　｜　波峰与细浪',(.021,.092,.139),.107,.042)
    m.set('IOR',1.333)
    m.set('Transmission Weight',.184)
    m.set('Coat Weight',.884);m.set('Coat Roughness',.066)
    geo=m.node('NewGeometry');p=geo.outputs['Position']
    z=m.separate(p)[2]
    hi=m.ramp(m.plus(m.mul(z,.32),.51),[(.0,(.002,.012,.025)),(.67,(.017,.059,.094)),(1.,(.057,.198,.202))])
    ripple=m.noise(p,6.1,4,.57,.17)
    scuff=m.noise(p,48.,3,.541,.46)
    m.set('Base Color',hi)
    m.set('Normal',m.bump(scuff,.0028,.347,m.bump(ripple,.032,.415)))
    return m.done()
def wave(name,q):
    k.group('03　海　｜　频谱位移')
    cache=ARCH/(name+'海面.pc2')
    with cache.open('rb') as f:
        f.seek(32)
        p=np.frombuffer(f.read(12*N*N),dtype='<f4').reshape(-1,3)
    ob=k.mesh('潮面　｜　涌浪与风浪',p,lattice((N,N)),water(),smooth=True)
    c=ob.modifiers.new('海面　逐帧位移','MESH_CACHE')
    c.cache_format='PC2';c.filepath=str(cache)
    c.time_mode='FRAME';c.play_mode='SCENE';c.frame_start=1.
    c.forward_axis='POS_Y';c.up_axis='POS_Z'
    if name==DAY:show(ob,*shorten([s>23 for s in q['shot']]))
    return c
def paper(stamped):
    m=k.Mat('熟宣　｜　舟印' if stamped else '宣纸　｜　纸背',(.883,.801,.681),.37)
    m.set('Sheen Weight',.36);m.set('Specular IOR Level',.397)
    p=m.uv('纸纹')
    fib=m.tex('washi.png',m.scale(p,3.26))
    al=m.mix((.557,.431,.291),(.976,.891,.732),fib)
    if stamped:
        n=m.node('TexImage',m.uv('印'))
        n.image=bpy.data.images.load(str(ART/'vermilion.png'),check_existing=True)
        n.extension='EXTEND'
        al=m.mix(al,(.451,.017,.006),m.invert(m.separate(n.outputs[0])[1]))
    y=m.separate(p)[1]
    wet=m.ramp(m.plus(y,.11),[(.055,.48),(.117,.08),(.166,0.)])
    m.set('Base Color',m.mix(al,(.371,.249,.146),wet))
    m.set('Normal',m.bump(fib,.00063,.664))
    return m.done()
def ship(q,frames,drops):
    k.group('02　宣纸　｜　折舟与印记')
    with np.load(CACHE/'纸船.npz') as db:v=db['p'];tri=db['f']
    kind=np.rint(v[:,8]).astype('i')
    ix=kind[tri[:,0]]
    root=k.add('船心　｜　浮力与惯性',None)
    root.empty_display_size=.117
    move(root,frames,q['rot'],q['loc'])
    keys(root,'scale',frames,np.repeat(q['length'][:,None],3,axis=1))
    paperA=paper(False);paperB=paper(True)
    fold=k.flat('折边　｜　薄纸',(.746,.637,.528),.38)
    deck=k.flat('纸脊　｜　背光',(.939,.846,.718),.379)
    hair=k.flat('纸上纤维',(.941,.856,.753),.569)
    for k0,label,mat in [
      (0,'船身　｜　两舷',[paperA,paperB]),(1,'折面　｜　内衬',fold),(2,'三角　｜　船脊',deck),
      (3,'叠缝　｜　接边',fold),(4,'纸边　｜　纤维',hair),(6,'附水　｜　细珠',drops),(7,'滑落　｜　大露珠',drops)]:
        f=tri[ix==k0]
        if not f.size:continue
        points,inv=np.unique(f,return_inverse=True)
        t=inv.reshape(-1,3);data=v[points]
        p=data[:,:3]
        uv=None
        if k0 in (0,1,2):
            sheet=p[:,[0,2]]
            stamp=(sheet-vc([.334,.066]))@rz(-.112)[:2,:2].T/vc([.086,.087])+.5
            uv={'纸纹':sheet,'印':stamp}
        if k0==7:
            p=p.copy()
            g=1.-.084*p[:,1]-.26*p[:,1]**2+.036*p[:,0]
            p[:,0]*=g;p[:,2]=p[:,2]*g-.142*np.minimum(p[:,1],.0)
            p[:,0]+=.054*np.sin(5.*p[:,1]+4.11)*np.maximum(.0,p[:,1])
        ob=k.mesh(label,p,t,mat,uv,smooth=k0>=3)
        ob.parent=root
        if k0==7:
            direction=normal(vc([.429,-.839,-.335]))
            a=normal(np.cross(vc([0.,0.,1.]),direction));b=np.cross(direction,a)
            ob.rotation_mode='QUATERNION'
            ob.rotation_quaternion=Matrix(np.stack([a,b,direction],axis=1).tolist()).to_quaternion()
            keys(ob,'location',frames,q['dew'])
            sy=[.0146+.0016*sin(24.*step(.149,.861,x)) for x in q['slider']]
            keys(ob,'scale',frames,np.c_[np.full(len(frames),.01294),sy,np.full(len(frames),.01124)])
        if k0==0:
            side=(p[t,1].mean(axis=1)<-.004)&(data[t,4].mean(axis=1)<-.01)
            ob.data.polygons.foreach_set('material_index',side.astype('i'))
        if not q['show'].all():show(ob,*shorten([int(s) for s in q['show']]))
    return root

def glaze():
    m=k.Mat('青花　｜　钴料与白釉',(.628,.72,.84),.169)
    uv=m.uv('山水')
    r=m.separate(m.tex('qinghua.png',uv,False))[0]
    c=m.ramp(r,[(0.,(.002,.011,.052)),(.24,(.025,.106,.259)),(.61,(.24,.36,.49)),(1.,(.75,.81,.886))])
    grain=m.tex('kiln.png',uv)
    m.set('Base Color',c)
    m.set('Normal',m.bump(grain,.003,.58))
    m.set('Coat Weight',.279);m.set('Coat Roughness',.12);m.set('IOR',1.49)
    return m.done()
def walls(q,mat,frames):
    # Rotating the circular unmarked base positions the UV painting exactly.
    k.group('04　青花　｜　内壁')
    x=q['wall']
    ids=np.flatnonzero((x[:,3]>0.)&(q['n']==0))
    bysize={}
    for i0 in ids:
        key=tuple(x[i0])
        if key in bysize:continue
        row=x[i0]
        cx,cy,r,h=row
        a,z=np.meshgrid(np.linspace(-pi,pi,569),np.linspace(-5.,1.06*h-.917,49))
        R=r+.307*z-.0028*z*z
        p=xyz(np.sin(a)*R,np.cos(a)*R,z)
        uv=np.stack([3.*a/(2.*pi),(z+.917)/h],axis=2).reshape(-1,2)
        ob=k.mesh('瓷壁　｜　%02d'%q['shot'][i0],p,lattice(a.shape),mat,{'山水':uv},True)
        ob.location=(cx,cy,0.)
        vis=np.all(np.abs(x-row)<.000001,axis=1)
        show(ob,*shorten(vis))
        az=q['az']*(2.*pi/3.)
        keys(ob,'rotation_euler',frames,np.c_[az*0.,az*0.,az])
        bysize[key]=ob
def crest(s,mat):
    bpy.ops.wm.alembic_import(filepath=str(flight.ABC),relative_path=False,set_frame_range=False,as_background_job=False)
    ob=s.objects['Crown']
    group=k.group('05　浪冠　｜　悬停')
    for c in tuple(ob.users_collection):c.objects.unlink(ob)
    group.objects.link(ob);ob.name='浪冠　｜　破水'
    ob.data.materials.append(mat)
    show(ob,[1,flight.START,flight.LAST+1],[False,True,False])
    s.camera=k.cam
    return ob
def texmat(name,base,fn='',world=.4,tint=.471,r=.592,dist=.033):
    m=k.Mat(name,base,r)
    if fn:
        p=m.scale(m.pos(),world)
        tex=m.tex(fn,p,False,True)
        m.set('Base Color',m.mix(base,tex,tint,'MULTIPLY'))
        m.set('Normal',m.bump(tex,dist,.51))
    return m.done()
def island_mats(mat):
    return [
        texmat('黛山　｜　石骨',(.241,.218,.196),'rock_face_03_Diffuse_2k.jpg',.29,.63,.051),
        mat,
        texmat('断瓷　｜　日光下的胎',(.86,.627,.377),'rock_wall_09_Diffuse_2k.jpg',.23,.62,.01),
        texmat('鳞皮　｜　松枝',(.177,.126,.071),'knotted_pine_bark_Diffuse_2k.jpg',1.12,.672,.031),
        texmat('松针　｜　新梢',(.072,.145,.062),r=.48)]
def faststep(a,b,v):
    t=np.clip((v-a)/(b-a),0.,1.)
    return t*t*(3.-2.*t)
def pose_shape(ob,name,xyz):
    key=ob.shape_key_add(name=name,from_mix=False)
    key.data.foreach_set('co',np.ascontiguousarray(xyz,dtype='f').ravel())
    return key
def islands(q,frames,materials,lod):
    k.group('05　山外山　｜　岛、釉与松')
    v=np.load(ART/f'coast{lod}v.npy',mmap_mode='r')
    f=np.load(ART/f'coast{lod}i.npy',mmap_mode='r')
    kind=v[f[:,0],8].astype('i')
    assert kind.min()==0 and kind.max()==4
    mask=(q['shot']>=24)&(q['shot']<=29)
    i0=np.flatnonzero(q['shot']==24)
    rise=q['rise'][i0]
    for idx,label in enumerate(('远山　｜　岩体','青花　｜　瓷岛','碎口　｜　边沿','松干　｜　枝根','松针　｜　树冠')):
        select=f[kind==idx]
        ids=np.unique(select)
        lut=np.zeros(len(v),dtype='i')
        lut[ids]=np.arange(len(ids),dtype='i')
        faces=lut[select]
        points=v[ids,:3]
        uv=v[ids,6:8]
        ob=k.mesh(label,points,faces,materials[idx],{'山水':uv} if idx==1 else None,True)
        show(ob,*shorten(mask))
        print(label,len(ids),len(faces),flush=True)
        ob.shape_key_add(name='原形',from_mix=False)
        posx,posy=points[:,:2].T
        start=.063*posx*.079+.621*faststep(28.,131.,posy)
        height=(.71+.383*np.clip(.471+.331*np.sin(posy*.239)+.21*np.cos(posx*.391),0.,1.))*(9.3+5.171*faststep(11.,41.,posy))
        # Four staggered positions approximate the continuous rise of the
        # coastal shader, followed by a return to the undeformed ridge.
        for j in range(4):
            r=j/4.
            xyz=points.copy()
            xyz[:,2]-=(1.-faststep(.153,.961,r+start))*height
            key=pose_shape(ob,'出岫　%d'%(j+1),xyz)
            chan='key_blocks["'+key.name+'"].value'
            keys(ob.data.shape_keys,chan,i0+1,np.maximum(.0,1.-4.*np.abs(rise-r)))
            del xyz
        if idx in (3,4):
            flex=v[ids,10]
            geometry=points.copy()
            geometry-=np.float32([1.,.26,.31])*flex[:,None]
            key=pose_shape(ob,'风过松枝',geometry)
            key.slider_max=2.
            z=q['tm']
            sway=.83+.276*np.sin(.971*z)+.172*np.sin(1.73*z-1.27)+.176*np.sin(2.22*z)
            keys(ob.data.shape_keys,'key_blocks["风过松枝"].value',frames,sway)
            del geometry
        del posx,posy,height,start,points,faces,lut,ids,uv
def spin(id):
    # ash.vert hash
    p=np.float32(np.float32(id)*np.float32(8.349)+np.float32(.15))
    v=np.mod(p*np.float32([.1031,.1030,.0973]),1.)
    v+=np.dot(v,v[[1,0,2]]+np.float32(33.33))
    return np.mod((v[[0,0,1]]+v[[1,2,2]])*v[[2,1,0]],1.)
def inkobjects(q,mat):
    from indigo import FIRST
    k.group('04　墨池　｜　穿过瓷片')
    clay=texmat('白瓷　｜　背光',(.513,.619,.686),r=.341)
    with np.load(CACHE/'松枝.npz') as a:v=a['v'];f=a['f'];transfers=a['motion']
    labels=v[f[:,0],12].astype('i')
    frames=np.flatnonzero(q['shot']==23)+1
    u=(frames-.5)/len(frames)
    for id in np.unique(labels):
        mask=labels==id
        ids,rev=np.unique(f[mask],return_inverse=True)
        obj=k.mesh('入水　｜　瓷片%03d'%id,v[ids,:3],rev.reshape(-1,3),[mat,clay],{'山水':v[ids,6:8]},True)
        kinds=v[f[mask,0],13].astype('i')
        obj.data.polygons.foreach_set('material_index',kinds)
        obj.data.polygons.foreach_set('use_smooth',kinds==0)
        x,y,z=spin(id)
        axis=Vector(normal(vc([x-.5,y-.5,z-.5])))
        base=v[ids[0],9:12]
        obj.rotation_mode='QUATERNION'
        if id>=128:
            t=q['tm'][frames-1]-1.
            angle=(y-.5)*1.537*t*(.446 if id>230 else 1.)
            loc=base+np.stack([.152*(x-.5)*t,.021*t*t,(-.096-.461*y)*t],axis=1)
            rotations=[Quaternion(axis,float(t)) for t in angle]
        else:
            motion=transfers[:,id]
            angle=u**2*np.array([step(.213,.41,y0) for y0 in u])*(1 if id>0 else 0)
            loc=motion[:,:,:3]@base+motion[:,:,3]+np.outer(angle,vc([x-.5,.31*z,.58*y-1.2]))
            rotations=[Quaternion(axis,float(t))@q0 for t,q0 in zip(angle,quats(motion[:,:,:3]))]
        keys(obj,'location',frames,loc)
        keys(obj,'rotation_quaternion',frames,rotations)
        show(obj,[21 if id>=128 else 1,121],[True,False])
    vol=bpy.data.volumes.new('钴蓝　｜　密度场');ob=k.add('入水　｜　墨云',vol)
    vol.filepath=str(FIRST)
    vol.is_sequence=True;vol.frame_duration=86;vol.frame_start=1;vol.sequence_mode='EXTEND'
    vol.display.density=3.
    show(ob,[1,121],[True,False])
    m=k.Mat('墨云　｜　体积',kind=None)
    p=m.node('VolumePrincipled')
    p.inputs['Color'].default_value=(.017,.051,.27,1.)
    p.inputs['Density'].default_value=11.78
    if 'Density Attribute' in p.inputs:p.inputs['Density Attribute'].default_value='density'
    else:
        info=m.node('VolumeInfo')
        m.link(m.mul(info.outputs['Density'],11.78),p.inputs['Density'])
    m.link(p.outputs[0],m.out.inputs['Volume'])
    vol.materials.append(m.done())
    return vol

GUIDE="""《碎海》　外景摄影棚
相机、焦段、焦点、船身位置及摇摆来自正片的逐帧采样。以场记标记为准切换镜头。
按空格播放，数字键盘 0 切换视角。默认是实体预览，可按 F12 在 Cycles 预览光照。
纸船包含前后两层纸、折面、纤维、船首印和水珠。修改「船心」的关键帧可改航迹。
「缓存」内的 PC2 海面取自两重频带及八支大涌浪，约三万三千个顶点，用于交互预览。
正片由 src 里的三维外景渲染器计算，还会细化浪沫、反射、焦散、天气、景深、金墨、光晕和色调。
请与缓存文件夹一起保留，本工程无需运行内嵌脚本。
"""
def build(day,lod=2):
    name=DAY if day else NIGHT
    with np.load(CACHE/(name+'海面.npz')) as store0:q=dict(store0)
    k.clean()
    s=k.scene;s.name='碎海　｜　'+name
    staging=DCC/('.定位　'+name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(staging),check_existing=False,compress=False)
    frames=camera(q,s,day)
    mat=glaze()
    drops=water(close=True)
    ship(q,frames,drops)
    pc=wave(name,q)
    if day:
        vol=inkobjects(q,mat)
        materials=island_mats(mat)
        islands(q,frames,materials,lod)
        desc='镜头 23—31，全长 1452 帧，第一帧对应正片第 98 秒。\n本工程第 121—142 帧在正片中还叠入一组水下跟拍的倒影，光线过渡见剪辑工程。\n通过「钴蓝」目录读取墨云，海上山岛及松树使用独立形态键，以便重调出水节奏和松枝摆动。\n清晨片段水面还包括逐帧烘焙的船波，附近波纹会随船身转向、吃水和航速变化。\n'
        hero=573
    else:
        walls(q,mat,frames)
        crest(s,drops)
        desc='镜头 00—10，全长 1152 帧，第一帧对应正片第 7 秒。\n近景露珠的滑动单独成轨。转入悬浪时，水冠直接读取与成片相同的逐帧网格。\n第 1114—1152 帧使用书斋的机位，以纸船为基准还原到风暴场景，光照过渡见剪辑工程。\n'
        hero=397
    configure(s,GUIDE+desc,hero,'碎海　'+name,'MATERIAL')
    def local(p):return '//'+p.relative_to(DCC).as_posix()
    pc.filepath=local(ARCH/(name+'海面.pc2'))
    if day:
        from indigo import FIRST
        vol.filepath=local(FIRST)
    else:
        for c in bpy.data.cache_files:c.filepath=local(flight.ABC)
    out=DCC/('海上　'+name+'.blend')
    if lod<2:out=CACHE/('Test'+name+'.blend')
    store(out)
    staging.unlink(missing_ok=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    build(int(args[0]),int(args[1]) if len(args)>1 else 2)
