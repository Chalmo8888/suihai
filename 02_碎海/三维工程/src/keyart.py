"""Still camera on the same set at the instants of fracture.
This does not resize or re-light an existing movie frame. It photographs
the actual ceramic, droplets and water, using an offset optical axis.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import *
import argparse,time
from pace import cool_gate
BASE=TMP/'film'/'Edition'
# Normalized to the bowl outer radius in world.py.
VIEW=[
 ((1.321,-5.409,.553),(.565,.0,.795),37.64,.745,-.025),
 ((2.693,-4.877,.491),(.614,.0,.743),35.92,.899,-.039),
 ((.067,-5.02,.411),(.506,.0,.763),34.6,.812,.011),
 ((2.003,-4.952,1.486),(.577,.037,.762),36.86,.931,.037)]
# Between the two wide lenses. During these instants the film is with
# the macro camera, travelling alongside a breaking sheet of water.
TIMES=[.36041,.36763,.37451]
ANGLE=[
 ((.714,-5.632,.437),(.533,.023,.836),37.17,.716,-.013),
 ((.281,-5.366,.367),(.559,.012,.821),35.87,.71,.003),
 ((1.461,-5.393,.414),(.566,.017,.857),35.73,.716,-.018),
 ((2.244,-5.241,.401),(.612,.0,.857),35.33,.747,-.03)]
def refinements():
    ps=[(TIME,VIEW[k],j*4+k) for j,TIME in enumerate(TIMES) for k in range(4)]
    for i,ts in enumerate((.36317,.36993)):
        for j,pose in enumerate(ANGLE):
            ps.append((ts,pose,12+i*4+j))
    return ps
def indices(args):
    return [a for a in refinements() if (a[2]==args.pick if args.pick is not None else a[2]>=12 if args.fine else a[2]<12)]
def prepare(args):
    from wet import build
    BASE.mkdir(parents=True,exist_ok=True)
    for ts,view,j in indices(args):
        cache=BASE/f'set{j//4}.npz'
        if not cache.exists():build(ts,cache,1.045)
def photo(args):
    import kiln as k,impact,bpy
    p=args.pick
    impact.setstudio(3840 if p is not None else 1088,60 if p is not None else 12)
    sc=k.scene
    sc.cycles.adaptive_min_samples=14 if p is not None else 7
    sc.cycles.adaptive_threshold=.017 if p is not None else .041
    sc.cycles.tile_size=2048
    sc.cycles.debug_use_compact_bvh=True
    sc.view_layers[0].use_pass_z=False
    sc.render.use_motion_blur=False
    # The sky-facing ridges catch a streak of the late light. Keep the
    # background quiet in the area where the title will be printed.
    bpy.data.lights['晨线'].energy=156.
    bpy.data.lights['天光暗沿'].energy=431.
    bpy.data.lights['一线琥珀'].energy=279.
    import itertools
    for i,values in itertools.groupby(indices(args),key=lambda x:x[2]//4):
        part=list(values)
        impact.pose(part[0][0],BASE/f'set{i}.npz')
        for t,(P,T,l,a,r),n in part:
            k.camera(P,T,l,a,(1.188,-.529,.796),r)
            key=('XL' if p is not None else 'look')+str(n).zfill(2)
            cool_gate(True,park=True)
            impact.capture(key,BASE,p is not None)
            print('Camera',n,'at',t,flush=True)
            time.sleep(.71)
            cool_gate(True,park=True)
def develop(args):
    from front import Desk
    from desk import join
    from lens import Post,read,bgr8
    from finish import rgb48
    import cv2
    p=args.pick
    width=3840 if p is not None else 1088
    r=Desk((width,width//2))
    post=Post(r.size,r.ctx)
    try:
        for t,view,n in indices(args):
            cool_gate(True,park=True)
            im,mat=join(BASE/f'XL{p:02d}',width) if p is not None else read(BASE/f'look{n:02d}.exr')
            post.studio(im,mat,time=((CUT[20]+24)/FPS-48.)*.499)
            # A clean, fine-grain exposure.
            rgb=post.curve(frame=22.,grain=.54,ev=.031)
            if p is not None and args.publish:
                writecv(ROOT/'剧照'/'封面　瓷月.png',rgb48(rgb)[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
            for style in args.style:
                out=r.cover(rgb,style)
                if p is not None and args.publish:
                    assert len(args.style)==1
                    title=ROOT/'成片'/'碎海　封面.jpg'
                    writecv(ROOT/'剧照'/'碎海　封面.png',rgb48(out)[:,:,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
                else:title=PRE/f"Edition_{'XL' if p is not None else 'S'}{n:02d}_{style}.jpg"
                writecv(title,bgr8(out),[cv2.IMWRITE_JPEG_QUALITY,98,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
                print('Title',title,flush=True)
    finally:r.ctx.release()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('task',choices=['prepare','photo','develop'])
    p.add_argument('--pick',type=int)
    p.add_argument('--style',type=int,nargs='+',default=[9])
    p.add_argument('--publish',action='store_true')
    p.add_argument('--fine',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    if args.publish:assert args.pick is not None
    {'prepare':prepare,'photo':photo,'develop':develop}[args.task](args)
