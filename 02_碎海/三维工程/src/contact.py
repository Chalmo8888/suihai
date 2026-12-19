"""Contact print for director's review of shot continuity."""
from world import *
import cv2,argparse
cv2.setNumThreads(3)
def sheet(files,width=378,cols=3,label=True):
    h=width//2
    rows=(len(files)+cols-1)//cols
    x=np.zeros((rows*(h+2),cols*(width+2),3),np.uint8)
    for i,p in enumerate(files):
        im=readcv(p)
        if im is None:continue
        im=cv2.resize(im,(width,h),interpolation=3)
        if label:
            cv2.putText(im,p.stem[-10:],(9,h-7),0,.426,(13,14,18),3,cv2.LINE_AA)
            cv2.putText(im,p.stem[-10:],(9,h-7),0,.426,(225,242,244),1,cv2.LINE_AA)
        r=i//cols*(h+2);s=i%cols*(width+2)
        x[r:r+h,s:s+width]=im
    return x
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('pat')
    a.add_argument('--width',type=int,default=378)
    a.add_argument('--cols',type=int,default=3)
    a.add_argument('--start',type=int,default=0)
    a.add_argument('--end',type=int,default=None)
    a.add_argument('--dest',type=str,default='contact')
    args=a.parse_args()
    A=sheet(sorted(PRE.glob(args.pat))[args.start:args.end],args.width,args.cols)
    writecv(PRE/(args.dest+'.jpg'),A,[cv2.IMWRITE_JPEG_QUALITY,94])
