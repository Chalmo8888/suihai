"""A/B proof of the pressure response. Advance the same cameras on both passes."""
from lagoon import *
from take import take
from timeline import tag
from expose import Guard
def check(frames,width,samples):
    t=time.monotonic()
    def idle():
        tick=time.monotonic()
        while temp()>81 and time.monotonic()-tick<31.:time.sleep(.4)
    idle()
    r=SeaStudio((width,width//2),0)
    guard=Guard()
    try:
        for s,n in frames:
            idle()
            panel=[]
            for mode,name in [('off','Reference'),('required','Seaway')]:
                r.unsteady=mode
                get=lambda dt:take(s,(n+.5+dt)/DUR[s])
                rgb=r.render(get,2,samples,frame=CUT[s]+n,smooth=True)
                file=PRE/(name+'_'+tag(s,n)+'.jpg')
                image=bgr8(rgb)
                writecv(file,image,[cv2.IMWRITE_JPEG_QUALITY,97])
                panel.append(image)
                guard()
            delta=cv2.absdiff(*panel)
            y,x=np.where(np.max(delta,axis=2)>8)
            if len(x)==0:x,y=[width//2],[width//4]
            h=228;w=780
            cx=int(np.clip(np.median(x),w//2,width-w//2))
            cy=int(np.clip(np.median(y)-23,h//2,width//2-h//2))
            view=np.vstack([im[cy-h//2:cy+h//2,cx-w//2:cx+w//2] for im in panel])
            writecv(PRE/('Compare_'+tag(s,n)+'.jpg'),view,[cv2.IMWRITE_JPEG_QUALITY,98])
            print(tag(s,n),len(x),'changed',int(delta.max()),'crop',cx,cy,'t',round(time.monotonic()-t,2),temp(),flush=True)
    finally:r.ctx.release()
if __name__=='__main__':
    check([(30,0),(30,63),(30,123),(31,71),(27,63),(27,126),(28,65),(28,137),(25,86),(29,36)],1600,4)
