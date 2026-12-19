"""Re-open the two sea sets; check camera and visible mesh motion against
source transforms in the renderer, including samples near editorial cuts.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from deck import *
def check(day):
    name=DAY if day else NIGHT
    with np.load(CACHE/(name+'海面.npz')) as a:q=dict(a)
    path=DCC/('海上　'+name+'.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
    bpy.context.preferences.filepaths.temporary_directory=str(TMP/'temp')
    s=bpy.context.scene
    n=len(q['n'])
    assert s.frame_start==1 and s.frame_end==n
    assert len(s.timeline_markers)==(9 if day else 11)
    assert s.camera
    imgs=[img for img in bpy.data.images if img.source=='FILE' and img.filepath]
    assert all(img.packed_file for img in imgs)
    print('Embedded textures',len(imgs),'scene objects',len(s.objects))
    body=s.objects['船身　｜　两舷'];origin=s.objects['船心　｜　浮力与惯性']
    ids=np.empty(len(body.data.polygons),dtype='i');body.data.polygons.foreach_get('material_index',ids)
    assert ids.max()>0 and ids.min()==0
    assert len(body.data.uv_layers)==2
    surface=s.objects['潮面　｜　涌浪与风浪']
    filename=surface.modifiers[0].filepath
    assert filename.startswith('//')
    water=Path(bpy.path.abspath(filename))
    assert water.exists()
    pc2=np.memmap(water,dtype='<f4',mode='r',offset=32,shape=(n,N*N,3))
    if day:
        vol=s.objects['入水　｜　墨云']
        assert vol.data.is_sequence and vol.data.filepath.startswith('//')
        assert vol.data.frame_duration==86 and vol.data.sequence_mode=='EXTEND'
        assert Path(bpy.path.abspath(vol.data.filepath)).is_file()
        mountains=s.objects['青花　｜　瓷岛']
        assert len(mountains.data.shape_keys.key_blocks)==5
        total=sum(len(o.data.vertices) for o in bpy.data.collections['05　山外山　｜　岛、釉与松'].objects)
        print('Land vertices',total)
        assert total>3500000
    else:
        c=list(bpy.data.cache_files)
        assert len(c)==1 and all(v.filepath.startswith('//') and Path(bpy.path.abspath(v.filepath)).is_file() for v in c)
        jet=s.objects['浪冠　｜　破水']
    subset=set(np.flatnonzero(q['n']==0).tolist())|{n-1,40,48,76,177,632,955,1021}
    if not day:subset.update(range(n-40,n))
    else:subset.update([94,96,100,109,114,119,121,141])
    for i in sorted(subset):
        s.frame_set(i+1)
        shot=q['shot'][i]
        assert np.allclose(q['eye'][i],s.camera.location[:],atol=2.e-5)
        assert np.allclose(q['axis'][i],np.array(s.camera.matrix_world)[:3,:3],atol=2.e-5)
        assert abs(s.camera.data.lens-q['lens'][i])<.0001
        assert np.allclose(origin.location[:],q['loc'][i],atol=1.e-5)
        assert np.allclose(np.array(origin.matrix_world)[:3,:3],q['length'][i]*q['rot'][i],atol=1.e-5)
        assert body.hide_render==(q['show'][i]==0)
        deps=bpy.context.evaluated_depsgraph_get()
        if shot>23 or not day:
            ocean=surface.evaluated_get(deps).data
            assert len(ocean.vertices)==N*N
            for j in [0,211,N*N//2,N*N-1]:
                d=float(np.max(np.abs(np.array(ocean.vertices[j].co[:])-pc2[i,j])))
                assert d<.0001,(i,j,d,pc2[i,j],ocean.vertices[j].co[:])
        if day:
            assert bool(mountains.hide_render)==(shot<24 or shot>=30)
            assert bool(vol.hide_render)==(shot!=23)
            if shot==23:
                item=vol.evaluated_get(deps).data
                item.grids.load()
                print('OpenVDB',i+1,item.grids.frame,item.grids.frame_filepath,list(item.grids.keys()),item.grids.error_message)
                # The camera clears the simulated pigment before its final 34 water frames.
                expected=min(int(i)+1,86)
                assert 'density' in item.grids and item.grids.frame==expected
                assert Path(item.grids.frame_filepath).name==f'pigment_{expected:04d}.vdb'
        else:
            assert jet.hide_render==(i+1<flight.START or i+1>flight.LAST)
            if not jet.hide_render:
                vtx=jet.evaluated_get(deps).data.vertices
                with np.load(SIM/'fountain'/f'l{shot:02d}_{q["n"][i]:04d}.npz') as cache:
                    assert len(vtx)==len(cache['p'])
                    assert np.allclose(vtx[0].co[:],cache['p'][0,:3],atol=.0001)
    print('Clean reopen OK',path.name,n,'frames')
if __name__=='__main__':check(int(sys.argv[-1]))
