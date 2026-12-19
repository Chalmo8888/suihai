"""A silent A/B video for the water-lens pickup. All crop centres are
calculated from the same ballistic projection used for the original
diagnostic JPEGs. The right panel is decoded at its actual time from the
released movie. Playback by frame repetition only, no motion synthesis.
"""
from retake import read,STUDY
from droptest import points
from conform import *
from PIL import Image,ImageDraw,ImageFont
import cv2
cv2.setNumThreads(2)
lo,hi=38,82
sw,sh=544,408
W0,H0=1152,564
gutter=16
x0,x1=24,24+sw+16
top=66
def typ(size,heavy=False):
    return ImageFont.truetype('msyhbd.ttc' if heavy else 'msyh.ttc',size)
number=ImageFont.truetype('consola.ttf',23)
plain=typ(18);name=typ(22,True)
ivory=(243,235,213);sand=(239,199,137);dim=(166,185,197)
bg=(10,17,25)
def tc(n):
    return '%02d:%02d:%02d'%(n//1440,n//24%60,n%24)
def crop(frame,n):
    x,y=np.rint(points(n)[0][:2]).astype('i')
    data=frame.to_ndarray(format='bgr24')
    d=data.shape[1]//1920
    assert data.shape[:2]==(960*d,1920*d)
    a=data[(y-242)*d:(y+166)*d,(x-272)*d:(x+272)*d]
    assert a.shape[:2]==(sh*d,sw*d)
    return cv2.resize(a,(sw,sh),interpolation=cv2.INTER_AREA)
def reference(n):
    f=PRE/'droplet'/f'old_{n:04d}.jpg'
    q=cv2.imdecode(np.fromfile(f,'u1'),cv2.IMREAD_COLOR)
    assert q.shape==(sh,sw,3)
    return q
def sheet(n,old,new):
    page=Image.new('RGB',(W0,H0),bg)
    d=ImageDraw.Draw(page)
    for x,title,c,k in [(x0,'原样片',dim,n),(x1,'修订正片',ivory,ENTRY[15]+n)]:
        d.text((x,33),title,font=name,fill=c,anchor='lm')
        d.text((x+sw,34),tc(k),font=number,fill=c,anchor='rm')
    y=502
    d.text((x0,y),'水珠特写',font=plain,fill=dim,anchor='lm')
    d.text((W0//2,y),'四分之一速',font=plain,fill=ivory,anchor='mm')
    d.text((W0-x0,y),'分  ·  秒  ·  帧',font=plain,fill=dim,anchor='rm')
    y=535
    mark=lambda i:round(x0+(W0-x0*2-1)*(i-lo)/(hi-1-lo))
    d.line((x0,y,W0-x0,y),fill=(55,77,94),width=2)
    d.line((x0,y,mark(n),y),fill=sand,width=2)
    d.line((mark(62),y-7,mark(62),y+7),fill=ivory,width=2)
    d.ellipse((mark(n)-4,y-4,mark(n)+4,y+4),fill=sand)
    rgb=np.array(page)
    rgb[top:top+sh,x0:x0+sw]=old[...,::-1]
    rgb[top:top+sh,x1:x1+sw]=new[...,::-1]
    return rgb
def montage(strips,prefix):
    w,h=3*sw+16+48,2*sh+2*64+24
    page=Image.new('RGB',(w,h),bg)
    d=ImageDraw.Draw(page)
    for i,(title,entry,c) in enumerate((('原样片',0,dim),('修订正片',ENTRY[15],ivory))):
        for j,n in enumerate((61,62,63)):
            x=24+j*(sw+8)
            y=i*(sh+64)
            if j==0:d.text((x,y+33),title,font=name,fill=c,anchor='lm')
            d.text((x+sw,y+33),tc(entry+n),font=number,fill=sand if j==1 else c,anchor='rm')
            page.paste(Image.fromarray(strips[n][i][...,::-1]),(x,y+64))
    page.save(STUDY/(prefix+'水珠连续三帧.jpg'),quality=97,subsampling=0)
def make(pilot=False):
    prefix='试校' if pilot else ''
    source=ROOT/'样片'/'碎海　瓷裂水生　超清.mp4' if pilot else FILES['4k']
    base=0 if pilot else ENTRY[15]
    out=STUDY/(prefix+'水珠慢放对照.mp4')
    part=out.with_suffix('.part.mp4')
    opts=[FF,'-hide_banner','-loglevel','error','-xerror','-nostdin','-y','-f','rawvideo',
          '-pix_fmt','rgb24','-s',f'{W0}x{H0}','-framerate','24','-i','pipe:0','-an',
          '-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p',
          *BR,'-c:v','libx264','-crf','12','-preset','medium','-threads','4','-g','24',
          '-metadata','title=碎海　水珠慢放对照','-movflags','+faststart+write_colr',str(part)]
    strips={}
    with subprocess.Popen(opts,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        for i,frame in enumerate(read(source,base+lo,base+hi),lo):
            a,b=reference(i),crop(frame,i)
            if i in (61,62,63):strips[i]=(a,b)
            data=sheet(i,a,b).tobytes()
            for _ in range(4):proc.stdin.write(data)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Review encode failed')
    montage(strips,prefix)
    with av.open(str(part)) as reel:
        stream=reel.streams.video[0]
        assert stream.frames==4*(hi-lo) and stream.average_rate==24
        assert not reel.streams.audio
        for j,f in enumerate(reel.decode(stream)):
            assert f.pts*stream.time_base==Fraction(j,24)
            n=lo+j//4
            if n in strips and j%4==0:
                p=f.reformat(format='bgr24',src_colorspace='ITU709').to_ndarray()
                for x,orig in zip((x0,x1),strips[n]):
                    rec=p[top:top+sh,x:x+sw]
                    assert np.mean(cv2.absdiff(rec,orig))<3.8
                if n==62:writecv(STUDY/(prefix+'水珠慢放定位.jpg'),p,[cv2.IMWRITE_JPEG_QUALITY,96])
        assert j+1==4*(hi-lo)
    os.replace(part,out)
    print('Checked',source.name,'frames',base+lo,base+hi-1,'alongside original previews, event',tc(ENTRY[15]+62),'at',tc((62-lo)*4),flush=True)
if __name__=='__main__':make('--pilot' in sys.argv)
