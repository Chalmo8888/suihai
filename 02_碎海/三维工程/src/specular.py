"""Photograph the defocused lower left patch at a high sampling rate.
The camera, geometry and lens are the same as the matching room exposure.
This is a local camera gate in the full-size sensor, before the optics pass.
"""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import *
from pace import cool_gate
folder=TMP/'film'/'Relay'
detail=folder/'detail'
xmin,xmax,ymin,ymax=672,1296,1440,1920
def capture(frames,spp=512,limited=False):
    target=folder/("diffuse" if limited else "detail")
    import kiln as k,impact,bpy
    records=json.loads((folder/'camera.json').read_text())
    target.mkdir(parents=True,exist_ok=True)
    impact.setstudio(3840,spp)
    sc=k.scene
    if limited:
        sc.cycles.sample_clamp_direct=2.85
        sc.cycles.sample_clamp_indirect=1.431
    sc.cycles.adaptive_min_samples=112
    sc.cycles.adaptive_threshold=.004
    sc.cycles.tile_size=2048
    sc.cycles.debug_use_compact_bvh=True
    sc.view_layers[0].use_pass_z=False
    sc.render.use_motion_blur=False
    r=sc.render
    r.use_border=True;r.use_crop_to_border=True
    r.use_persistent_data=False
    r.border_min_x=(xmin+.05)/3840;r.border_max_x=(xmax+.05)/3840
    r.border_min_y=(1920-ymax+.05)/1920;r.border_max_y=(1920-ymin+.05)/1920
    for n in frames:
        g=records[n];key=f'R{n:04d}'
        sc.frame_set(int(CUT[23]+n+1))
        k.cam.location=g['eye']
        k.cam.rotation_mode='QUATERNION'
        k.cam.rotation_quaternion=k.Matrix(g['rot']).to_quaternion()
        k.focus.location=g['focus']
        k.cam.data.lens=g['lens']
        k.cam.data.shift_y=0.
        k.cam.data.dof.aperture_fstop=g['ap']
        impact.pose(g['t'],folder/(key+'.npz'))
        r.filepath=str(target/(key+'.exr'))
        cool_gate(True,park=True)
        bpy.ops.render.render(write_still=True)
        cool_gate(True,park=True)
        print('Refined',n,'at',spp,flush=True)
if __name__=='__main__':
    args=sys.argv[sys.argv.index('--')+1:]
    capture([int(a) for a in args if a.isdigit()] or [1,4,5,6],384 if '--diffuse' in args else 512,'--diffuse' in args)

COUNT=9
def refine(im,n):
    """Compress only the high excess light in the out-of-focus background.
    Both exposures are Cycles renders of the same instant. The mist channel
    estimates the distance to the camera, and protects the in-focus glaze.
    """
    if not 0<=n<COUNT:return
    from lens import read
    frame=folder/'diffuse'/('R%04d.exr'%n)
    if not frame.exists():raise FileNotFoundError('Run Invoke-Kiln specular.py --diffuse 0 1 2 3 4 5 6 7 8')
    d,_=read(frame)
    roi=im[ymin:ymax,xmin:xmax]
    assert roi.shape==d.shape
    a=roi[:,:,:3].astype('f')
    b=d[:,:,:3].astype('f')
    z=d[:,:,3].astype('f')
    yy,xx=np.ogrid[ymin:ymax,xmin:xmax]
    def fade(a,b,f):
        x=np.clip((f-a)/(b-a),0.,1.)
        return x*x*(3.-2.*x)
    # Soft shoulders only on specular excess. Do not fade painted detail,
    # regular wall colour, the bright defocused window or the near field.
    gate=fade(774,932,xx)*fade(1240,1098,xx)*fade(1520,1664,yy)
    gate*=fade(.102,.151,z)*fade(-1.,1.,n)*fade(9.,6.,n)
    excess=a-b
    light=np.maximum(.0,excess@np.array([.36,.53,.11],dtype='f'))
    flare=1.-1./np.sqrt(1.+(light/.0275)**2)
    roi[:,:,:3]=(a-excess*(gate*flare)[:,:,None]).astype(roi.dtype)
