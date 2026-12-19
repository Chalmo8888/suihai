"""Job controller for the Cycles stage. The Blender process receives only per-frame meshes.
The ungraded EXR frames are consumed behind a strict hand-off so they do not accumulate.
"""
from timeline import *
from lens import read,Post,bgr8
import json,time,cv2,subprocess as sp,argparse,traceback
def join(base,w):
    h=w//2
    buf=np.empty((h,w,4),'f2')
    for g in range(4):
        x0=(g%2)*int(w/2)
        y0=(1-g//2)*int(h/2)
        im,_=read(base.parent/(base.name+'_'+str(g)+'.exr'))
        assert im.shape[:2]==(h//2+32,w//2+32),im.shape
        l=32 if x0 else 0
        r=32 if y0 else 0
        buf[y0:y0+h//2,x0:x0+w//2,:]=im[r:r+h//2,l:l+w//2,:]
    return buf,json.loads(base.with_suffix('.json').read_text())
class Desk:
    def __init__(self,opts):
        self.opts=opts
        self.name=opts['tag']
        self.path=TMP/'film'/self.name
        self.path.mkdir(parents=True,exist_ok=True)
        self.queue=self.path/'queue.json'
        self.queue.write_text(json.dumps(opts))
        (self.path/'halt').unlink(missing_ok=True)
        self.logs=[]
        self.parts=[]
        self.screen=None
        self.mode=opts['mode']
        self.width=opts['width']
        if self.mode=='master':
            (TMP/'film'/'negative').mkdir(exist_ok=True)
    def start(self):
        opts=self.opts
        env=os.environ.copy()
        blender=os.environ.get('KILN',r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe')
        for kind,cmd in [('surface',[sys.executable,'-u','-B',str(SRC/'frames.py'),str(self.queue)]),('camera',[blender,'-b','--factory-startup','-t','8','--python-exit-code','9','-P',str(SRC/'room_camera.py'),'--',str(self.queue)])]:
            log=(TMP/'logs'/f'{self.name}-{kind}.log').open('wb')
            self.logs.append(log)
            if kind=='camera':env['PYTHONPATH']=''
            proc=sp.Popen(cmd,env=env,stdout=log,stderr=sp.STDOUT,cwd=str(ROOT),creationflags=sp.CREATE_NO_WINDOW)
            self.parts.append(proc)
            print(kind,'pid',proc.pid,flush=True)
    def stop(self):
        (self.path/'halt').touch()
        for proc in self.parts:
            if proc.poll() is None:
                try:proc.wait(timeout=90.)
                except sp.TimeoutExpired:proc.terminate();proc.wait()
        for l in self.logs:l.close()
    def run(self):
        self.start()
        try:
            total=time.time()
            print('BEGIN',self.name,len(self.opts['frames']),flush=True)
            for j,(s,n) in enumerate(self.opts['frames']):
                if (self.path/'halt').exists():break
                name=tag(s,n)
                base=self.path/name
                if base.with_suffix('.ok').exists():continue
                c=time.time()
                while not base.with_suffix('.ready').exists():
                    for sub in self.parts:
                        if sub.poll() and sub.poll()!=0:raise RuntimeError('worker exited code '+str(sub.poll()))
                    if self.parts[1].poll() is not None and not base.with_suffix('.ready').exists():raise RuntimeError('camera finished early')
                    if time.time()-c>540:raise RuntimeError('waiting for '+name)
                    if (self.path/'halt').exists():return
                    time.sleep(.08)
                if self.opts.get('parts',False):
                    a,b=join(base,self.width)
                else:
                    a,b=read(base.with_suffix('.exr'))
                if self.screen is None:self.screen=Post(a.shape[:2][::-1])
                seconds=(CUT[s]+n)/24.-48.
                self.screen.studio(a,b,time=seconds*.499)
                rgb=self.screen.curve(ev=self.opts.get('ev',0.),frame=float(n))
                if self.mode=='master':
                    from finish import storeframe
                    storeframe(rgb,s,n)
                else:
                    fn=PRE/(self.name+'_'+name+'.jpg')
                    writecv(fn,bgr8(rgb),[cv2.IMWRITE_JPEG_QUALITY,96])
                    if self.opts.get('keep',False) and not self.opts.get('parts',False):
                        import shutil
                        shutil.copy2(base.with_suffix('.exr'),PRE/(self.name+'_'+name+'.exr'))
                        shutil.copy2(base.with_suffix('.json'),PRE/(self.name+'_'+name+'.json'))
                print(time.strftime('%H:%M:%S'),j+1,name,'%.2fs total %.1fs'%(time.time()-c,time.time()-total),flush=True)
                base.with_suffix('.ok').touch()
                if self.opts.get('parts',False):
                    for g in range(4):
                        (base.parent/(base.name+'_'+str(g)+'.exr')).unlink(missing_ok=True)
                for ext in ['.exr','.ready','.json']:
                    base.with_suffix(ext).unlink(missing_ok=True)
            print('READY',self.name,time.time()-total,flush=True)
        finally:self.stop()
def arguments():
    p=argparse.ArgumentParser()
    p.add_argument('tag')
    p.add_argument('--width',type=int,default=816)
    p.add_argument('--samples',type=int,default=8)
    p.add_argument('--quality',type=float,default=.70)
    p.add_argument('--shots',nargs='+',type=int,default=ROOM)
    p.add_argument('--times',nargs='+',type=float,default=[.01,.5,.99])
    p.add_argument('--save_first',action='store_true')
    p.add_argument('--keep',action='store_true')
    p.add_argument('--parts',action='store_true')
    p.add_argument('--cpu_denoise',action='store_true')
    p.add_argument('--mode',default='look')
    p.add_argument('--ev',type=float,default=0.)
    p.add_argument('--subset',nargs=2,type=int)
    p.add_argument('--priority',nargs='+',type=int,help='Render these local frame indices first on a single-shot retake')
    p.add_argument('--checkframes',nargs='+',help='Interleaved camera checks as shot:frame, masters only')
    a=vars(p.parse_args())
    if a['mode']=='master':
        frames=[(int(s),int(n)) for s in a['shots'] for n in range(int(DUR[s]))]
        if a['subset']:frames=frames[slice(*a['subset'])]
        if a['priority']:
            assert len(a['shots'])==1 and not a['subset']
            early=[(a['shots'][0],n) for n in dict.fromkeys(a['priority'])]
            # Leave the last frame until all the negatives are present.
            assert all(f in frames[:-1] for f in early)
            frames=early+[f for f in frames if f not in early]
        if a['checkframes']:
            assert not a['subset'] and not a['priority']
            early=list(dict.fromkeys(tuple(int(i) for i in word.split(':')) for word in a['checkframes']))
            assert all(f in frames and f[1]<DUR[f[0]]-1 for f in early)
            frames=early+[f for f in frames if f not in early]
    else:frames=[(int(s),min(int(DUR[s])-1,max(0,int(u*DUR[s])))) for s in a['shots'] for u in a['times']]
    a['per_shot']={'11':28,'12':28,'13':28,'14':26,'15':44,'16':24,'17':31,'18':31,'19':32,'20':28,'21':30,'22':33}
    a.update(frames=list(dict.fromkeys(frames)))
    return a
if __name__=='__main__':Desk(arguments()).run()
