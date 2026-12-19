"""Portable VSE edit with native movie strips and three 24-bit WAV tracks."""
from pathlib import Path
import sys,bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
from timeline import *
from brush import LEAD
from cutkeys import store
FILES=[(ROOT/'镜头'/'序　海.mov','序　海',LEAD)]
for j,(name,_,_) in enumerate(SHOT):FILES.append((ROOT/'镜头'/('P%02d.mov'%j),'%02d　%s'%(j,name),int(DUR[j])))
TRACKS=[(ROOT/'原声'/'分轨'/'音乐.wav','音乐',1,5),(ROOT/'原声'/'分轨'/'音效.wav','音效',2,3),(ROOT/'原声'/'碎海　终混.wav','立体声终混',3,4)]
DEST=DCC/'碎海　剪辑.blend'
NOTE="""《碎海》　剪辑台
每秒 24 帧，画面 3840 × 1920，画幅 2∶1。
全长 3804 帧，2 分 38 秒 12 帧。00:00:00:00 对应时间线第 1 帧。
上方是无声画面，每一段对应一条 10 位 ProRes 422 HQ 素材。
下方是 48 千赫兹、24 位的立体声终混及两路分轨。
默认使用终混。分调配乐或音效时请先将通道 3 静音，再打开通道 1 与 2。
两路分轨已含母线处理，以原电平相加时与终混采样一致。
外景、室内场景和剪辑工程分别独立。预览使用原片，请保留相邻的「镜头」和「原声」文件夹。
片头和片尾书法已经合成进画面。调整笔画节奏时请使用同一目录下 src 内的书写与光效脚本。
"""
def destination(test=False):return (DCC/'剪辑　校样.blend') if test else DEST
def settings():
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.temporary_directory=str(TMP/'temp')
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
def rel(p):return '//../'+p.relative_to(ROOT).as_posix()
def create(test=False):
    bpy.ops.wm.read_factory_settings(use_empty=True);settings()
    v=bpy.context.scene;v.name='碎海　｜　剪辑'
    n=LEAD+int(CUT[-1])
    r=v.render
    r.resolution_x=3840;r.resolution_y=1920;r.resolution_percentage=100
    r.fps=24;r.fps_base=1.
    r.use_sequencer=True;r.use_compositing=False
    r.filepath='//../工作区/剪辑输出/碎海_'
    r.image_settings.file_format='PNG';r.image_settings.color_mode='RGB';r.image_settings.color_depth='16'
    v.view_settings.view_transform='Standard'
    v.frame_start=1;v.frame_end=n;v.sync_mode='AUDIO_SYNC'
    v.render.film_transparent=False
    seq=v.sequence_editor_create()
    offset=0
    for j,(path,title,duration) in enumerate(FILES):
        if path.exists():
            cut=seq.strips.new_movie(title,str(path),4,offset+1)
            assert cut.content_duration==duration,(title,cut.content_duration,duration)
            cut.filepath=rel(path)
            cut.use_proxy=False
            cut.color_tag='COLOR_0'+str(3 if j in (0,32) else 5 if j<=11 else 2 if j<=18 else 1 if j<=23 else 6)
            cut.select=False
            v.timeline_markers.new(title,frame=offset+1)
        elif not test:raise FileNotFoundError(path)
        offset+=duration
    assert offset==n==3804
    for p,name,ch,color in TRACKS:
        ob=seq.strips.new_sound(name,str(p),ch,1)
        ob.sound.filepath=rel(p)
        ob.select=False;ob.show_waveform=True
        ob.mute=ch!=3
        ob.color_tag='COLOR_0'+str(color)
        assert ob.content_duration==n,(ob.content_duration,n)
    for i,label in enumerate(('音乐','音效','终混','画面'),1):seq.channels[i].name=label
    guide=bpy.data.texts.new('00　剪辑说明')
    guide.write(NOTE)
    bpy.context.window.workspace.name='碎海　剪辑'
    v.frame_set(LEAD+int(CUT[12])+49 if test else LEAD+int(CUT[27])+79)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            area.type='SEQUENCE_EDITOR'
            sp=area.spaces.active
            sp.view_type='SEQUENCER_PREVIEW';sp.show_region_ui=False;sp.show_region_toolbar=False
            if hasattr(sp,'show_strip_name'):sp.show_strip_name=True
            if hasattr(sp,'show_strip_source'):sp.show_strip_source=False
            if hasattr(sp,'show_strip_duration'):sp.show_strip_duration=True
            for region in area.regions:
                if region.type=='WINDOW':
                    with bpy.context.temp_override(area=area,region=region):
                        if bpy.ops.sequencer.view_all.poll():bpy.ops.sequencer.view_all()
    store(destination(test))
def check(test=False):
    bpy.ops.wm.open_mainfile(filepath=str(destination(test)),load_ui=False,use_scripts=False)
    settings()
    v=bpy.context.scene;seq=v.sequence_editor
    assert v.frame_start==1 and v.frame_end==3804
    clips=sorted((ob for ob in seq.strips if ob.type=='MOVIE'),key=lambda q:q.content_start)
    sounds=[ob for ob in seq.strips if ob.type=='SOUND']
    total=0
    for ob in clips:
        p=Path(bpy.path.abspath(ob.filepath))
        assert p.is_file() and not ob.mute and ob.channel==4 and ob.filepath.startswith('//')
        if not test:assert ob.content_start==total+1
        total+=ob.duration
    assert len(sounds)==3
    for ob in sounds:
        assert Path(bpy.path.abspath(ob.sound.filepath)).is_file()
        assert ob.content_start==1 and ob.duration==3804 and ob.mute==(ob.channel!=3)
        assert ob.volume==1. and ob.pan==0.
    if not test:assert total==3804 and len(clips)==33 and len(v.timeline_markers)==33
    print('VSE:',len(clips),'movies,',total,'frames,',len(sounds),'stereo tracks')
    if '--proof' in sys.argv:
        v.render.resolution_percentage=25
        v.render.image_settings.file_format='JPEG';v.render.image_settings.quality=96
        for s in ([12] if test else [2,12,15,21,28,31]):
            v.frame_set(LEAD+int(CUT[s])+int(DUR[s]*(.881 if s==31 else .55))+1)
            v.render.filepath=str(PRE/f'edit_{s:02d}.jpg')
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    test='--test' in sys.argv
    if not '--check' in sys.argv:create(test)
    check(test)
