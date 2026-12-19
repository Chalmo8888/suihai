"""Convert the ocean shoot's pinhole cameras and the 3D FFT surface into
native animation curves and point cache data for Blender. No frame images.
"""
from timeline import *
import struct,time,argparse
from take import take,droplet
from lagoon import camera
from brine import Sea,Band
from negative_space import negatives
from vessel import boatmesh
from claypack import CACHE
ARCH=DCC/'缓存'
N=181
DAY='群山'
NIGHT='风暴'
def keys_for(shot,j,ocean):
    state=take(shot,(j+.5)/DUR[shot])
    state.place(ocean)
    axes,_=camera(state.eye,state.target,state.lens/18.,state.roll)
    return state,dict(shot=shot,n=j,eye=state.eye,axis=axes,lens=state.lens,focus=state.focus,ap=state.ap,
           loc=state.pos,rot=state.rot,length=state.L,show=state.showBoat,tm=state.tm,
           sun=state.sun,ev=state.ev,fill=state.light,flash=state.burst,az=state.wallAz,wall=state.wall,
           column=state.flurries,rise=state.curtain,dew=droplet(state.slider),slider=state.slider)
def follow(q):
    # Express the room crane in the sea boat's moving coordinates.
    # Everything outside the staged transition stays exactly as recorded.
    import harbour
    from harbour import FIRST,END
    projected=[]
    hull=np.vstack([v for v,s,k in foldpattern()])
    for j in np.flatnonzero((q['shot']==10)&(q['n']>=FIRST)):
        n=int(q['n'][j])
        g=harbour.capture(n)
        t,C,Q=harbour.pose(n)
        W=vc(g['rot'])
        D=q['length'][j]/.1
        bound=q['rot'][j]@Q.T
        eye=q['loc'][j]+bound@(vc(g['eye'])-C)*D
        axis=bound@W
        if n<=harbour.CLEAR:
            assert np.linalg.norm(eye-q['eye'][j])<2.e-5
            assert np.max(abs(axis-q['axis'][j]))<2.e-5
        q['eye'][j]=eye
        q['axis'][j]=axis
        q['lens'][j]=g['lens']
        q['ap'][j]=g['lens']*.0005*D/g['ap']
        q['focus'][j]=np.linalg.norm(vc(g['focus'])-vc(g['eye']))*D
        a=(hull@q['rot'][j].T*q['length'][j]+q['loc'][j]-q['eye'][j])@q['axis'][j]
        b=(C+.1*hull@Q.T-g['eye'])@g['rot']
        delta=np.max(abs(harbour.screen(a)-harbour.screen(b)))*g['lens']
        projected.append(delta)
    assert len(projected)==END-FIRST
    print('Cross-stage camera',len(projected),'frames, maximum screen-space difference',max(projected),'px')
    assert max(projected)<.005
    return q
def stage_retake():
    target=CACHE/(NIGHT+'海面.npz')
    saved=TMP/'film'/'Harbour'/'sea-before.npz'
    if not saved.exists():os.link(target,saved)
    with np.load(saved) as data:q=follow(dict(data))
    path=target.with_suffix('.retake.npz')
    np.savez(path,**q)
    os.replace(path,target)
def turn_retake():
    target=CACHE/(DAY+'海面.npz')
    saved=TMP/'dev'/'transom'/'archipelago-before.npz'
    saved.parent.mkdir(parents=True,exist_ok=True)
    if not saved.exists():os.link(target,saved)
    with np.load(saved) as store:q=dict(store)
    ocean=Sea()
    ns=np.flatnonzero(q['shot']==23)
    changes=[]
    for j in ns:
        n=int(q['n'][j])
        state,row=keys_for(23,n,ocean)
        assert np.linalg.norm(row['eye']-q['eye'][j])<1.e-6
        delta=np.linalg.norm(row['axis']-q['axis'][j])
        if delta>1.e-7:changes.append(n)
        q['axis'][j]=row['axis']
    print('Emergence camera',changes,flush=True)
    assert changes and min(changes)>=94 and max(changes)==119
    path=target.with_suffix('.retake.npz')
    np.savez(path,**q)
    os.replace(path,target)
def UV():
    # Nonlinear spacing leaves a dense mesh under the ship and a smooth
    # transition to the far field, with no object-space boundary in view.
    u=np.linspace(-1.,1.,N)
    w=7.08*u+14.63*u**3+46.7*u**9+375.*u**29
    x,y=np.meshgrid(w,w)
    return np.column_stack([x.ravel(),y.ravel()])
def creation(name):
    isday=name==DAY
    ids=list(range(23,32)) if isday else list(range(11))
    total=int(sum(DUR[i] for i in ids))
    path=ARCH/(name+'海面.pc2')
    buf=path.with_suffix('.part')
    sea=Sea()
    sea.bands.append(Band(1,512))
    sea.ts.append(None);sea.cp.append(None)
    plane=UV();d=np.linalg.norm(plane,axis=1)
    degree=np.clip((41.-d)/33.,0.,1.)[:,None]
    degree*=degree*(3.-2.*degree)
    offshore=np.clip((9.05-d)/3.71,0.,1.)[:,None]
    offshore*=offshore*(3.-2.*offshore)
    rows=[]
    clock=time.monotonic()
    with buf.open('wb') as f:
        f.write(struct.pack('<12sii ffi',b'POINTCACHE2\0',1,N*N,1.,1.,total))
        for s in ids:
            print('Cache',s,name,SHOT[s][0],len(rows),round(time.monotonic()-clock,2),flush=True)
            for j in range(DUR[s]):
                st,row=keys_for(s,j,sea)
                rows.append(row)
                uv=plane+st.pos[None,:2]
                if s==23:xyz=np.column_stack([uv,np.full(len(plane),-4.)])
                else:
                    # The first two bands and eight travelling swells are
                    # identical to the one used for the floating camera.
                    disp=sea.displacement(uv,maxbands=1)*degree
                    disp+=sea.bands[1].sample(uv,sea.cp[1])*sea.ag[1]*vc([1.08,1.08,1.])*offshore
                    xyz=disp.copy()
                    xyz[:,:2]+=uv
                    if isday and st.showBoat:
                        from wakefield import editor_heights
                        xyz[:,2]+=editor_heights(xyz[:,:2],st,j)
                f.write(np.ascontiguousarray(xyz,dtype='<f4').tobytes())
    assert buf.stat().st_size==32+N*N*12*total
    os.replace(buf,path)
    info={k:np.asarray([x[k] for x in rows]) for k in rows[0]}
    assert all(np.isfinite(a).all() for a in info.values())
    if not isday:follow(info)
    np.savez(CACHE/(name+'海面.npz'),**info)
    print('Ready',name,len(rows),path.stat().st_size,round(time.monotonic()-clock,2))
def main():
    for folder in (ARCH,CACHE):folder.mkdir(exist_ok=True)
    args=argparse.ArgumentParser()
    args.add_argument('stage',nargs='*',type=int)
    args.add_argument('--retake',action='store_true')
    args.add_argument('--turn',action='store_true')
    a=args.parse_args()
    if a.retake:return stage_retake()
    if a.turn:return turn_retake()
    v,f,_=boatmesh()
    np.savez(CACHE/'纸船.npz',p=v,f=f)
    from undertow import build
    p,f=build()
    from relay import remap
    matrices=np.array([remap(n) for n in range(DUR[23])])
    np.savez(CACHE/'松枝.npz',v=p,f=f.reshape(-1,3),motion=matrices)
    for index in a.stage or (0,1):creation((NIGHT,DAY)[index])
if __name__=='__main__':main()
