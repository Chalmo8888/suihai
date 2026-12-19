"""Alembic archive for the animator's stage. Blender 5.2, no scripts
required when the saved blend file is opened or scrubbed.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from claypack import *
import kiln as k,impact as im
import bpy,functools,json
from types import SimpleNamespace
from lacery import crown
SAMPLES=[1,36,304,498,671,756,891,996,1032]
LAYER={'Sea':'海面　｜　粒子体','Spray':'喷滴　｜　水珠与水舌','Films':'水幕　｜　翻卷','Chips':'瓷屑　｜　细片'}
SIZES={key:(4 if key=='Films' else 3) for key in LAYER}
mat=object()
clay=object()
def init():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.temporary_directory=str(TMP/'temp')
    bpy.context.preferences.filepaths.save_version=0
    s=bpy.context.scene
    s.render.fps=24
    s.frame_start=1
    s.frame_end=COUNT
    return s
def driver(scene):
    layers={}
    for key in LAYER:
        d=bpy.data.meshes.new(key+'Shape')
        obj=bpy.data.objects.new(key,d)
        scene.collection.objects.link(obj)
        m=obj.modifiers.new('Active samples','DISPLACE')
        m.strength=0.
        m.keyframe_insert('strength',frame=1)
        m.keyframe_insert('strength',frame=scene.frame_end)
        layers[key]=d
    return layers
def storemesh(d,p,i,smooth):
    p=np.ascontiguousarray(p,dtype='f').reshape(-1,3)
    i=np.ascontiguousarray(i,dtype='i')
    d.clear_geometry()
    d.vertices.add(len(p));d.vertices.foreach_set('co',p.ravel())
    d.loops.add(i.size);d.loops.foreach_set('vertex_index',i.ravel())
    d.polygons.add(len(i));d.polygons.foreach_set('loop_start',np.arange(0,i.size,i.shape[1],dtype='i'))
    if smooth:d.polygons.foreach_set('use_smooth',np.ones(len(i),dtype='bool'))
    d.update(calc_edges=True)
class Collector:
    def __init__(self):
        self.samples={key:[] for key in LAYER}
    def mesh(self,name,p,f,material,**opts):
        if material==clay:idx='Chips'
        elif name.startswith('湿幕'):idx='Films'
        else:idx='Spray'
        i=np.asarray(f,dtype='i')
        if SIZES[idx]==3 and i.shape[1]==4:
            i=np.concatenate([i[:,[0,1,2]],i[:,[0,2,3]]])
        o=SimpleNamespace(p=np.asarray(p,dtype='f').reshape(-1,3),i=i,hide_render=False,
            modifiers=SimpleNamespace(new=lambda *args,**kwargs:SimpleNamespace()))
        self.samples[idx].append(o)
        return o
    def merged(self,key):
        v=[];i=[];n=0
        for blob in self.samples[key]:
            if blob.hide_render or not len(blob.p):continue
            v.append(blob.p);i.append(blob.i+n);n+=len(blob.p)
        if n==0:
            # Keep the object in the archive at frames where there are no
            # particles. The tiny, non-degenerate placeholders lie below set.
            m=SIZES[key]
            a=np.float32([[0,0,-3],[.0002,0,-3],[.0002,.0002,-3],[0,.0002,-3]])[:m]
            return a,np.arange(m,dtype='i')[None,:]
        return np.concatenate(v),np.concatenate(i)
def stage(indices,filename):
    scene=init();scene.frame_end=len(indices)
    layers=driver(scene)
    errors=[]
    shape={}
    sp=functools.lru_cache(None)(im.sphere_template)
    im.sphere_template=lambda n=1:sp(3 if n>=5 else 1)
    with np.load(ART/'shards.npz') as z:
        im.contact=z['strike']
        im.impact=float(z['impact'])
    im.dyn=[]
    def callback(s,*_):
        if errors:return
        fr=s.frame_current
        try:
            n=indices[fr-1]
            shot,local,t=film_index(n)
            a=Collector()
            im.dyn=[]
            im.mesh=k.mesh=a.mesh
            with np.load(entry(n)) as c:
                storemesh(layers['Sea'],c['p'],c['f'],True)
                im.spray(t,c['halo'],mat)
            im.glints(t,mat)
            im.flakes(t,mat,clay)
            crown(t,mat,im.dyn)
            for name in ('Films','Spray','Chips'):
                p,i=a.merged(name)
                storemesh(layers[name],p,i,name!='Chips')
            shape[fr]={key:[len(d.vertices),len(d.polygons),list(d.vertices[0].co)] for key,d in layers.items()}
            if fr%19==1 or fr==len(indices) or len(indices)<20:
                print(time.strftime('%H:%M:%S'),'ABC',fr,tag(shot,local),*[info[0] for info in shape[fr].values()],flush=True)
        except Exception as e:
            import traceback
            traceback.print_exc();errors.append(e)
    callback(scene)
    if errors:raise errors[0]
    bpy.app.handlers.frame_change_pre.append(callback)
    temp=filename.with_suffix('.part.abc')
    try:
        bpy.ops.wm.alembic_export(filepath=str(temp),start=1,end=len(indices),uvs=False,
            orcos=False,normals=False,vcolors=False,export_hair=False,export_particles=False,
            export_custom_properties=False,sh_open=0.,sh_close=0.,as_background_job=False)
    finally:
        bpy.app.handlers.frame_change_pre.remove(callback)
    if errors:raise errors[0]
    assert len(shape)==len(indices)
    s=init()
    bpy.ops.wm.alembic_import(filepath=str(temp),relative_path=False,set_frame_range=True,as_background_job=False)
    assert len(s.objects)==len(LAYER)
    print('Cache range',s.frame_start,s.frame_end)
    assert s.frame_start==1 and s.frame_end==len(indices)
    # Verify topology and coordinates through the actual Blender player.
    for j in (list(range(1,len(indices)+1)) if len(indices)<20 else [1,3,6,36,304,433,437,440,474,481,482,483,494,495,496,498,508,516,671,756,891,996,1032]+list(range(2,len(indices),27))):
        s.frame_set(j)
        dg=bpy.context.evaluated_depsgraph_get()
        for ob in s.objects:
            d=ob.evaluated_get(dg).data
            nv,nf,point=shape[j][ob.name]
            assert len(d.vertices)==nv and len(d.polygons)==nf,(j,ob.name,nv,nf,len(d.vertices),len(d.polygons))
            assert np.allclose(point,d.vertices[0].co[:],atol=1.e-6),(j,ob.name)
    print('Verified',len(indices),temp.stat().st_size,flush=True)
    init()
    os.replace(temp,filename)
    (CACHE/(filename.stem+'.json')).write_text(json.dumps(shape),encoding='utf-8')
if __name__=='__main__':
    test='--test' in sys.argv
    FILE.parent.mkdir(exist_ok=True)
    stage(SAMPLES if test else range(1,COUNT+1),CACHE/'sample.abc' if test else FILE)
