"""Frame consumer for the physical stage. Multilayer EXR in scene linear light."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import *
import time,json
import kiln,impact,bpy
from pace import temp,pace,cool_gate

def run(opts):
    name=opts['tag']
    path=TMP/'film'/name
    table=opts['frames']
    print('BEGIN',name,len(table),'shots',opts['width'],opts['samples'],flush=True)
    impact.setstudio(opts['width'],opts['samples'])
    scene=kiln.scene
    if opts.get('mode')=='master':
        scene.cycles.adaptive_min_samples=8
        scene.cycles.adaptive_threshold=.024
    scene.cycles.tile_size=2048 if opts.get('parts',False) else 960 if opts['width']>2700 else 1536
    scene.cycles.debug_use_compact_bvh=True
    if opts.get('cpu_denoise'):scene.cycles.denoising_use_gpu=False
    scene.view_layers[0].use_pass_z=False
    if opts.get('mode')=='master':
        # retain true motion sampling on the high-speed camera rise
        from mathutils import Vector,Quaternion
        for i in [11]:
            for n0 in range(-1,int(DUR[i])+1):
                u0=sat((n0+.5)/DUR[i])
                kiln.camera(*studio_cam(i,u0))
                frame0=int(CUT[i]+n0+1)
                for ob,prop in [(kiln.cam,'location'),(kiln.cam,'rotation_quaternion'),(kiln.focus,'location')]:
                    ob.keyframe_insert(data_path=prop,frame=frame0)
    for j,(s,n) in enumerate(table):
        u=(n+.5)/DUR[s]
        key=tag(s,n)
        stem=path/key
        if stem.with_suffix('.ok').exists() or stem.with_suffix('.ready').exists():continue
        c=time.time()
        cache=stem.with_suffix('.npz')
        while not cache.exists():
            if stem.with_suffix('.ok').exists() or stem.with_suffix('.ready').exists():break
            if (path/'halt').exists():return
            if time.time()-c>480:raise RuntimeError('No fluid cache '+key)
            time.sleep(.05)
        if stem.with_suffix('.ok').exists() or stem.with_suffix('.ready').exists():continue
        while len(list(path.glob('*.ready')))>=3:
            if (path/'halt').exists():return
            if time.time()-c>480:raise RuntimeError('No more consumer '+key)
            time.sleep(.125)
        if s!=11 and kiln.cam.animation_data:
            kiln.cam.animation_data_clear();kiln.focus.animation_data_clear()
        scene.render.use_motion_blur=(s==11 and opts['mode']=='master' and kiln.cam.animation_data is not None)
        if scene.render.use_motion_blur:scene.render.motion_blur_shutter=.334
        scene.frame_set(int(CUT[s]+n+1))
        t=timefield(s,u)
        kiln.camera(*studio_cam(s,u))
        impact.pose(t,cache)
        if opts.get('mode')=='master':
            scene.cycles.samples=opts.get('per_shot',{}).get(str(s),opts['samples'])
            scene.cycles.adaptive_min_samples=12 if s==15 else 8
            scene.cycles.adaptive_threshold=.019 if s==15 else .024
        if opts.get('save_first',False) and j==0:
            kiln.save(TMP/'dev'/f'{name}.blend')
        cool_gate(force=True)
        impact.capture(key,path,opts.get('parts',False))
        stem.with_suffix('.ready').touch()
        cache.unlink(missing_ok=True)
        # Mild idle period after heavy frames. Other workloads retain priority.
        if opts.get('mode')=='master':
            d=time.time()-c
            T=temp()
            wait=max(.24,min(4.0,d*(.039 if T<80 else .11 if T<82 else .24)))
            time.sleep(wait)
            pace(.01)
        if (path/'halt').exists():return
if __name__=='__main__':
    opts=json.loads(Path(sys.argv[-1]).read_text(encoding='utf8'))
    run(opts)
