"""Decode QC. Check every edit sample at 24 fps. Look for splices along
the centre of the four-gate Cycles exposure and any unexpected freezes.
"""
from conform import *
import soundfile as sf
from scipy import signal
import csv,cv2
cv2.setNumThreads(2)
LOG=TMP/'检查'
LOG.mkdir(exist_ok=True)
def seam(A):
    i=A.shape[0]//2
    v=A[i-16:i+16].astype('i')
    d=np.mean(np.abs(np.diff(v,axis=0)),axis=1)
    return d[15]/(np.median(d)+.027),d[15]/4
def analysis(p,name,base,n,mode,still=False,log=True):
    print('Decode',name,n,flush=True)
    rows=[]
    moment=time.monotonic()
    target=LOG/name
    if still:target.mkdir(exist_ok=True)
    last=None;black=[]
    with av.open(str(p)) as reader:
        video=reader.streams.video[0]
        video.thread_count=5
        for i,f in enumerate(reader.decode(video)):
            assert f.pts*video.time_base==Fraction(i,24),(i,f.pts,video.time_base)
            assert not f.is_corrupt
            x=f.planes[0]
            depth=2 if f.format.name=='yuv422p10le' else 1
            a=np.frombuffer(x,dtype='<u2' if depth==2 else 'u1').reshape(x.height,x.line_size//depth)[:,:x.width]
            g=i+base
            shot=int(np.searchsorted(CUT,g-LEAD,side='right'))-1
            j=g-ENTRY[shot]
            if mode=='mov' and (shot in ROOM or (shot==10 and j>=45) or (shot==23 and j<32)):
                u,c1=seam(a);v,c2=seam(a.T)
            else:u,c1,v,c2=(0.,)*4
            b=cv2.resize(a,(480,240),interpolation=cv2.INTER_AREA).astype('f')
            if depth==2:b*=.25
            vmin=float(b.min());vmax=float(b.max());mean=float(b.mean());sig=float(b.std())
            delta=cv2.absdiff(b,last) if last is not None else b*.0
            change=float(delta.mean())
            pchange=float(delta.max())
            if vmax<21 and sig<1.5:black.append(g)
            if still and (j in {0,1,FRAMES[shot]//2,FRAMES[shot]-1} or (shot==31 and j in {43,74,101,118,130,164,171,177,185,190,196,201,206,211,216,223,229,231,232,233,234,238,244,266,276,288,297}) or (shot in [10,11,17,18,19,20,22,23,24] and j%12==3)):
                rgb=f.to_ndarray(format='bgr24')
                writecv(target/(tag(shot,j)+'.jpg'),cv2.resize(rgb,(1280,640),interpolation=3),[cv2.IMWRITE_JPEG_QUALITY,95])
            rows.append((g,shot,j,int(f.key_frame),mean,sig,vmin,vmax,change,pchange,u,v,c1,c2))
            last=b
            if log and i%240==0:print(i,tag(shot,j),'%.1f s'%(time.monotonic()-moment),flush=True)
    assert len(rows)==n
    with (LOG/f'{name}.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(['零基帧','段','段内帧','关键帧','均值','对比度','最暗','最亮','相邻差','差峰','横缝比','纵缝比','横缝差','纵缝差'])
        for row in rows:w.writerow([round(x,6) for x in row])
    print('Black:',black[:40],len(black))
    a=np.array(rows)
    frozen=(a[:,2]>0)&(a[:,9]<.01)&(a[:,7]>25)
    print('Unchanging',a[frozen,0].astype(int)[:24],np.count_nonzero(frozen))
    for s in sorted(set(a[:,1].astype(int))):
        r=a[a[:,1]==s]
        if len(r)<2:continue
        line=r[1:,8]
        if log or s in ROOM:print('P%02d'%s,len(r),'Y %.1f:%.1f'%(r[:,4].min(),r[:,4].max()),
            'delta max %.2f at %d (median %.2f)'%(line.max(),line.argmax()+1,np.median(line)),flush=True)
    if mode=='mov':
        for axis in (10,11):
            w=a[a[:,axis]>.0]
            if len(w):
                idx=np.argsort(-w[:,axis])[:4]
                print('gate',axis-10,'median, p95, highest',np.percentile(w[:,axis],[50,95,100]).round(3))
                print('worst [shot,frame,ratio,code]',w[idx][:,[1,2,axis,axis+2]].round(2).tolist())
    else:
        for s in set(a[:,1].astype(int)):
            q=a[a[:,1]==s];assert q[0,3]==1,(s,q[0])
    assert set(black)<=set([*range(0,4),*range(LEAD-6,LEAD+7),*range(TOTAL-10,TOTAL)]),black
    return rows
def audio(p,start,n,mode,name):
    import pyloudnorm as pyln
    import soxr
    with av.open(str(p)) as c:
        st=c.streams.audio[0]
        assert st.rate==48000 and st.channels==2
        batches=[]
        for f in c.decode(st):
            assert not f.is_corrupt
            pts=int(f.pts*st.time_base*48000)
            a=f.to_ndarray()
            if f.format.is_planar:a=a.T
            else:a=a.reshape(-1,2)
            if a.dtype==np.int32:a=(a/2147483648.).astype('f')
            batches.append(a)
        y=np.concatenate(batches,axis=0)
    count=n*2000
    assert count<=len(y)<count+1024,(len(y),count)
    y=y[:count]
    original,rate=sf.read(PRINT,dtype='float32',start=start*2000,frames=count)
    assert y.shape==original.shape==(count,2)
    error=np.max(np.abs(y-original))
    if mode=='mov':
        print('Master PCM maximum error',error,flush=True)
        assert error==0.
    lags=[]
    for i in range(0,count,48000*5):
        a=y[i:i+48000*5,0];b=original[i:i+48000*5,0]
        if np.std(b)<.0001:continue
        r=signal.correlate(a,b,'full',method='fft')
        lags.append(int(r.argmax())+1-len(b))
    cc=float(np.corrcoef(y.ravel(),original.ravel())[0,1])
    meter=pyln.Meter(48000)
    loud=float(meter.integrated_loudness(y))
    peak=float(20.*np.log10(max(np.max(np.abs(soxr.resample(y[a:a+48000*8],48000,192000,quality='VHQ'))) for a in range(0,len(y),48000*8))))
    print('Audio samples/channel',count,'offsets',sorted(set(lags)),'corr',round(cc,6),'loudness, peak',round(loud,2),round(peak,2),flush=True)
    assert cc>.987 and max(abs(x) for x in lags)<=1
    if n==TOTAL:
        assert -17.21<loud<-16.0 and peak<-.96
    data=dict(n=count,maxerror=float(error),lags=lags,correlation=cc,loudness=loud,peak=peak)
    (LOG/f'{name}声音.json').write_text(json.dumps(data,indent=2),encoding='utf8')
def runcheck(mode,partial=False):
    if partial:
        p=DEV/('partial11_14.mov' if mode=='mov' else 'partial11_14_'+mode+'.mp4')
        start=ENTRY[11];n=432;name='test'+mode
    else:
        p=FILES[mode];start=0;n=TOTAL;name='film'+mode
    check(p,n,mode=='mov',1920 if mode=='hd' else 3840)
    audio(p,start,n,mode,name)
    analysis(p,name,start,n,mode,mode=='4k')
    print('QC PASSED',p,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('mode',nargs='*')
    a.add_argument('--partial',action='store_true')
    args=a.parse_args()
    for m in args.mode or FILES:runcheck(m,args.partial)
