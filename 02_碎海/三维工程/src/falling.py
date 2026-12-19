"""The study from the final cut, native cameras, 113 fragments and the
complete water animation, ready to scrub in a clean Blender installation.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cutkeys import *
from claypack import *
import fontis, impact as im
GUIDE="""《碎海》　书斋与坠瓷
36 厘米口径。每一场景单位对应 18 厘米。
时间线 1—1032 帧，每秒 24 帧。第 1 帧对应正片第 55.000 秒。
镜头 11 至 22 的标记可用于切换。第 613 帧接触地面，第 655 帧切换到分离瓷片。
可单独选中 113 片瓷片，修改位置、旋转曲线和四套釉下彩坐标与断口分离时间。
第 712 帧以后纸船已被水幕淹没。「跟焦」空物体控制摄影机的对焦距离。
摄影机位置、光圈、焦距及裂纹进度均已写入动画。

直接按空格预演，数字键盘 0 切换机位。纹理和场景已入包。
请保留旁边的「缓存」目录，四条 Alembic 网格记录水面、喷滴、薄膜及小瓷屑。
交互网格由成片粒子场减面得到，部分极小飞沫省略。成片逐帧重建完整网格。
直接按 F12 可预览 Cycles 材质和光照，片中的镜头光晕、悬尘、颗粒、色调均在后期完成。
影片级渲染由同目录 src 下的 desk.py、room_camera.py、frames.py、lens.py 驱动。
"""
NAME='书斋　坠瓷.blend'
def shard_meshes(db,glaze,clay):
    k.group('06　开片　｜　一百一十三片')
    fi=db['f']
    lim=np.cumsum(np.r_[0,db['count']])
    ids=np.repeat(np.arange(len(lim)-1),db['count'])
    face=ids[fi[:,0]]
    assert np.all(ids[fi]==face[:,None])
    allpieces=[]
    assert len(db['count'])==113
    for n,c in enumerate(db['center']):
        select=face==n
        a,b=lim[n:n+2]
        indices=fi[select]-int(a)
        color=db['mat'][select]
        p=db['p'][a:b]-c
        uv=db['uv'][a:b]
        ob=k.mesh('瓷片　%03d'%n+('　松枝' if n==0 else ''),p,indices,[glaze,clay],k.maps(uv,db['timing'][a:b]),True)
        ob.data.polygons.foreach_set('material_index',color.astype('i'))
        ob.data.polygons.foreach_set('use_smooth',color==0)
        ob['片号']=n
        ob['破裂延时']=float(db['delay'][n])
        allpieces.append(ob)
    return allpieces
def film(scene):
    scene.frame_start=1;scene.frame_end=COUNT
    for i in ROOM:scene.timeline_markers.new('%02d　%s'%(i,SHOT[i][0]),frame=int(CUT[i]-FIRST+1))
    frames=np.arange(1,COUNT+1,dtype='i')
    table=[film_index(f) for f in frames]
    impact=float(im.impact)
    split=min(j+1 for j,(_,_,t) in enumerate(table) if t>=impact+.00057)
    hide=min(j+1 for j,(_,_,t) in enumerate(table) if t>impact+.005)
    assert split==655 and hide==712
    print('Exposure',split,hide,flush=True)
    bLoc=[];bM=[];paper=[];paperLoc=[]
    cameras=[];lenses=[];apertures=[];focus=[];pos=[];progress=[];elapsed=[]
    section=[]
    for f,(s,n,t) in zip(frames,table):
        T,p=rigid(min(t,impact))
        bLoc.append(p);bM.append(T)
        pilot=hero(t)
        offset=pilot[:3].copy()
        offset[2]-=step(.15,.328,t)*.128+.0022
        paper.append(ry(-pilot[3]*.68)@rx(pilot[4]*.68)@rz(pilot[5]))
        paperLoc.append(offset)
        tip,age=glaze_drive(t,impact)
        progress.append(tip);elapsed.append(age)
        u=(n+.5)/DUR[s]
        k.camera(*studio_cam(s,u))
        rot=k.cam.rotation_quaternion.copy()
        if cameras:rot.make_compatible(cameras[-1])
        cameras.append(rot)
        pos.append(k.cam.location[:]);lenses.append(k.cam.data.lens)
        apertures.append(k.cam.data.dof.aperture_fstop)
        focus.append(k.focus.location[:])
        if f>=split:
            idx=(t-impact)/im.db['dt']
            j=min(len(im.db['motion'])-2,int(max(idx,0)))
            section.append(blend(im.db['motion'][j],im.db['motion'][j+1],sat(idx-j)))
    keys(k.focus,'location',frames,focus)
    keys(k.cam,'location',frames,pos)
    keys(k.cam,'rotation_quaternion',frames,cameras)
    keys(k.cam.data,'lens',frames,lenses)
    keys(k.cam.data,'dof.aperture_fstop',frames,apertures)
    move(im.bowl,frames[:split],bM[:split],bLoc[:split])
    show(im.bowl,[1,split],[True,False])
    move(im.boat,frames[:hide],paper[:hide],paperLoc[:hide])
    im.boat.scale=(.1,.1,.1)
    show(im.boat,[1,hide],[True,False])
    tree=im.glaze.node_tree
    keys(tree,'nodes["Fracture"].outputs[0].default_value',frames,progress)
    keys(tree,'nodes["SeamClock"].outputs[0].default_value',frames,elapsed)
    # The rendering object is a single evaluated mesh. Here each fragment
    # gets its own local pivot and editable rigid motion curves.
    original=im.fired.data
    bpy.data.objects.remove(im.fired,do_unlink=True)
    if not original.users:bpy.data.meshes.remove(original)
    pieces=shard_meshes(im.db,im.glaze,im.clay)
    mats=np.asarray(section)
    for n,ob in enumerate(pieces):
        move(ob,frames[split-1:],mats[:,n,:,:3],mats[:,n,:,3])
        show(ob,[1,split],[False,True])
    return pieces
def importwater(s,test):
    path=CACHE/'sample.abc' if test else FILE
    bpy.ops.wm.alembic_import(filepath=str(path),relative_path=False,set_frame_range=False,
                               always_add_cache_reader=True,as_background_job=False)
    group=k.group('07　水幕与细屑　｜　逐帧缓存')
    for item,label in fontis.LAYER.items():
        ob=s.objects[item]
        for coll in tuple(ob.users_collection):coll.objects.unlink(ob)
        group.objects.link(ob);ob.name=label
        ob.data.materials.append(im.clay if item=='Chips' else im.liquid)
        for mod in ob.modifiers:
            if mod.type=='MESH_SEQUENCE_CACHE':
                mod.name='逐帧几何'
                if hasattr(mod,'use_vertex_interpolation'):mod.use_vertex_interpolation=False

        if item=='Films':
            mod=ob.modifiers.new('表面张力','SOLIDIFY');mod.thickness=.0075;mod.offset=0.
            mod=ob.modifiers.new('水幕','SUBSURF');mod.levels=0;mod.render_levels=1
    s.camera=k.cam
def export(test):
    im.setstudio(3840,28)
    s=k.scene
    s.name='碎海　｜　书斋与坠瓷'
    scene=s
    s.render.image_settings.media_type='IMAGE'
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_depth='16'
    s.render.image_settings.color_mode='RGB'
    s.render.resolution_percentage=50
    s.cycles.adaptive_min_samples=8
    s.cycles.adaptive_threshold=.024
    s.render.use_motion_blur=False
    s.view_layers[0].use_pass_z=False
    s.view_layers[0].use_pass_mist=False
    k.cam.data.passepartout_alpha=1.
    im.glaze.diffuse_color=(.723,.766,.822,1.)
    im.liquid.diffuse_color=(.21,.506,.657,1.)
    pieces=film(s)
    print('Motion',len(pieces),len(bpy.data.actions),flush=True)
    importwater(s,test)
    configure(s,GUIDE,386,'碎海　坠瓷','TEXTURE')
    target=(CACHE/'rig.blend' if test else DCC/NAME)
    if not test:
        # Establish the actual directory before making the Alembic link
        # relative. An unsaved file has no base from which to resolve it.
        store(target)
        for c in bpy.data.cache_files:
            c.filepath='//'+FILE.relative_to(DCC).as_posix()
    store(target)
if __name__=='__main__':export('--test' in sys.argv)
