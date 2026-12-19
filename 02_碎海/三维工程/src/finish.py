"""Picture master. Frames remain full RGB48 until the per-shot ProRes HQ encode."""
from timeline import *
import os,subprocess,shutil,cv2,time,imageio_ffmpeg
from contextlib import contextmanager
FF=imageio_ffmpeg.get_ffmpeg_exe()
NEG=TMP/'film/negative'
RUSH=ROOT/'镜头'
W,H=3840,1920
BR=['-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
CASSETTE=['-bsf:v','prores_metadata=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-movflags','+write_colr']
def path(s):return RUSH/f'P{s:02d}.mov'
def framefile(s,n):return NEG/(tag(s,n)+'.r48')
def rgb48(rgb):
    if rgb.dtype==np.uint16:return np.ascontiguousarray(rgb)
    if rgb.dtype==np.float16:
        # A table avoids three large full-frame float temporaries
        return LOOKUP[rgb.view(np.uint16)]
    return np.clip(rgb*65535.+.5,0,65535).astype('<u2')
with np.errstate(invalid='ignore'):
    LOOKUP=np.clip(np.arange(65536,dtype='uint16').view('f2').astype('f')*65535.+.5,0,65535).astype('<u2')
def storeframe(rgb,s,n,publish=True):
    assert rgb.shape==(H,W,3),rgb.shape
    v=rgb48(rgb)
    NEG.mkdir(parents=True,exist_ok=True)
    target=framefile(s,n)
    tmp=target.with_suffix('.part')
    v.tofile(tmp)
    os.replace(tmp,target)
    if n%12==0 or n==DUR[s]-1:
        writecv(PRE/(tag(s,n)+'_master.jpg'),cv2.resize(v[...,::-1],(864,432),interpolation=3).clip(0,65535).__floordiv__(257).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,94])
    if n==int(DUR[s]*.56):
        photo=ROOT/'剧照'/f'P{s:02d}　{SHOT[s][0]}.png'
        writecv(photo,v[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
    if s==31 and n in (178,205,264):
        desc={178:'海上题名',205:'流金',264:'舟印'}[n]
        writecv(ROOT/'剧照'/('片尾　'+desc+'.png'),v[...,::-1],[cv2.IMWRITE_PNG_COMPRESSION,2])
    if publish and n==DUR[s]-1:seal(s)
def prores_cmd(filename,w=W,h=H):
    return [FF,'-loglevel','error','-y','-threads','3','-f','rawvideo','-s',f'{w}x{h}','-framerate','24','-pix_fmt','rgb48le','-i','pipe:0',
             '-filter_threads','4','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv422p10le,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
             '-c:v','prores_ks','-profile:v','3','-vendor','apl0','-threads','7','-pix_fmt','yuv422p10le',*BR,*CASSETTE,'-an',str(filename)]
def probe(filename):
    v=cv2.VideoCapture(str(filename))
    sz=tuple(int(v.get(q)) for q in (cv2.CAP_PROP_FRAME_WIDTH,cv2.CAP_PROP_FRAME_HEIGHT,cv2.CAP_PROP_FRAME_COUNT,cv2.CAP_PROP_FPS))
    v.release()
    return sz
def seal(s):
    c=time.time()
    filename=path(s)
    part=filename.with_suffix('.part.mov')
    data=[framefile(s,n) for n in range(DUR[s])]
    assert all(p.exists() and p.stat().st_size==W*H*6 for p in data),'missing frames'
    with subprocess.Popen(prores_cmd(part),stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        for p in data:
            with p.open('rb') as f:shutil.copyfileobj(f,proc.stdin,length=1024*1024*4)
        proc.stdin.close()
        if proc.wait():raise OSError('bad ProRes encode')
    print('CHECK',filename,probe(part),round(time.time()-c,2),flush=True)
    assert probe(part)==(W,H,DUR[s],24)
    os.replace(part,filename)
    for p in data:p.unlink()
if __name__=='__main__':
    for n in sys.argv[1:]:seal(int(n))
