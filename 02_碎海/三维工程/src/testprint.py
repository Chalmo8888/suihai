"""Screen a selected movement, independent of master recording."""
from lagoon import *
from take import take
from brush import LEAD
import finish,subprocess
def proof(name,slices,w=1472,lens=4,q=0,stills=None,quiet=True):
    h=w//2
    clock=time.time()
    while temp()>82 and time.time()-clock<65:time.sleep(.487)
    r=SeaStudio((w,h),q)
    folder=TMP/'film'/'screenings';folder.mkdir(parents=True,exist_ok=True)
    target=folder/(name+'.mp4')
    cmd=[finish.FF,'-loglevel','error','-y','-f','rawvideo','-s',f'{w}x{h}','-framerate','24','-pix_fmt','bgr24','-i','pipe:0',
        '-filter_threads','2','-vf','scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p','-threads','4','-c:v','libx264','-preset','fast','-crf','13',*finish.BR,'-an','-movflags','+faststart',str(target)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as proc:
        for s,a,b in slices:
            print('Start',s,time.time()-clock,flush=True)
            for n in range(a,b):
                if quiet:
                    t=time.time()
                    while temp()>=81:time.sleep(.34)
                tag0=f'{name}_{s:02d}_{n:04d}'
                if n%48==0:print(tag0,temp(),time.time()-clock,flush=True)
                def grab(dt):return take(s,(n+.5+dt)/DUR[s])
                if s==31 and n>=229:
                    rgb=r.title.expose(r.post.out,(n+.5)/24.,CUT[s]+n)[::-1]
                else:rgb=r.render(grab,1,lens,float(CUT[s]+n))
                im=bgr8(rgb)
                if not np.isfinite(rgb[::28,::28].astype('f')).all():raise RuntimeError('non-finite')
                proc.stdin.write(im.tobytes())
                if n%12==0 or (stills and n in stills):
                    writecv(PRE/(tag0+'.jpg'),im,[cv2.IMWRITE_JPEG_QUALITY,96])
                if quiet:time.sleep(.211)
        proc.stdin.close()
        if proc.wait():raise RuntimeError('encode')
    r.ctx.release()
    print('CHECK',target,finish.probe(target),time.time()-clock)
if __name__=='__main__':
    proof('Leaf',[(30,0,168),(31,0,DUR[31])],1792,8,0,[178,185,190,197,203,209,213,221,231,237])
