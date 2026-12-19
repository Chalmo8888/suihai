"""Large-bowl studio. Executed by Blender 5.2 with factory settings."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
import bpy, mathutils, random, argparse,time
from mathutils import Vector, Matrix,Quaternion
from functools import lru_cache
def clean():
    global scene,root,focus,cam
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;root=scene.collection
    scene.name='碎海　｜　木案与瓷'
    scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=.18
    scene.render.engine='CYCLES';scene.render.fps=24
    scene.render.use_persistent_data=True
    scene.render.use_file_extension=True
    scene.render.film_transparent=False
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='16'
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    scene.view_settings.exposure=0.
    scene.render.resolution_percentage=100
    scene.render.resolution_x=1400;scene.render.resolution_y=700
    scene.render.filter_size=1.37
    p=bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type='OPTIX'
    p.refresh_devices()
    for d in p.devices:d.use=(d.type=='OPTIX')
    print('KILN RENDER NODE',[(d.name,d.type) for d in p.devices if d.use],flush=True)
    c=scene.cycles;c.device='GPU';c.samples=12
    c.use_adaptive_sampling=True
    c.adaptive_threshold=.026;c.adaptive_min_samples=6
    c.max_bounces=7;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=7;c.transparent_max_bounces=6
    c.volume_bounces=0;c.sample_clamp_indirect=5.
    c.blur_glossy=.75;c.pixel_filter_type='BLACKMAN_HARRIS';c.use_denoising=True
    c.denoiser='OPENIMAGEDENOISE';c.denoising_prefilter='ACCURATE';c.denoising_use_gpu=True
    c.seed=47;c.use_animated_seed=False
    scene.world=bpy.data.worlds.new('Indigo')
    scene.world.use_nodes=True
    wn=scene.world.node_tree.nodes.get('Background')
    wn.inputs[0].default_value=(.17,.25,.4,1);wn.inputs[1].default_value=.29
    bpy.context.preferences.filepaths.temporary_directory=str(TMP/'temp')
    bpy.context.preferences.filepaths.save_version=0
    group('01　镜头')
    cam=add('焦平面｜摄影机',bpy.data.cameras.new('Spherical'))
    cam.data.sensor_width=36
    cam.data.dof.use_dof=True
    cam.data.dof.aperture_blades=9;cam.data.dof.aperture_rotation=.052
    cam.data.dof.aperture_ratio=1.11
    cam.data.clip_start=.009;cam.data.clip_end=1200
    scene.camera=cam
    focus=add('跟焦',None);focus.empty_display_size=.10
    cam.data.dof.focus_object=focus
def group(name):
    global coll
    coll=bpy.data.collections.get(name)
    if coll is None:
        coll=bpy.data.collections.new(name);root.children.link(coll)
    return coll
def add(name,data):
    obj=bpy.data.objects.new(name,data)
    coll.objects.link(obj)
    return obj
def look(obj,target,roll=0):
    q=(Vector(target)-obj.location).to_track_quat('-Z','Y')
    if roll:q=q@Quaternion((0,0,1),roll)
    obj.rotation_mode='QUATERNION';obj.rotation_quaternion=q
def camera(pos,target,lens=62,aperture=.52,f=None,roll=0,shift=0):
    cam.location=pos
    look(cam,target,roll)
    focus.location=target if f is None else f
    cam.data.lens=lens
    cam.data.dof.aperture_fstop=aperture
    cam.data.shift_y=shift
def light(name,kind,pos,at,power,color=(1.,1.,1.),size=1.,y=None):
    d=bpy.data.lights.new(name,kind)
    obj=add(name,d);obj.location=pos;look(obj,at)
    d.energy=power;d.color=color
    if kind=='AREA':
        if y:d.shape='RECTANGLE';d.size_y=y
        d.size=size
    elif kind=='SUN':d.angle=radians(size)
    else:d.shadow_soft_size=size
    return obj
def mesh(name,p,f,mat=None,uv=None,smooth=False,bevel=0):
    d=bpy.data.meshes.new(name)
    ob=add(name,d)
    p=np.asarray(p,np.float32).reshape(-1,3)
    if type(f)==np.ndarray and len(f.shape)==2:
        f=np.ascontiguousarray(f.astype('i'))
        d.vertices.add(len(p));d.vertices.foreach_set('co',p.ravel())
        d.loops.add(f.size);d.loops.foreach_set('vertex_index',f.ravel())
        d.polygons.add(len(f));d.polygons.foreach_set('loop_start',np.arange(0,f.size,f.shape[1],dtype='i'))
        d.update(calc_edges=True)
    else:
        d.from_pydata(p.tolist(),[],f);d.update()
    if mat:
        for m in (mat if isinstance(mat,(list,tuple)) else [mat]):d.materials.append(m)
    if uv is not None:
        maps=uv if type(uv)==dict else {'UVMap':uv}
        li=np.empty(len(d.loops),dtype='i');d.loops.foreach_get('vertex_index',li)
        for k,v in maps.items():
            uvl=d.uv_layers.new(name=k)
            uvflat=np.ascontiguousarray(np.asarray(v).reshape(-1,2)[li].astype('f'))
            uvl.data.foreach_set('uv',uvflat.ravel())
    if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(d.polygons),dtype='bool'))
    if bevel>0:
        b=ob.modifiers.new('打磨','BEVEL');b.width=bevel;b.segments=3;b.harden_normals=True
        b.limit_method='ANGLE';b.angle_limit=.43
    return ob
BOXV=vc([[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]])
BOXF=np.array([[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
def box(n,center,dims,mat=None,b=.0):
    ob=mesh(n,.5*vc(dims)*BOXV,BOXF,mat,bevel=b);ob.location=center
    return ob
def boxes(n,arr,mat,b=.0):
    if not len(arr):return None
    d=vc(arr)
    p=d[:,0,None,:]+d[:,1,None,:]*.5*BOXV
    f=BOXF[None,:,:]+8*np.arange(len(arr))[:,None,None]
    return mesh(n,p.reshape(-1,3),f.reshape(-1,4),mat,bevel=b)
def curve(n,points,mat,r=.01,cyc=False):
    d=bpy.data.curves.new(n,'CURVE');d.dimensions='3D'
    d.bevel_depth=r;d.bevel_resolution=2
    d.materials.append(mat)
    for pts in points:
        sp=d.splines.new('POLY');sp.points.add(len(pts)-1)
        for p,v in zip(sp.points,pts):p.co=(*v,1)
        sp.use_cyclic_u=cyc
    return add(n,d)
def turn(n,points,mat,x=0,y=0,z=0,N=128):
    a=np.linspace(-pi,pi,N+1)[None,:]
    r,h=vc(points).T[:,:,None]
    p=xyz(r*np.cos(a),r*np.sin(a),h)
    ob=mesh(n,p,lattice(p.shape),mat,smooth=True)
    ob.location=(x,y,z)
    return ob
class Mat:
    def __init__(self,name,albedo=(.46,.46,.46),rough=.4,metal=0.,kind='BsdfPrincipled'):
        m=bpy.data.materials.new(name);m.diffuse_color=(*albedo,1)
        m.use_nodes=True;self.mat=m
        self.g=m.node_tree;self.g.nodes.clear();self.count=0
        self.out=self.node('OutputMaterial')
        self.bs=self.node(kind) if kind else None
        if self.bs:
            self.link(self.bs.outputs[0],self.out.inputs[0])
            if kind=='BsdfPrincipled':
                self.set('Base Color',albedo);self.set('Roughness',rough);self.set('Metallic',metal)
        self.coord=None
    def link(self,a,b):
        if isinstance(a,bpy.types.NodeSocket):self.g.links.new(a,b)
        else:
            if type(a) in (list,tuple,np.ndarray):
                if len(a)==3 and b.type=='RGBA':a=(*a,1)
            b.default_value=a
    def set(self,b,a):
        self.link(a,self.bs.inputs[b])
    def node(self,t,*inputs):
        n=self.g.nodes.new('ShaderNode'+t)
        n.location=(int(self.count//6)*245-1100,500-300*(self.count%6))
        self.count+=1
        for ix,param in enumerate(inputs):
            if param is not None:self.link(param,n.inputs[ix])
        return n
    def uv(self,k):q=self.node('UVMap');q.uv_map=k;return q.outputs[0]
    def pos(self,space='Object'):
        if self.coord is None:self.coord=self.node('TexCoord')
        return self.coord.outputs[space]
    def separate(self,s):return self.node('SeparateXYZ',s).outputs
    def join(self,*a):return self.node('CombineXYZ',*a).outputs[0]
    def op(self,t,*inputs,clamp=False):
        p=self.node('Math',*inputs);p.operation=t;p.use_clamp=clamp;return p.outputs[0]
    def mul(self,a,b):return self.op('MULTIPLY',a,b)
    def plus(self,a,b):return self.op('ADD',a,b)
    def invert(self,a):return self.op('SUBTRACT',1.,a)
    def scale(self,a,s):
        p=self.node('VectorMath',a);p.operation='SCALE';self.link(s,p.inputs['Scale'])
        return p.outputs[0]
    def noise(self,pos,scale,detail=3.,rough=.5,dist=0):
        q=self.node('TexNoise',pos)
        for k,v in zip(['Scale','Detail','Roughness','Distortion'],[scale,detail,rough,dist]):self.link(v,q.inputs[k])
        return q.outputs[0]
    def mix(self,a,b,t,mode='MIX'):
        p=self.node('MixRGB',t,a,b);p.blend_type=mode;return p.outputs[0]
    def tex(self,fn,v,isdata=True,box=False):
        n=self.node('TexImage',v);n.image=bpy.data.images.load(str(ART/fn),check_existing=True)
        if isdata:n.image.colorspace_settings.name='Non-Color'
        if box:n.projection='BOX';n.projection_blend=.19
        return n.outputs[0]
    def ramp(self,v,pts):
        c=self.node('ValToRGB',v)
        ramp=c.color_ramp
        ramp.elements.remove(ramp.elements[1]);ramp.interpolation='EASE'
        for i,(x,col) in enumerate(pts):
            e=ramp.elements.new(x) if i else ramp.elements[0]
            e.position=x
            if type(col) not in [list,tuple]:col=(col,col,col)
            e.color=(*col,1.)
        return c.outputs[0]
    def bump(self,v,dist=.001,strength=.36,normal=None):
        b=self.node('Bump')
        self.link(v,b.inputs['Height']);self.link(dist,b.inputs['Distance']);self.link(strength,b.inputs['Strength'])
        if normal is not None:self.link(normal,b.inputs['Normal'])
        return b.outputs[0]
    def done(self):
        # Compact graph layout by dependency depth
        depths={}
        def visit(n,x=0):
            if depths.get(n,1e9)<=x:return
            depths[n]=x
            for j in n.inputs:
                for link in j.links:visit(link.from_node,x-1)
        visit(self.out)
        for d in set(depths.values()):
            y=0
            for n in self.g.nodes:
                if depths.get(n)==d:
                    n.location=(d*340,y);y-=850 if n==self.bs else 515 if n.type in ['TEX_IMAGE','TEX_NOISE','TEX_COORD'] else 320
        return self.mat
def flat(name,col,r=.52,met=0):return Mat(name,col,r,met).done()
def emissive(name,col,power):
    m=Mat(name,col,kind='Emission');m.set('Color',col);m.set('Strength',power)
    return m.done()
def qinghua():
    m=Mat('01　雨过天青  /  釉下钴料与开片',rough=.16)
    pos=m.uv('Scenery')
    sc=m.uv('Craze')
    q=m.tex('qinghua.png',pos,False)
    x,z=m.separate(m.uv('Thrown'))[:2]
    kiln=m.separate(m.tex('kiln.png',sc))
    fiss,micro,iron=kiln[:3]
    # Keep the lightest strokes blue and grade the darkest strokes to Ming cobalt
    ink=m.separate(q)
    fade=m.ramp(z,[(.068,0.),(.086,1.),(.857,1.),(.869,0.)])
    band=m.ramp(z,[(0.,0.),(.018,0.),(.020,1.),(.0245,1.),(.026,0.),(.047,0.),(.049,.91),(.053,.91),(.055,0.),(.074,0.),(.076,1.),(.079,1.),(.081,0.),(.097,0.),(.098,.87),(.101,.87),(.102,0.),(.858,0.),(.86,.99),(.8645,.99),(.866,0.),(.877,0.),(.879,1.),(.888,1.),(.890,0.),(.913,0.),(.916,1.),(.921,1.)])
    value=m.op('MINIMUM',m.invert(band),m.mix((1,1,1),ink[0],fade))
    alb=m.ramp(value,[(.0,(.006,.025,.116)),(.068,(.008,.048,.225)),(.22,(.032,.137,.35)),(.51,(.206,.362,.56)),(.85,(.54,.625,.693)),(1.,(.82,.842,.828))])
    # veins and small iron spots below the glossy coat
    alb=m.mix(alb,(.12,.092,.063),m.mul(fiss,.58),'MULTIPLY')
    alb=m.mix(alb,(.088,.042,.018),m.mul(iron,.88))
    # A propagating front runs over the outside before the first tiles lift
    progress=m.node('Value');progress.name='Fracture';progress.outputs[0].default_value=-.2
    pulse=m.separate(m.tex('rupture.png',m.join(m.plus(x,.5),z,0.)))
    active=m.op('MULTIPLY',m.op('SUBTRACT',progress.outputs[0],pulse[0]),36.,clamp=True)
    release=m.node('Value');release.name='SeamClock';release.label='断口分离（毫秒）'
    release.outputs[0].default_value=0.
    start,end=m.separate(m.uv('SeamTiming'))[:2]
    age=m.op('SUBTRACT',release.outputs[0],start)
    span=m.op('MAXIMUM',m.op('SUBTRACT',end,start),.0001)
    phase=m.op('DIVIDE',age,span,clamp=True)
    active=m.mul(active,m.ramp(phase,[(0.,1.),(1.,0.)]))
    ext=m.separate(m.uv('Outer'))[0]
    outside=m.mul(ext,m.ramp(z,[(.099,0.),(.154,1.),(.897,1.),(.922,.009)]))
    lines=m.mul(m.mul(active,outside),m.plus(m.mul(pulse[1],1.18),m.mul(pulse[2],.42)))
    alb=m.mix(alb,(.005,.0035,.0045),lines)
    # tiny imperfections on the unglazed foot
    unglazed=m.mul(m.ramp(z,[(0.,1.),(.010,1.),(.013,0.)]),m.plus(.225,m.mul(micro,.57)))
    alb=m.mix(alb,(.321,.202,.094),unglazed)
    m.set('Base Color',alb)
    m.set('IOR',1.49);m.set('Coat Weight',.22);m.set('Coat Roughness',.118)
    m.set('Roughness',m.plus(.115,m.mul(m.invert(micro),.142)))
    wob=m.noise(m.pos(),15.,3,.43)
    n=m.bump(micro,.00018,.53,m.bump(wob,.0021,.39))
    n=m.bump(m.invert(lines),.0011,.78,n)
    m.set('Normal',n);m.set('Coat Normal',n)
    return m.done()
def maps(uv,seams=None):
    theta,z,inside=uv.T
    # UV relative to -Y, 3 hand-painted panoramas. Flip inside so the pine
    # always extends into the white area as viewed from the water.
    u=np.where(inside>.5,.45-(theta-.5)*3.,.493+theta*3.)
    v=np.where(inside>.5,(z-.435)/.412,(z-.112)/.744)
    # white margin in the unpainted base
    v=np.clip(v,.003,.997)
    # consistent scaling (UV compression at foot deliberately less pronounced)
    scene_uv=np.c_[u,v]
    comb=z+(.00034*np.sin(49*theta)+.00028*np.sin(86*theta+.01))*z
    if seams is None:seams=np.tile([24.,25.],(len(uv),1))
    return {'Scenery':scene_uv,'Craze':np.c_[6.*theta+.11*inside,z*1.36],'Thrown':np.c_[theta,comb],'Outer':np.c_[1.-inside,inside],'SeamTiming':seams}
def lathed(glaze):
    p,f,uv=unbroken()
    ob=mesh('大海碗　｜　整器',p,f,glaze,maps(uv),True)
    d=ob.modifiers.new('合缝','WELD');d.merge_threshold=.000003
    return ob

def lacquer():
    m=Mat('榫卯　｜　褪漆紫檀')
    x,y,z=m.separate(m.pos())
    p=m.join(m.mul(x,.718),m.mul(y,.345),m.mul(z,1.62))
    q=m.tex('fine_grained_wood_Diffuse_2k.jpg',p,False,True)
    rough=m.tex('fine_grained_wood_Rough_2k.jpg',p,True,True)
    growth=m.node('NewGeometry').outputs['Position']
    scr=m.tex('dark_wooden_planks_Rough_2k.jpg',m.scale(growth,.088),True,True)
    scr=m.mix(m.noise(growth,17.,6.,.62),scr,.38)
    wood=m.ramp(m.mul(q,8.75),[(.00,(.003,.0012,.00078)),(.2,(.014,.0047,.0025)),(.45,(.049,.0135,.0045)),(.75,(.163,.052,.019)),(1.,(.19,.084,.036))])
    edge=m.node('NewGeometry').outputs['Pointiness']
    flake=m.ramp(m.plus(m.op('SUBTRACT',m.mul(edge,3.),1.135),m.mul(scr,.46)),[(.79,0.),(.95,1.)])
    m.set('Base Color',m.mix(wood,(.32,.13,.038),m.mul(flake,.68)))
    m.set('Roughness',m.plus(.252,m.mul(rough,.55)))
    m.set('Specular IOR Level',.21);m.set('Coat Weight',.116);m.set('Coat Roughness',m.plus(.17,m.mul(scr,.6)))
    gn=m.bump(m.noise(growth,326.,4,.573),.0026,.35,m.bump(scr,.0068,.55,m.bump(q,.088,.80)))
    m.set('Normal',gn);m.set('Coat Normal',gn)
    return m.done()
def stone():
    m=Mat('夜色　｜　水磨青石')
    p=m.scale(m.pos(),.21)
    alb=m.tex('slate_floor_Diffuse_2k.jpg',p,False,True)
    rough=m.tex('slate_floor_Rough_2k.jpg',p,True,True)
    v=m.tex('slate_floor_Displacement_2k.jpg',p,True,True)
    m.set('Base Color',m.mix(alb,(.21,.51,.63),.85,'MULTIPLY'))
    m.set('Roughness',m.plus(.056,m.mul(rough,.235)))
    m.set('Specular IOR Level',.74)
    g=m.noise(p,13.,5,.55)
    n=m.bump(rough,.0025,.22,m.bump(v,.014,.24,m.bump(g,.012,.25)))
    m.set('Normal',n)
    return m.done()
def room():
    group('02　木案　｜　檀木与铜')
    wood=lacquer()
    gilt=flat('岁月　｜　氧化铜',(.17,.074,.019),.316,.83)
    dark=flat('背阴的木头',(.018,.006,.003),.49)
    blue=flat('远处的漆',(.014,.036,.048),.46)
    ochre=flat('书脊',(.058,.039,.016))
    plaster=flat('墙上的暗青',(.019,.043,.063))
    p=vc([edge-2.8,0.,H]);w=4.2
    for i,(depth,offset,thick,bevel) in enumerate([(0.,0.,.116,.024),(.112,.018,.052,.021),(.16,.029,.036,.007),(.193,.025,.040,.018),(.23,.066,.11,.014),(.334,.040,.045,.014),(.373,.065,.056,.009),(.427,.104,.355,.012),(.773,.094,.057,.025)]):
        mat=wood if i!=2 else gilt
        box('桌沿',p-vc([0.,0.,depth+thick*.5]),(5.6-offset*2,w-2*offset,thick),mat,bevel)
    # Square spiral key meander in brass wire on the narrow side
    for direction in [-1,1]:
        wire=[]
        for j in range(18):
            y=(j-8.5)*.212
            wire.append([(edge-.101,(y+.018*(a-6))*direction,H-.608+.018*(b-6))
                        for a,b in [(0,0),(0,12),(8,12),(8,4),(4,4),(4,8),(6,8)]])
            wire.append([(edge-.101,(y+.018*(a-6))*direction,H-.608+.018*(b-6)) for a,b in [(12,12),(12,0),(2,0),(2,10)]])
        if direction>0:curve('回纹镶丝',wire,gilt,.0055)
    for y in [-1.73,1.73]:
        for x in [edge-.395,edge-5.2]:
            box('桌腿',(x,y,(H-.6)*.5),(.374,.366,H-.6),wood,.046)
            for z,r in [(.14,.078),(H-.86,.223),(H-.98,.080),(.297,.12)]:
                box('腿足',(x,y,z),(.417,.415,r),wood,.025)
            for z in [.19,H-.934]:
                box('束金',(x,y,z),(.42,.418,.018),gilt,.005)
            box('腿足',(x,y,.062),(.37,.37,.129),gilt,.022)
    for x in [edge-.395,edge-5.2]:
        for j in range(2):
            box('横枨',(x,0,1.754+.163*j),(.114,3.48,.102),wood,.025)
    # ancient scrolls, brush tray and pen pot, off the line of action
    for i in range(4):
        q=box('线装书',(-3.56+.086*i,.44,H+.091+i*.139),(1.23,1.53,.13),blue if i%2 else ochre,.011)
        q.rotation_euler.z=-.17+i*.029
    turn('小砚',[(.0,0),(.51,0),(.53,.06),(.527,.122),(.432,.139),(.37,.051),(0.,.051)],dark,-3.1,-.94,H)
    group('03　书斋　｜　窗棂与屏风')
    slate=stone()
    box('青石地面',(0.,1.,-.16),(42,40,.32),slate)
    box('背墙',(6.77,10.52,7.2),(12.6,.4,14.4),plaster)
    box('背墙西',(-13.,10.52,7.2),(6.4,.4,14.4),plaster)
    box('腰墙',(-4.45,10.46,1.83),(12,.42,3.66),plaster)
    box('梁以上',(-4.45,10.46,12.67),(12,.42,4.6),plaster)
    box('东墙',(12.,2.,7.2),(.42,17,14.4),plaster)
    box('天花',(0.,1.,13.5),(32.,24.,.2),dark)
    for z in [.24,.56,3.50,3.72,10.32,10.7]:
        box('墙枋',(0,10.12,z),(24,.43,.245 if z!=.56 else .09),wood,.025)
    for X in [-10,-7.4,-4.8,-2.2,.4,3.,5.6,8.2]:
        box('立柱',(X,10.,6.),(.30,.47,12.),wood,.056)
        box('窗扣',(X,9.735,4.48),(.335,.088,.28),gilt,.017)
        box('承重脚',(X,10.,.44),(.54,.63,.86),dark,.07)
    bars=[];fine=[]
    for k in range(4):
        X=-8.7+2.6*k
        for x in [-1.117,0,1.117]:bars.append(((X+x,10,7.),(.106,.17,6.6)))
        for z in [3.93,4.17,5.19,6.39,7.59,8.79,9.99,10.156]:bars.append(((X,10.,z),(2.49,.156,.087)))
        for dx in [-.56,.56]:
            for jj in range(5):
                Z=4.59+1.2*jj
                for f in [-1,1]:
                    fine.append(((X+dx+f*.34,10,Z),(.078,.098,1.086)))
                    fine.append(((X+dx,10,Z+f*.34),(1.12,.098,.078)))
                    fine.append(((X+dx+f*.23,10,Z),(.058,.096,.68)))
                    fine.append(((X+dx,10,Z+f*.235),(.45,.085,.069)))
    boxes('隔扇',bars,wood,.008)
    boxes('万字回纹窗',fine,dark,.004)
    # daylight, intentionally bright but transparent to the low sun
    back=box('天井',(-4.8,11.32,7.),(14.,.09,9.),emissive('庭院天光',(1.,.628,.292),4.637))
    back.visible_shadow=False;back.visible_diffuse=False;back.visible_glossy=False
    # shelves receding into shadow, rolled sutras and porcelain silhouettes
    rng=random.Random(98)
    green=flat('天青釉',(.027,.054,.069),.27)
    red=flat('髹漆',(.043,.007,.002),.32)
    for xbase in (4.4,9.77):
        cy=8.52
        for j in range(7):
            z=.31+j*1.67
            box('搁板',(xbase,cy,z),(5.47,1.73,.142),wood,.029)
            box('档板',(xbase,cy+.2,z-.11),(5.24,.12,.142),gilt,.008)
            xc=xbase-2.31
            while xc<xbase+1.49:
                if rng.random()<.45:
                    r=rng.uniform(.68,1.19);shape=[(.0001,0),(.32,0),(.32,.06),(.41,.26),(.45,.53),(.427,.68),(.35,.805),(.23,.864),(.167,.95),(.15,1.08),(.21,1.12),(.20,1.155),(.13,1.15)]
                    turn('远处的瓶',[(a*r,b*r) for a,b in shape],rng.choice([gilt,green,red,blue]),xc+.49,cy-.05,z+.07,40);xc+=1.28
                else:
                    for b in range(rng.randint(2,6)):
                        book=box('书函',(xc+.6,cy,z+.166+.194*b),(1.25,1.132,.182),rng.choice([blue,dark,ochre]),.02)
                        book.rotation_euler.z=rng.uniform(-.13,.13)
                    xc+=1.434
        for dx in (-2.68,2.68):box('柜脚',(xbase+dx,cy,5.4),(.16,1.67,10.8),dark,.025)
    group('04　光　｜　尘埃')
    # sun skims the side and grazes the polished rim
    light('晨光','SUN',(-6.87,10.,5.74),(0,0,0),15.9,(1.,.512,.213),.68)
    light('窗下','AREA',(-4.23,9.6,6.9),(.21,0.,2.73),870,(1.,.693,.374),8.4,5.4)
    light('天光补','AREA',(4.7,-4.32,6.9),(0,0,3.2),304,(.476,.711,1.),4.5,3.02)
    light('白墙反光','AREA',(-4.53,-1.65,6.54),(0,0,3.9),465,(1.,.64,.31),1.81,3.3)
    light('天光暗沿','AREA',(4.68,4.24,6.1),(1.27,.18,3.3),399,(.33,.691,1.),.66,4.8)
    light('地面反光','AREA',(-1.88,-2.47,.32),(0,0,4.),59,(1.,.532,.24),4.31,1.86)
    light('窗中亮痕','AREA',(1.91,4.24,4.86),(1.15,.0,3.3),146,(1.,.678,.385),1.96,.203)
    light('一线琥珀','AREA',(.27,4.92,1.94),(1.21,.16,.42),224,(1.,.51,.239),1.03,2.194)
    light('火边','AREA',(-3.2,2.,4.87),(.06,0,4.234),184,(1.,.45,.17),.32,2.9)
    light('瓷底','AREA',(-2.2,-1.50,1.97),(.467,0,.84),172,(1.,.71,.4),1.24,2.6)
    light('晨线','AREA',(4.05,2.23,2.76),(.6,0,.3),119,(.32,.59,1.),.78,2.5)
    return
    mist=Mat('窗前的烟',kind=None)
    v=mist.node('VolumeScatter');mist.link((.96,.948,.903),v.inputs['Color'])
    mist.link(.0062,v.inputs['Density']);mist.link(.35,v.inputs['Anisotropy'])
    mist.link(v.outputs[0],mist.out.inputs['Volume'])
    ob=box('尘光',(0.,4.,5.62),(21,12.,11.2),mist.done());ob.display_type='WIRE'
def water_mat():
    m=Mat('澄澈　｜　折射率 1.333',(.957,.981,.998),.022)
    m.set('Transmission Weight',1.);m.set('IOR',1.333)
    a=m.node('VolumeAbsorption',(.086,.51,.71,1.),1.42)
    m.link(a.outputs[0],m.out.inputs['Volume'])
    return m.done()
def paperboat():
    m=Mat('宣纸',(.92,.861,.686),.45)
    m.set('Sheen Weight',.39)
    m.set('Emission Color',(.644,.484,.362));m.set('Emission Strength',.098)
    board=m.done()
    p=[];f=[];indices=[]
    for panel,side,k in foldpattern():
        indices.append(k)
        f.append(list(range(len(p),len(p)+len(panel))))
        p.extend(panel)
    lapel=flat('湿宣　｜　折边',(.75,.581,.373),.42)
    deck=flat('纸峰　｜　折面',(.98,.95,.871),.51)
    obj=mesh('小舟　｜　远景',p,f,[board,lapel,deck])
    obj.data.polygons.foreach_set('material_index',np.array(indices,dtype='i'))
    mo=obj.modifiers.new('纸厚','SOLIDIFY');mo.thickness=.003
    q=obj.modifiers.new('纸边','BEVEL');q.width=.001;q.segments=2
    return obj
def staticfluid(water):
    a=np.linspace(0,pi*2,256+1)[None,:]
    r=np.linspace(.00001,.889,92)[:,None]
    x=np.cos(a)*r;y=np.sin(a)*r
    z=.643+.009*np.sin(x*19.-4*y)+.003*np.cos(y*46.+x*23.)+.004*np.sin(y*24.-x*22.)
    p=xyz(x,y,z)
    # reverse order: tangent then inward
    lo=thrown(a/(2*pi)+.25,np.linspace(.89,.00001,86)[:,None],1)
    lo[:,:,:2]*=1.0011
    v=np.vstack([p[::-1][::-1],lo])
    ob=mesh('水面预演',v,lattice(v.shape,-1),water,smooth=True)
    return ob
def setpose(obj,T,p,sc=1.):
    obj.matrix_world=Matrix.Translation(Vector(p))@Matrix(T.tolist()).to_4x4()@Matrix.Scale(sc,4)
def compose(t,shot):
    T,p=rigid(t)
    setpose(bowl,T,p);setpose(waves,T,p)
    setpose(boat,T@rz(-.34),p+T@vc((.221,.141,.649)),.1)
    center=p+T@vc((0.,0.,.504))
    if shot==0:
        camera((.086,-4.97,4.558),(-.164,0,4.166),60,1.12,p+T@vc((.054,-.728,.601)))
    if shot==1:
        camera((.01,-1.51,8.34),(-.093,0.,4.2),38,1.24,p+T@vc((.221,.141,.649)))
    if shot==2:
        camera((.45,-4.21,center[2]+.491),center+vc((.062,0,.11)),43,.831,center+vc((.103,-.671,.084)))
    if shot==3:
        camera((1.44,-5.38,.17),(.656,0.,.985),43,.53,center+vc((.05,-.646,.09)))
    if shot==4:
        camera((2.261,-2.26,.092),(1.03,-.09,.102),76,1.931,(1.07,-.324,.094))
    if shot==5:
        camera((3.29,-1.86,3.94),(-.168,0.,3.705),86,1.57,(.083,-.189,3.72))
    if shot==6:
        camera((2.23,-6.07,2.752),(.136,0,2.8),35,.57,center)
def render(name):
    start=time.time()
    scene.render.filepath=str(PRE/(name+'.png'))
    if name.startswith('X'):
        scene.render.image_settings.media_type='MULTI_LAYER_IMAGE';scene.render.image_settings.exr_codec='PIZ';scene.view_layers[0].use_pass_z=True;scene.view_layers[0].use_pass_mist=True
        scene.world.mist_settings.start=0.;scene.world.mist_settings.depth=20.;scene.world.mist_settings.falloff='LINEAR'
        scene.render.filepath=str(PRE/(name+'.exr'))
    bpy.ops.render.render(write_still=True)
    print(f'DONE {name}  {time.time()-start:.2f}s',flush=True)
def save(path):
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=True)
def preview():
    global bowl,boat,waves
    a=argparse.ArgumentParser()
    a.add_argument('--width',type=int,default=1152)
    a.add_argument('--samples',type=int,default=12)
    a.add_argument('--shots',type=int,nargs='+',default=[0,1,2,3,4,5])
    a.add_argument('--tag',default='A')
    a.add_argument('--save',action='store_true')
    cfg=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    clean();room()
    group('05　海碗')
    glaze=qinghua()
    bowl=lathed(glaze);waves=staticfluid(water_mat());boat=paperboat()
    scene.render.resolution_x=cfg.width;scene.render.resolution_y=cfg.width//2
    scene.cycles.samples=cfg.samples
    for i,shot in enumerate(cfg.shots):
        t=[-.021,-.146,.123,.326,.337,-.056,.148][shot]
        compose(t,shot)
        if i==0 and cfg.save:save(TMP/'dev'/'试光.blend')
        render(f'{cfg.tag}{shot:02d}')
if __name__=='__main__':preview()
