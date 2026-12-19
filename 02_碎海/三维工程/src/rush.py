"""Contact print / full-size lighting proof, no changes to the negative."""
from lagoon import *
from take import take
def args():
    p=argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("shot",nargs='*',type=int)
    p.add_argument("--w",type=int,default=960);p.add_argument("--q",type=int,default=0)
    p.add_argument("--lens",type=int,default=1);p.add_argument("--time",type=int,default=1)
    p.add_argument("--count",type=int,default=5)
    p.add_argument("--frames",type=int,nargs="+")
    p.add_argument("--low",action="store_true")
    p.add_argument("--testplates",action="store_true")
    return p.parse_args()
if __name__=='__main__':
    a=args()
    start=time.time()
    def cool():
        mark=time.time()
        while temp()>82 and time.time()-mark<34.:time.sleep(.312)
    cool()
    r=SeaStudio((a.w,a.w//2),a.q)
    if a.q>=2:
        from expose import Guard
        r.guard=Guard()
    r.testplates=a.testplates
    print('Opened',time.time()-start,flush=True)
    for s in a.shot or range(11):
        count=DUR[s]
        frames=a.frames or (np.rint(np.linspace(0,count-1,a.count)).astype(int) if a.count>1 else [count//2])
        for f in frames:
            cool()
            now=time.time()
            grab=lambda dt:take(s,(f+.5+dt)/count)
            rgb=r.render(grab,a.time,a.lens,frame=CUT[s]+f,smooth=True)
            mm=bgr8(rgb)
            if a.low:mm=cv2.resize(mm,(min(1080,a.w),min(1080,a.w)//2),interpolation=cv2.INTER_AREA)
            name='%s_%02d_%04d.jpg'%(a.name,s,f)
            writecv(PRE/name,mm,[cv2.IMWRITE_JPEG_QUALITY,97])
            print(name,round(time.time()-now,3),temp(),flush=True)
            pace(4.)
    r.ctx.release()
    print('total',time.time()-start,flush=True)
