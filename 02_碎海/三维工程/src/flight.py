"""One-to-one Alembic exchange of the crest beneath the boat in shots 09/10."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fontis import init,storemesh
from claypack import *
import bpy
ABC=DCC/'缓存'/'悬浪.abc'
START=int(CUT[9]+1)
LAST=int(CUT[10]+68)
def export():
    scene=init()
    scene.frame_start=START;scene.frame_end=LAST
    scene.frame_set(START)
    d=bpy.data.meshes.new('CrownShape')
    obj=bpy.data.objects.new('Crown',d)
    scene.collection.objects.link(obj)
    m=obj.modifiers.new('Drive','DISPLACE');m.strength=0.
    for t in (START,LAST):m.keyframe_insert('strength',frame=t)
    errors=[];counts={}
    def refresh(s,*_):
        j=s.frame_current
        shot=9 if j<=int(CUT[10]) else 10
        f=j-CUT[shot]-1
        try:
            path=SIM/'fountain'/f'l{shot:02d}_{f:04d}.npz'
            with np.load(path) as a:
                storemesh(d,a['p'][:,:3],a['f'],True)
            counts[j]=(len(d.vertices),len(d.polygons))
            if j%20==0:print('Crown',j,counts[j],flush=True)
        except Exception as e:errors.append(e)
    refresh(scene)
    ab=ABC.with_suffix('.part.abc')
    bpy.app.handlers.frame_change_pre.append(refresh)
    try:
        bpy.ops.wm.alembic_export(filepath=str(ab),start=START,end=LAST,uvs=False,normals=False,orcos=False,
                                    export_hair=False,export_particles=False,sh_open=0.,sh_close=0.,as_background_job=False)
    finally:
        bpy.app.handlers.frame_change_pre.remove(refresh)
    if errors:raise errors[0]
    assert len(counts)==LAST-START+1
    s=init()
    bpy.ops.wm.alembic_import(filepath=str(ab),relative_path=False,set_frame_range=True,as_background_job=False)
    assert (s.frame_start,s.frame_end)==(START,LAST),(s.frame_start,s.frame_end)
    ob=s.objects['Crown']
    for j in range(START,LAST+1,8):
        s.frame_set(j)
        d=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        assert (len(d.vertices),len(d.polygons))==counts[j]
    init()
    os.replace(ab,ABC)
    print('Crest OK',ABC,ABC.stat().st_size)
if __name__=='__main__':export()
