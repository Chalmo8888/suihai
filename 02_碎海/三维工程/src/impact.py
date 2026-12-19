"""Cycles photography of the bowl, the leap and the impact."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import kiln as k
from timeline import hero,lenslet,glaze_drive
from beads import spray_lenses
from kiln import *
from pace import temp,pace
from lacery import crown
import json
def chipmat():
    m=Mat('露胎　｜　胎骨截面',(.64,.682,.678),.45)
    p=m.pos()
    grit=m.noise(p,416.,3,.611,.3)
    m.set('Base Color',m.mix((.382,.347,.302),(.86,.873,.837),grit))
    m.set('Normal',m.bump(grit,.003,.69))
    return m.done()
def shardset(glaze,clay):
    global db,sp,ci,impact,contact,fired
    db=dict(np.load(ART/'shards.npz'))
    db['timing']=np.load(ART/'seamtime.npy')
    ci=np.repeat(np.arange(len(db['count'])),db['count'])
    sp=db['p']-db['center'][ci]
    impact=float(db['impact']);contact=db['strike']
    v=db['p'];f=db['f']
    ob=mesh('一百一十三片　｜　冰裂',v,f,[glaze,clay],maps(db['uv'],db['timing']),True)
    ob.data.polygons.foreach_set('material_index',db['mat'].astype('i'))
    # split normals on unglazed sides
    ob.data.polygons.foreach_set('use_smooth',(db['mat']==0))
    fired=ob
def displace(t):
    s=(t-impact)/db['dt']
    i=min(len(db['motion'])-2,int(max(s,0)))
    f=sat(s-i)
    M=blend(db['motion'][i],db['motion'][i+1],f)
    p=np.einsum('nij,nj->ni',M[ci,:,:3],sp)+M[ci,:,3]
    fired.data.vertices.foreach_set('co',np.ascontiguousarray(p,dtype='f').ravel())
    fired.data.update()
def sphere_template(level=1):
    import bmesh
    bm=bmesh.new()
    bmesh.ops.create_icosphere(bm,subdivisions=level,radius=1.)
    bm.verts.index_update()
    v=np.array([p.co[:] for p in bm.verts],dtype='f')
    f=np.array([[p.index for p in face.verts] for face in bm.faces],dtype='i')
    bm.free()
    return v,f
def cluster(coords,faces,name,mat,smooth=True):
    n,m=coords.shape[:2]
    fg=(faces[None,:,:]+m*np.arange(n,dtype='i')[:,None,None]).reshape(-1,3)
    return mesh(name,coords.reshape(-1,3),fg,mat,smooth=smooth)
def spray(t,halo,mat):
    if not len(halo):return
    # Scaled by projected density. Real water lenses, including grazing reflections.
    rgba=halo[halo[:,3]>=.0031]
    for i,A in enumerate([rgba[(rgba[:,3]<.0053)],rgba[rgba[:,3]>=.0053]]):
        if len(A)==0:continue
        v,f=sphere_template(1+i)
        p=A[:,None,:3]+A[:,None,3:4]*v[None,:,:]*np.array([.947,.923,1.127])
        ob=cluster(p,f,'喷滴　｜　侧浪',mat)
        dyn.append(ob)
def flakes(t,glaze,clay):
    a=t-impact
    if a<=.0001:return
    rng=np.random.default_rng(7319)
    N=760
    init=rng.normal(0.,.072,(N,3))
    radius=np.clip(rng.lognormal(-4.5,.72,N),.002,.057)
    delay=rng.uniform(0,.008,N)+np.linalg.norm(init,axis=1)*.007
    tt=np.maximum(a-delay,0.)
    scale=radius*np.clip(tt/.0014,0.,1.)
    v,f=sphere_template(1)
    direction=normal(rng.normal(size=(N,3)))
    sp=rng.uniform(7.2,23.4,N)
    direction[:,2]=np.abs(direction[:,2])*.98+.021
    sp[::3]*=1.47
    initp=contact+init
    initp[:,2]=np.abs(initp[:,2])*.74
    pos=initp+direction*sp[:,None]*tt[:,None]
    pos[:,2]-=.5*gravity*tt*tt
    pos[:,2]=np.maximum(pos[:,2],scale*.57)
    angle=rng.uniform(-pi,pi,N)+tt*rng.uniform(-71,71,N)
    d=normal(rng.normal(size=(N,3)))
    q=v[None,:,:]*rng.uniform(.47,1.18,(N,len(v),1))
    q*=vc([1.,.7,.216])[None,None,:]*scale[:,None,None]
    v1=d[:,None,:];ang=angle[:,None,None]
    rot=q*np.cos(ang)+np.cross(v1,q)*np.sin(ang)+v1*(v1*q).sum(-1,keepdims=True)*(1-np.cos(ang))
    xyz=rot+pos[:,None,:]
    ob=cluster(xyz[tt>0],f,'细瓷屑',clay,False)
    dyn.append(ob)
def glints(t,mat):
    # Additional ballistic satellite spray shedding from the top edge of the rising sheet
    if t<-.041:return
    v,f=sphere_template(3 if t<.24 else 2)
    X,vs,r,f0=spray_lenses(t)
    target=lenslet(t)
    if t>.032:
        shapev,shapef=sphere_template(5 if .15<t<.22 else 3)
        ra=.0345*step(.032,.063,t)
        R=ry(.45+2.2*t)@rx(.279+6.82*t)
        th=shapev[:,2]
        a=np.arctan2(shapev[:,1],shapev[:,0])
        radius=ra*(1.+.034*np.sin(63.*t+3.*a)*(1.-th**2)+.052*np.cos(th*3.4-6.*t)+.124*th**2*np.cos(37.*t))
        ob=mesh('浮世　｜　一泓折光',(shapev*radius[:,None])@R.T+target,shapef,mat,smooth=True)
        if target[2]<.034:ob.hide_render=True
        dyn.append(ob)
    d=normal(vs)
    w=v[None,:,:]+d[:,None,:]*(v[None,:,:]*d[:,None,:]).sum(-1,keepdims=True)*.227
    pos=X[:,None,:]+w*r[:,None,None]
    if np.any(f0):
        ob=cluster(pos[f0],f,'水线　｜　飞沫',mat)
        dyn.append(ob)
def pose(t,cache):
    global dyn
    for ob in dyn:
        d=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
        if not d.users:bpy.data.meshes.remove(d)
    dyn=[]
    T,pos=rigid(min(t,impact))
    broken=(t>=impact+.00057)
    crack=glaze.node_tree.nodes['Fracture']
    crack.outputs[0].default_value,glaze.node_tree.nodes['SeamClock'].outputs[0].default_value=glaze_drive(t,impact)
    bowl.hide_render=broken;bowl.hide_viewport=broken
    fired.hide_render=not broken;fired.hide_viewport=not broken
    if not broken:
        setpose(bowl,T,pos)
    else:
        displace(t)
    group('06　流体和碎屑')
    with np.load(cache) as a:
        v=a['p'];f=a['f'];halo=a['halo'];pilot=a['boat']
    body=mesh('碗中海　｜　流体',v,f,liquid,smooth=True)
    dyn.append(body)
    spray(t,halo,liquid)
    glints(t,liquid)
    flakes(t,glaze,clay)
    crown(t,liquid,dyn)
    # During the fall, lose the boat inside the main current
    pilot=hero(t)
    alpha=step(.15,.328,t)
    shift=pilot[:3].copy()
    shift[2]-=alpha*.128+.0022
    setpose(boat,ry(-pilot[3]*.68)@rx(pilot[4]*.68)@rz(pilot[5]),shift,.1)
    boat.hide_render=(t>impact+.005)
    boat.hide_viewport=boat.hide_render
def setstudio(width,samples):
    global bowl,boat,liquid,clay,glaze,dyn,scene
    clean();scene=k.scene
    scene.render.resolution_x=width;scene.render.resolution_y=width//2
    scene.render.threads_mode='FIXED';scene.render.threads=8
    scene.cycles.samples=samples
    room()
    group('05　海碗')
    glaze=qinghua();clay=chipmat()
    bowl=lathed(glaze);liquid=water_mat();boat=paperboat()
    shardset(glaze,clay);dyn=[]
    img=scene.render.image_settings
    img.media_type='MULTI_LAYER_IMAGE';img.exr_codec='PIZ';img.color_depth='16'
    lay=scene.view_layers[0]
    lay.use_pass_z=True;lay.use_pass_mist=True
    scene.world.mist_settings.start=0.;scene.world.mist_settings.depth=20.;scene.world.mist_settings.falloff='LINEAR'
def shot(t,shot):
    if shot<=6:return compose2(t,shot)
    T,p=rigid(min(t,impact))
    if shot==7:
        camera((2.03,-5.57,4.87),(.10,.0,4.21),57,.85,p+T@vc((.07,-.62,.67)))
    if shot==8:
        C=p+T@vc([0.,0.,.547])
        camera(C+vc((1.74,-3.271,1.446)),C+vc((.51,0.,.356)),44,.927,C+vc((.52,-.213,.41)))
    if shot==9:
        camera((1.52,-4.955,.218),(1.041,0.,.832),44,.656,(.823,-.586,.487))
    if shot==10:
        camera((2.18,-5.22,.541),(1.20,0.,.78),42,.813,(.79,-.992,.463))
    if shot==11:
        camera((-.12,-4.96,.25),(1.381,0.,.632),39,.683,(.745,-.959,.427))
    if shot==12:
        camera((-.415,-2.628,.22),(.626,-.25,.458),47,1.16,(.49,-.734,.599))
    if shot==13:
        camera((3.591,-3.12,3.306),(1.21,0.,.564),40,.97,(1.22,-.399,.69),-.17)
    if shot==15:
        camera((.22,-5.32,.409),(1.094,0.,.847),38.2,.66,(.63,-.79,.709))
    if shot==16:
        camera((2.86,-3.744,1.235),(1.47,-.09,.686),34.9,.679,(1.09,-1.05,.776),-.055)
    if shot==17:
        camera((2.082,-1.97,.656),(.94,-.23,.569),72.,1.74,(.993,-.70,.414))
    if shot==18:
        camera((1.237,-2.251,.655),(.638,-.23,.649),78.,1.89,(.738,-.695,.622))
    if shot==19:
        camera((2.9,-4.96,1.863),(1.25,0.,.789),40,.645,(.827,-.725,.691))
    if shot==14:
        camera((2.513,-2.21,.339),(1.261,-.087,.584),56,1.21,(1.58,-.589,.563),.084)
def compose2(t,shot):
    k.waves=bowl;k.bowl=bowl;k.boat=boat;k.compose(t,shot)
def capture(name,dest=PRE,quadrants=False):
    c=time.time()
    outfile=dest/(name+'.exr')
    scene.render.filepath=str(outfile)
    bpy.context.view_layer.update()
    info=dict(camera=np.array(k.cam.matrix_world).tolist(),lens=k.cam.data.lens,focus=list(k.focus.location),aperture=k.cam.data.dof.aperture_fstop)
    (dest/(name+'.json')).write_text(json.dumps(info))
    r=scene.render
    if quadrants:
        # Four overlapping camera gates. 32 pixels of overscan for the denoiser
        # on both sides. Same absolute sensor coordinates and fixed seed.
        r.use_border=True;r.use_crop_to_border=True
        W=r.resolution_x;H=r.resolution_y
        # Keep Cycles data across gates of the same exposure, not across
        # topology changes in overlapping volumes of liquid and fine spray.
        fresh=(name.startswith(('P18_','P19_','P20_','P21_','P22_','R00','H00')))
        persistent=r.use_persistent_data
        for g in range(4):
            if fresh:r.use_persistent_data=persistent and g<3
            x0=max(0,(g%2)*int(W/2)-32);x1=min(W,(g%2+1)*int(W/2)+32)
            y0=max(0,(g//2)*int(H/2)-32);y1=min(H,(g//2+1)*int(H/2)+32)
            r.border_min_x=(x0+.05)/W;r.border_max_x=min(1.,(x1+.05)/W)
            r.border_min_y=(y0+.05)/H;r.border_max_y=min(1.,(y1+.05)/H)
            r.filepath=str(dest/(name+'_'+str(g)+'.exr'))
            from pace import cool_gate
            cool_gate(force=True,park=name.startswith('H00'))
            bpy.ops.render.render(write_still=True)
            cool_gate(park=name.startswith('H00'))
        r.use_persistent_data=persistent
        r.use_border=False
    else:
        bpy.ops.render.render(write_still=True)
    print('CAPTURE',name,round(time.time()-c,3),temp(),flush=True)
    pace()
def preview():
    a=argparse.ArgumentParser()
    a.add_argument('--width',type=int,default=1280)
    a.add_argument('--samples',type=int,default=12)
    a.add_argument('--pairs',nargs='+',default=['0:-.02','1:-.19','8:.138','9:.357','10:.381'])
    a.add_argument('--tag',default='Y')
    cfg=a.parse_args(sys.argv[sys.argv.index('--')+1:])
    setstudio(cfg.width,cfg.samples)
    for st in cfg.pairs:
        sid,t=st.split(':')
        t=float(t);sid=int(sid)
        shot(t,sid)
        pose(t,SIM/'checks'/f'F{round(t*10000):05d}.npz')
        capture(f'{cfg.tag}{sid:02d}_{round(t*10000):05d}')
if __name__=='__main__':preview()
