"""Boundary proof on the rotating water surface and the cove on the far side."""
from timeline import *
import cv2,csv,time
from lens import bgr8
from take import take
from pace import cool_gate,temp
from expose import SeaStudio,Guard
def draw():
    cool_gate(force=True,park=True)
    r=SeaStudio((864,432),0)
    r.guard=Guard()
    before=None;data=[]
    for n in [*range(-15,28),31,36,41,47,54]:
        start=time.monotonic()
        s=24 if n>=0 else 23
        t=n if s==24 else n+DUR[23]
        f=lambda dt:take(s,(t+.5+dt)/DUR[s])
        cool_gate(force=True,park=True)
        bgr=bgr8(r.render(f,2,3,frame=float(CUT[24]+n)))
        g=cv2.cvtColor(bgr,cv2.COLOR_BGR2GRAY)
        assert 16<g.mean()<249.5
        writecv(PRE/(f'Breach_{n+120:04d}.jpg'),bgr,[cv2.IMWRITE_JPEG_QUALITY,97])
        delta=float(cv2.absdiff(g,before).mean()) if before is not None else 0.
        before=g
        data.append([n,float(g.mean()),float(g.std()),delta])
        print('F',n,'luma %.1f contrast %.1f diff %.2f  %.2fs T %d'%(g.mean(),g.std(),delta,time.monotonic()-start,temp()),flush=True)
        r.guard()
        time.sleep(.2)
    r.ctx.release()
    with (TMP/'检查'/'晨光试片.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['出水相对帧','平均亮度','标准差','邻帧亮差']);w.writerows(data)
    print('At the turn',np.round(np.asarray(data)[12:20],3).tolist(),flush=True)
if __name__=='__main__':draw()
