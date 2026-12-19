"""Open the delivered blend from disk and compare evaluated transforms,
shapes, materials and shot boundaries with the renderer's motion record."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from falling import *
def verify(test):
    path=CACHE/'rig.blend' if test else DCC/NAME
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    s=bpy.context.scene
    print(s.name,s.frame_start,s.frame_end,len(s.objects),len(s.timeline_markers))
    assert (s.frame_start,s.frame_end)==(1,COUNT) and len(s.timeline_markers)==12
    print('Caches',[(c.name,c.filepath) for c in bpy.data.cache_files])
    assert all(Path(bpy.path.abspath(c.filepath)).exists() for c in bpy.data.cache_files)
    maps=[q for q in bpy.data.images if q.source=='FILE' and q.filepath]
    assert len(maps)>=9 and all(x.packed_file for x in maps)
    print('Embedded textures',len(maps))
    shapes=json.loads((CACHE/('sample.json' if test else FILE.stem+'.json')).read_text(encoding='utf-8'))
    chips=[s.objects.get('瓷片　%03d'%i+('　松枝' if i==0 else '')) for i in range(113)]
    assert all(chips)
    bowl=s.objects['大海碗　｜　整器'];boat=s.objects['小舟　｜　远景']
    w=bowl.data.materials[0].node_tree.nodes['Fracture'].outputs[0]
    clock=bowl.data.materials[0].node_tree.nodes['SeamClock'].outputs[0]
    assert all('SeamTiming' in ob.data.uv_layers for ob in chips)
    impact=float(TP[7])
    drift=[]
    for f in sorted(set([1,4,9,146,194,335,423,433,437,440,474,481,482,483,494,495,496,508,514,516,612,613,631,650,654,655,656,689,701,711,712,715,716,717,718,723,729,738,765,811,893,969,1032]+[m.frame for m in s.timeline_markers])):
        shot,n,t=film_index(f)
        s.frame_set(f)
        deps=bpy.context.evaluated_depsgraph_get()
        if not test or f<=9:
            for key,label in fontis.LAYER.items():
                ob=s.objects[label]
                mesh=ob.evaluated_get(deps).data
                nv,nf,point=shapes[str(f)][key]
                if key=='Films':
                    assert len(mesh.polygons)>=nf
                else:
                    assert len(mesh.vertices)==nv and len(mesh.polygons)==nf,(f,key,nv,nf,len(mesh.vertices),len(mesh.polygons))
                    assert np.allclose(point,mesh.vertices[0].co[:],atol=2.e-5)
        assert bowl.hide_render==(f>=655)
        assert boat.hide_render==(f>=712)
        assert all(ob.hide_render==(f<655) for ob in chips)
        tip,age=glaze_drive(t,impact)
        assert abs(w.default_value-tip)<2.e-5 and abs(clock.default_value-age)<.0001
        if f>=655:
            for i in range(113):
                M,B,C=shard(t,i)
                T=np.array(chips[i].matrix_world)[:3]
                e=float(np.max(np.abs(T[:,3]-B)));wobble=float(np.linalg.norm(T[:,:3]-M))
                drift.append([e,wobble])
                assert e<.0001 and wobble<.0075,(f,i,e,wobble)
        else:
            M,P=rigid(min(t,impact))
            assert np.allclose(bowl.location[:],P,atol=.0005)
            assert np.allclose(np.array(bowl.matrix_world)[:3,:3],M,atol=.0005)
        cam=studio_cam(shot,(n+.5)/DUR[shot])
        assert np.allclose(s.camera.location[:],cam[0],atol=1.e-5)
        assert abs(s.camera.data.lens-cam[2])<1.e-4
        assert np.allclose(s.camera.data.dof.focus_object.location[:],cam[4],atol=.00001)
    print('Rigid errors max',np.max(drift,axis=0))
    print('Clean reopen: OK')
if __name__=='__main__':verify('--test' in sys.argv)
