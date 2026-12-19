"""Native editable keyframes and material layout for Blender 5.2."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from world import *
import kiln as k, bpy
from mathutils import Matrix,Quaternion,Vector
def keys(obj,prop,frames,values,hold=False):
    track=obj.animation_data_create()
    if track.action is None:track.action=bpy.data.actions.new(obj.name+'　动作')
    mode='CONSTANT' if hold else 'LINEAR'
    for i,v in enumerate(np.asarray(values,dtype='f').reshape(len(frames),-1).T):
        f=track.action.fcurve_ensure_for_datablock(obj,prop,index=i)
        pts=f.keyframe_points
        pts.add(len(frames))
        pts.foreach_set('co',np.stack([frames,v],1).astype('f').ravel())
        for pt in pts:pt.interpolation=mode
        f.update()
def quats(mats):
    out=[]
    for m in mats:
        r=Matrix(m.tolist()).to_quaternion()
        if out:r.make_compatible(out[-1])
        out.append(r)
    return out
def move(o,frames,rot,loc):
    o.rotation_mode='QUATERNION'
    keys(o,'location',frames,loc)
    keys(o,'rotation_quaternion',frames,quats(rot))
def show(o,frms,visible):
    for which in ('hide_viewport','hide_render'):
        keys(o,which,frms,[1-int(q) for q in visible],True)
def layout(m):
    # Align each node with its last downstream consumer, keeping BSDF
    # closures legible and a clear starting point for every texture lookup.
    if not m.use_nodes or not m.node_tree:return
    tree=m.node_tree
    rank={}
    def fill(n,col):
        if rank.get(n,-1)>=col:return
        rank[n]=col
        for p in n.inputs:
            for l in p.links:fill(l.from_node,col+1)
    for n in tree.nodes:
        if n.bl_idname in ['ShaderNodeOutputMaterial','ShaderNodeOutputWorld']:fill(n,0)
    if not rank:return
    layers={i:[] for i in range(max(rank.values())+1)}
    for n,d in rank.items():layers[d].append(n)
    for col,nodes in layers.items():
        sep=[]
        for n in nodes:
            h={'ShaderNodeTexImage':365.,'ShaderNodeBsdfPrincipled':754.,'ShaderNodeValToRGB':318.,
               'ShaderNodeMixRGB':245.,'ShaderNodeMath':192.,'ShaderNodeTexNoise':468.,
               'ShaderNodeUVMap':144.,'ShaderNodeTexCoord':336.,'ShaderNodeVectorMath':246.}
            sep.append(h.get(n.bl_idname,max(148.,81.+max(1,sum(not p.is_unavailable for p in n.inputs)+len(n.outputs))*28.)))
        y=sum(sep)*.5
        for n,dx in zip(nodes,sep):
            n.select=False
            n.location.x=450.-col*317.
            n.location.y=y
            y-=dx+47.
            if n.bl_idname=='ShaderNodeTexImage' and n.image:
                n.label=n.image.name.split('.')[0]
                if n.image.name.startswith('qinghua') or 'Diffuse' in n.image.name:
                    tree.nodes.active=n
def configure(scene,guide,frame,workspace='碎海　场景',view='MATERIAL',bake=True):
    scene.frame_set(frame)
    scene.render.filepath='//../工作区/交互渲染/'+workspace+'-'
    bpy.context.preferences.filepaths.save_version=0
    for m in bpy.data.materials:layout(m)
    layout(scene.world)
    if bake:
        for image in bpy.data.images:
            if image.source=='FILE' and image.filepath and not image.packed_file:
                f=Path(bpy.path.abspath(image.filepath))
                if f.is_file() and f.is_relative_to(DCC):
                    image.pack()
                    image.filepath='//'+f.relative_to(DCC).as_posix()
    doc=bpy.data.texts.new('00　使用说明')
    doc.write(guide)
    bpy.context.window.workspace.name=workspace
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active
            v.region_3d.view_perspective='CAMERA'
            v.region_3d.view_camera_zoom=12.
            v.region_3d.view_distance=6.1
            v.shading.type='SOLID'
            v.shading.light='STUDIO'
            v.shading.color_type=view
            v.shading.show_cavity=True
            v.shading.cavity_type='WORLD'
            v.shading.cavity_ridge_factor=.82
            v.shading.cavity_valley_factor=1.16
            v.shading.show_specular_highlight=True
            v.overlay.show_overlays=False
            v.show_region_ui=False
            v.clip_start=.002
            v.clip_end=5000.
        elif area.type=='TEXT_EDITOR':area.spaces.active.text=doc
    for ob in bpy.context.selected_objects:ob.select_set(False)
    bpy.context.view_layer.objects.active=scene.camera
    if scene.camera:scene.camera.select_set(True)
    bpy.context.view_layer.update()
def store(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    print('Saving',path,flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
    print('Saved',len(bpy.data.objects),'objects,',len(bpy.data.actions),'actions,',path.stat().st_size,'bytes',flush=True)
