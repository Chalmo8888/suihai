"""Measure the compression pass on every frame shown to the viewer.

Compare each print to the actual 10-bit master at the *same* resolution
and chroma sampling. Leave the source untouched. Save unrounded per-frame
metrics and a brief scene index for visual rechecks.
"""
from conform import *
import csv
DIR=TMP/'检查'/'放映'
DIR.mkdir(exist_ok=True)
def measure(key,pilot=False,threads=6):
    assert key in ('4k','hd')
    w=3840 if key=='4k' else 1920
    label=('test_' if pilot else 'film_')+key
    model='vmaf_4k_v0.6.1' if key=='4k' else 'vmaf_v0.6.1'
    dest=DIR/(label+'.json')
    temp=dest.with_suffix('.part.json')
    if pilot:
        destname='超清' if w==3840 else '修订版'
        trial=ROOT/'样片'/('碎海　瓷裂水生　'+destname+'.mp4')
        source=HEADERS[15]
        start=ENTRY[15]
        n=FRAMES[15]
    else:
        trial=FILES[key]
        source=FILES['mov']
        start,n=0,TOTAL
        check(trial,n,False,w)
        check(source,n,True)
    node=('zscale=w=%d:h=%d:filter=spline36:dither=error_diffusion:rangein=limited:range=limited:chromalin=left:chromal=left,format=yuv420p,setsar=1'%(w,w//2))
    graph=(f'[0:v]trim=end_frame={n},settb=AVTB,setpts=PTS-STARTPTS[v];'
           f'[1:v]trim=end_frame={n},{node},settb=AVTB,setpts=PTS-STARTPTS[r];'
           f'[v][r]libvmaf=model=version={model}:n_threads={threads}:feature=name=psnr|name=float_ssim:log_fmt=json:log_path={temp.name}:shortest=1:repeatlast=0')
    cmd=[FF,'-hide_banner','-nostdin','-loglevel','error','-xerror','-nostats','-progress','pipe:1',
         '-stats_period','6','-threads','3','-i',str(trial),'-threads','3','-i',str(source),
         '-filter_complex_threads','3','-lavfi',graph,'-an','-sn','-f','null','-']
    print(time.strftime('%H:%M:%S'),label,model,'frames',n,flush=True)
    temp.unlink(missing_ok=True)
    with subprocess.Popen(cmd,cwd=DIR,creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.PIPE) as proc:
        for line in proc.stdout:
            if line.startswith(b'frame='):
                print(time.strftime('%H:%M:%S'),label,line.strip().decode('ascii'),flush=True)
        if proc.wait()!=0:raise RuntimeError('Comparison failed')
    data=json.loads(temp.read_text(encoding='utf-8'))
    assert [row['frameNum'] for row in data['frames']]==list(range(n))
    fields=['vmaf','psnr_y','psnr_cb','psnr_cr','float_ssim']
    metrics=np.array([[row['metrics'][k] for k in fields] for row in data['frames']])
    assert np.all(np.isfinite(metrics)) and metrics.shape==(n,len(fields))
    os.replace(temp,dest)
    report=DIR/(label+'.csv')
    with report.open('w',newline='',encoding='utf-8-sig') as file:
        writer=csv.writer(file)
        writer.writerow(['镜头','首帧','帧数','感知分均值','感知分最低值','最低分段内帧','亮度峰值信噪比均值','亮度峰值信噪比最小值','最低信噪比段内帧','蓝色差最低值','红色差最低值','结构相似均值','结构相似最低值'])
        for s in HEADERS:
            first=ENTRY[s]-start
            if first<0 or first>=n:continue
            a=metrics[first:first+FRAMES[s]]
            assert len(a)==FRAMES[s]
            row=[tag(s,0).split('_')[0] if s>=0 else '序',ENTRY[s],len(a),
                 a[:,0].mean(),a[:,0].min(),int(np.argmin(a[:,0])),a[:,1].mean(),a[:,1].min(),int(np.argmin(a[:,1])),
                 a[:,2].min(),a[:,3].min(),a[:,4].mean(),a[:,4].min()]
            writer.writerow([round(float(v),6) if isinstance(v,np.floating) else v for v in row])
    for i,k in enumerate(fields):
        v=metrics[:,i]
        print(label,k,'mean',round(float(v.mean()),6),'min/p01/p50',np.percentile(v,[0,1,50]).round(6),'low points',(np.argsort(v)[:5]+start).tolist(),flush=True)
    print('Compared',n,'frames with',source.name,flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('editions',nargs='*')
    args.add_argument('--pilot',action='store_true')
    args.add_argument('--threads',type=int,default=6)
    a=args.parse_args()
    for k in a.editions or ('4k','hd'):
        measure(k,a.pilot,a.threads)
