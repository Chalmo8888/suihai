"""Frame-accurate 24 fps conform from the discrete 10-bit negatives.
End points are exclusive. The high-resolution picture master is remuxed,
never put through a second lossy generation of ProRes.
"""
import argparse,os,sys,time,subprocess,shutil,json
from fractions import Fraction
from pathlib import Path
import av
from timeline import *
from finish import FF,BR,CASSETTE,W,H,path,RUSH,probe
from brush import LEAD
from credits import tags
PRINT=ROOT/'原声'/'碎海　终混.wav'
OUT=ROOT/'成片'
DEV=TMP/'dev'
HEADERS={-1:RUSH/'序　海.mov',**{s:path(s) for s in range(len(SHOT))}}
FRAMES={-1:LEAD,**{s:int(d) for s,d in enumerate(DUR)}}
ENTRY={-1:0,**{s:int(LEAD+c) for s,c in enumerate(CUT[:-1])}}
TOTAL=sum(FRAMES.values())
FILES={'mov':OUT/'碎海　母版.mov','4k':OUT/'碎海.mp4','hd':OUT/'碎海　高清.mp4'}
def run(cmd,label,show=False):
    print(time.strftime('%H:%M:%S'),label,flush=True)
    progress=['-stats_period','30','-progress','pipe:2'] if show else []
    p=subprocess.Popen([FF,'-nostdin','-hide_banner','-loglevel','warning','-nostats','-xerror','-y',*progress,*map(str,cmd)],
                  cwd=str(ROOT),stderr=subprocess.PIPE,stdout=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    for line in p.stderr:
        print(line.decode('utf-8','replace').rstrip(),flush=True)
    if p.wait()!=0:raise OSError(f'{label} exited with {p.returncode}')
def first(p):
    with av.open(str(p)) as c:
        assert len(c.streams.video)==1
        stream=c.streams.video[0]
        assert stream.codec_context.name=='prores'
        fr=next(c.decode(stream))
        assert fr.format.name=='yuv422p10le' and fr.pts==0
        return (fr.color_range,fr.color_primaries,fr.color_trc,fr.colorspace)
def signal(p):
    with av.open(str(p)) as c:
        h=c.streams.video[0].codec_context
        return h.color_primaries,h.color_trc,h.colorspace
def equalframes(p1,p2):
    with av.open(str(p1)) as a,av.open(str(p2)) as b:
        va,vb=a.streams.video[0],b.streams.video[0]
        # The colour signalling bytes in the frame header are the only
        # elementary-stream changes permitted when correcting metadata.
        n=0
        for x,y in zip(a.demux(va),b.demux(vb),strict=True):
            assert x.pts==y.pts and x.duration==y.duration and x.size==y.size
            if x.pts is None:continue
            u,w=memoryview(x),memoryview(y)
            assert u[:22]==w[:22] and u[25:]==w[25:],(n,list(u[:33]),list(w[:33]))
            n+=1
        assert n==va.frames==vb.frames
def correct(s):
    p=HEADERS[s]
    assert probe(p)==(W,H,FRAMES[s],24),(s,probe(p))
    if first(p)==(1,1,1,1) and signal(p)==(1,1,1):return
    dest=p.with_suffix('.colors.part.mov')
    run(['-i',p,'-map','0:v:0','-c:v','copy',*BR,*CASSETTE,'-an',dest],'BT.709 '+p.name)
    assert probe(p)==probe(dest) and first(dest)==(1,1,1,1) and signal(dest)==(1,1,1)
    equalframes(p,dest)
    os.replace(dest,p)
def list_for(ids,tag):
    a=['ffconcat version 1.0']
    total=0
    idx=[]
    for s in ids:
        p=HEADERS[s]
        assert p.is_file() and probe(p)==(W,H,FRAMES[s],24),p
        assert first(p)==(1,1,1,1) and signal(p)==(1,1,1),p
        assert total==ENTRY[s]-ENTRY[ids[0]]
        idx.append(total/24.)
        a+=["file '"+p.as_posix().replace("'","'\\''")+"'",
            'duration %.9f'%(FRAMES[s]/24.)]
        total+=FRAMES[s]
    table=DEV/f'{tag}.ffconcat'
    table.write_text('\n'.join(a)+'\n',encoding='utf8')
    return table,total,idx
def framesec(f):return '%.9f'%(f/24.)
def reel(ids,output,label):
    table,n,idx=list_for(ids,label)
    duration=framesec(n);start=framesec(ENTRY[ids[0]])
    if shutil.disk_usage(ROOT).free<sum(HEADERS[i].stat().st_size for i in ids)+3*1024**3:raise OSError('Low space')
    output.parent.mkdir(parents=True,exist_ok=True)
    part=output.with_suffix('.part.mov')
    cmd=['-f','concat','-safe','0','-i',table,'-ss',start,'-t',duration,'-i',PRINT,
         '-map','0:v:0','-map','1:a:0','-c:v','copy',*BR,'-c:a','pcm_s24le','-ar','48000','-ac','2',
         '-map_metadata','-1',*tags(),'-movflags','+write_colr','-video_track_timescale','24000',
         '-metadata:s:v:0','handler_name=碎海','-metadata:s:a:0','handler_name=立体声终混',part]
    run(cmd,'Conform '+label)
    check(part,n,True)
    os.replace(part,output)
    return n,idx
def check(p,n,master=False,width=None):
    with av.open(str(p)) as c:
        v=c.streams.video[0];a=c.streams.audio[0]
        assert len(c.streams)==2
        h=v.codec_context
        assert (h.color_primaries,h.color_trc,h.colorspace)==(1,1,1)
        assert (v.start_time,a.start_time)==(0,0),(v.start_time,a.start_time)
        assert v.frames==n and v.average_rate==24
        assert v.duration*v.time_base==Fraction(n,24),(v.duration*v.time_base,n)
        assert abs(float(a.duration*a.time_base)-n/24)<.0015,(a.duration*a.time_base,n/24)
        assert a.rate==48000 and a.channels==2
        assert a.codec_context.name==('pcm_s24le' if master else 'aac')
        assert v.codec_context.name==('prores' if master else 'h264')
        w=width or W
        assert (v.width,v.height)==(w,w//2)
        assert 'Oculus VR' in c.metadata.get('comment','')
        frame=next(c.decode(v))
        assert (frame.color_range,frame.color_primaries,frame.color_trc,frame.colorspace)==(1,1,1,1)
        assert frame.format.name==('yuv422p10le' if master else 'yuv420p')
        print('PASS',p.name,w,'x',w//2,n,round(n/24.,4),frame.format.name,'%.1f MB'%(p.stat().st_size/1.e6),flush=True)
def encode(source,out,n,marks,width=3840,preset='slow',thread=12,crf=None):
    hd=width<=1920
    level,limit,buf=('4.1','39M','58M') if hd else ('5.1','148M','215M')
    quality=(16.9 if hd else 13.75) if crf is None else crf
    ip=['-threads','5','-i',source,'-map','0:v:0','-map','0:a:0']
    vf=f'zscale=w={width}:h={width//2}:filter=spline36:dither=error_diffusion:rangein=limited:range=limited:chromalin=left:chromal=left,format=yuv420p,setsar=1'
    part=out.with_suffix('.part.mp4')
    out.parent.mkdir(exist_ok=True,parents=True)
    opts=['-filter_threads','5','-vf',vf,'-c:v','libx264','-pix_fmt','yuv420p','-profile:v','high','-level:v',level,
          '-preset',preset,'-crf',str(quality),'-threads',str(thread),'-g','192','-keyint_min','12','-maxrate',limit,'-bufsize',buf,
          '-x264-params','aq-mode=3:aq-strength=0.84:deblock=-1,-1:qcomp=0.714:ref=4:bframes=5:rc-lookahead=56',
          '-force_key_frames',','.join('%.4f'%t for t in marks),'-fps_mode','passthrough',*BR,
          '-c:a','aac','-b:a','288k' if hd else '320k','-ar','48000','-ac','2','-map_metadata','-1',*tags(),
          '-metadata:s:v:0','handler_name=碎海','-metadata:s:a:0','handler_name=立体声终混',
          '-movflags','+faststart+write_colr','-video_track_timescale','24000',part]
    run(ip+opts,'Encode '+out.name,show=(n==TOTAL))
    check(part,n,False,width)
    os.replace(part,out)
def edit(start,last,what,threads=12,preset='slow',crf=None):
    ids=list(range(start,last+1))
    for s in ids:correct(s)
    if not what:return
    full=ids==list(HEADERS)
    label='full' if full else 'partial%02d_%02d'%(start,last)
    master=FILES['mov'] if full else DEV/(label+'.mov')
    marks=[(ENTRY[i]-ENTRY[start])/24. for i in ids]
    n=sum(FRAMES[i] for i in ids)
    if 'mov' in what or not master.exists():
        reel(ids,master,label)
    else:check(master,n,True)
    for ver,w in [('4k',3840),('hd',1920)]:
        if ver in what:
            dest=FILES[ver] if full else DEV/(label+'_'+ver+'.mp4')
            encode(master,dest,n,marks,w,preset,threads,crf)
    print('Conform finished',label,time.strftime('%H:%M:%S'),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',nargs='*')
    p.add_argument('--start',type=int,default=-1)
    p.add_argument('--last',type=int,default=31)
    p.add_argument('--threads',type=int,default=12)
    p.add_argument('--preset',default='slow')
    p.add_argument('--crf',type=float)
    a=p.parse_args()
    assert set(a.output)<=set(FILES)
    edit(a.start,a.last,a.output,a.threads,a.preset,a.crf)
