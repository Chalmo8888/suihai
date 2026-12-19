"""Matched travelling stage in the last seconds of the storm."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import *
from pace import temp,cool_gate
import kiln as k,impact,bpy
import json,time,argparse
def photograph(args):
    folder=TMP/'film'/'Harbour'
    records=json.loads((folder/'camera.json').read_text())
    dest=folder/'check' if args.test else folder
    dest.mkdir(exist_ok=True)
    impact.setstudio(args.size,args.spp)
    sc=k.scene
    sc.cycles.adaptive_min_samples=min(8,args.spp)
    sc.cycles.adaptive_threshold=.024
    sc.cycles.tile_size=2048
    sc.cycles.debug_use_compact_bvh=True
    sc.view_layers[0].use_pass_z=False
    sc.render.use_motion_blur=True
    sc.render.motion_blur_shutter=.334
    cache={a['n']:a for a in records}
    for g in records:
        k.cam.location=g['eye']
        k.cam.rotation_mode='QUATERNION'
        k.cam.rotation_quaternion=k.Matrix(g['rot']).to_quaternion()
        k.focus.location=g['focus']
        for ob,prop in [(k.cam,'location'),(k.cam,'rotation_quaternion'),(k.focus,'location')]:
            ob.keyframe_insert(data_path=prop,frame=int(CUT[10]+g['n']+1))
    start=time.monotonic()
    for n in (args.frames or [a['n'] for a in records[1:-2]]):
        g=cache[n]
        key=f'H{n:04d}'
        stem=dest/key
        if (dest/'hold').exists():return
        if stem.with_suffix('.ready').exists():continue
        c=time.monotonic()
        sc.frame_set(int(CUT[10]+n+1))
        k.cam.data.lens=g['lens']
        k.cam.data.shift_y=0.
        k.cam.data.dof.aperture_fstop=g['ap']
        impact.pose(g['t'],folder/(key+'.npz'))
        cool_gate(force=True,park=True)
        impact.capture(key,dest,True)
        meta=json.loads(stem.with_suffix('.json').read_text())
        assert np.max(np.abs(np.array(meta['camera'])[:3,:3]-np.array(g['rot'])))<1e-5
        assert np.max(np.abs(np.array(meta['camera'])[:3,3]-np.array(g['eye'])))<1e-6
        assert all((dest/(key+f'_{i}.exr')).stat().st_size>16384 for i in range(4))
        stem.with_suffix('.ready').touch()
        T=temp()
        dt=time.monotonic()-c
        print(time.strftime('%H:%M:%S'),key,round(dt,2),'s',round(time.monotonic()-start,2),'total','T',T,flush=True)
        time.sleep(min(8.,dt*(.045 if T<80 else .135 if T<83 else .3 if T<86 else .63)))
        cool_gate(force=True,park=True)
    print('EXPOSED',time.monotonic()-start,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--size',type=int,default=3840)
    p.add_argument('--spp',type=int,default=32)
    p.add_argument('--test',action='store_true')
    p.add_argument('frames',nargs='*',type=int)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert (a.size==3840 and a.spp>=28) or a.test
    photograph(a)
