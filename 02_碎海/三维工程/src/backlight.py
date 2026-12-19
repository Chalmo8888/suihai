"""Extra Cycles exposure for the beginning of shot 23. See relay.py."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import *
from pace import temp,pace
import kiln as k,impact,bpy
import json,time,argparse
def photograph(args):
    folder=TMP/'film'/'Relay'
    records=json.loads((folder/'camera.json').read_text())
    dest=folder
    if args.test:
        dest=folder/'check'
        dest.mkdir(exist_ok=True)
    impact.setstudio(args.size,args.spp)
    sc=k.scene
    sc.cycles.adaptive_min_samples=min(8,args.spp)
    sc.cycles.adaptive_threshold=.024
    sc.cycles.tile_size=2048
    sc.cycles.debug_use_compact_bvh=True
    sc.view_layers[0].use_pass_z=False
    sc.render.use_motion_blur=False
    if args.cpu:
        sc.cycles.device='CPU'
        sc.cycles.denoising_use_gpu=False
        sc.render.threads=4
    start=time.monotonic()
    for n in (args.frames or range(len(records))):
        g=records[n]
        key=f'R{n:04d}'
        stem=dest/key
        if (dest/'hold').exists():return
        if not args.test and stem.with_suffix('.ready').exists():continue
        c=time.monotonic()
        sc.frame_set(int(CUT[23]+n+1))
        k.cam.location=g['eye']
        k.cam.rotation_mode='QUATERNION'
        k.cam.rotation_quaternion=k.Matrix(g['rot']).to_quaternion()
        k.focus.location=g['focus']
        k.cam.data.lens=g['lens']
        k.cam.data.shift_y=0.
        k.cam.data.dof.aperture_fstop=g['ap']
        impact.pose(g['t'],folder/(key+'.npz'))
        impact.capture(key,dest,True)
        meta=json.loads(stem.with_suffix('.json').read_text())
        assert np.max(np.abs(np.array(meta['camera'])[:3,:3]-np.array(g['rot'])))<1e-5
        assert all((dest/(key+f'_{i}.exr')).stat().st_size>16384 for i in range(4))
        stem.with_suffix('.ready').touch()
        T=temp()
        dt=time.monotonic()-c
        print(time.strftime('%H:%M:%S'),key,round(dt,2),'s',round(time.monotonic()-start,2),'total','T',T,flush=True)
        if not args.cpu:
            time.sleep(min(9.,dt*(.04 if T<82 else .112 if T<84 else .244 if T<86 else .59)))
            pace(.01)
    print('EXPOSED',time.monotonic()-start,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--size',type=int,default=3840)
    p.add_argument('--spp',type=int,default=33)
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--test',action='store_true')
    p.add_argument('frames',nargs='*',type=int)
    a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    assert (a.size==3840 and a.spp>=28) or a.test
    photograph(a)
