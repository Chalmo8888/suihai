"""Units for the study: 1 = the rim radius (18 cm).
Right handed, X right, Y away from viewer, Z up. The physical and miniature
scales meet at a ratio of 20:1 between rim diameter and boat length.
"""
from pathlib import Path
import math, os,sys
import numpy as np
from math import pi,sin,cos,acos,asin,atan2,sqrt,radians,exp,log
SRC=Path(__file__).resolve().parent
DCC=SRC.parent
ROOT=DCC.parent
ART=DCC/'assets'
TMP=ROOT/'工作区'
PRE=TMP/'pre'
SIM=TMP/'sim'
FPS=24.
def sat(x):return max(0.,min(1.,x))
def step(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3.-2.*t)
def blend(a,b,f):return a+(b-a)*f
def normal(a):
    return a/np.maximum(1e-12,np.linalg.norm(a,axis=-1,keepdims=True))
def ry(a):return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
def rx(a):return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
def rz(a):return np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
def xyz(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def vc(x):return np.asarray(x,np.float64)
def hermite(x,pts):
    """Parametric, endpoint interpolating Catmull Rom."""
    pts=np.asarray(pts)
    t=np.minimum(len(pts)-1.000000001,np.maximum(0.,np.asarray(x)*(len(pts)-1)))
    i=t.astype(np.int32)
    f=(t-i)[...,None]
    p0,p1,p2,p3=pts[np.stack((np.maximum(0,i-1),i,i+1,np.minimum(len(pts)-1,i+2)))]
    return p1+0.5*f*(p2-p0+f*(2*p0-5*p1+4*p2-p3+f*(3*(p1-p2)+p3-p0)))
def lattice(shape,orient=1):
    m,n=shape[:2]
    a=np.arange(m*n,dtype=np.int32).reshape((m,n))[:-1,:-1]
    f=np.stack([a,a+1,a+1+n,a+n],axis=-1).reshape(-1,4)
    return f if orient>0 else f[:,::-1]
# The thrown shape. The main body, foot ring, and lip share radii and tangents.
rim=0.908
lipr=.012
# outer from bottom to lip, interior at same sector angles & interpolation
EXT=[[.0,.058],[.17,.058],[.27,.055],[.302,.050],[.306,.043],[.305,.012],[.308,.003],[.314,.0],[.341,.0],[.348,.005],[.3495,.012],[.347,.048],[.351,.060],[.36,.070],[.386,.077],[.414,.086],[.474,.107],[.544,.138],[.613,.180],[.678,.235],[.741,.302],[.798,.379],[.849,.465],[.896,.566],[.939,.678],[.972,.795],[.991,.867],[1.,rim]]
INT=[[0.,.14],[.19,.14],[.268,.14],[.274,.14],[.280,.14],[.286,.14],[.292,.14],[.298,.14],[.303,.14],[.31,.14],[.317,.14],[.325,.1402],[.334,.1405],[.343,.1409],[.367,.142],[.394,.145],[.45,.155],[.519,.176],[.589,.212],[.654,.262],[.716,.322],[.775,.397],[.826,.479],[.873,.576],[.916,.685],[.949,.8],[.968,.872],[.976,rim]]
def profile(t,inner=0):
    return hermite(t,INT if inner else EXT)
def thrown(u,t,inner=0):
    a=2*pi*(u-.25)
    r,h=np.moveaxis(profile(t,inner),-1,0)
    # Small original irregularities shared by each side of the glaze
    d=r*r*(.0013*np.sin(3.*a+2.*h)+.0005*np.sin(5.*a+4.*h)+.00035*np.sin(h*87.+.21*np.sin(a*2)))
    return xyz(np.cos(a)*(r+d),np.sin(a)*(r+d),h+r*r*.00066*np.cos(a*4.0))
def unbroken(n=448,profile_steps=5):
    """Full resolution watertight lathed surface with rounded rim."""
    t=np.linspace(.00001,1.,27*profile_steps+1)
    u=np.linspace(0,1,n+1)
    uu,tt=np.meshgrid(u,t)
    a=thrown(uu,tt,0)
    b=thrown(uu,tt,1)
    arc=np.linspace(0.,pi,13)[1:-1,None,None]
    mid=.5*(a[-1]+b[-1])
    lip=mid+(a[-1]-mid)*np.cos(arc)+vc([0,0,lipr])*np.sin(arc)
    pos=np.vstack((a,lip,b[::-1]))
    # store angle, vertical position, and inside flag
    flag=np.zeros(pos.shape[:-1])
    flag[len(a)+len(arc)//2:,:]=1.
    uv=xyz(u,pos[...,2],flag)
    return pos.reshape(-1,3),lattice(pos.shape),uv.reshape(-1,3)
def foldpattern():
    """Origami panels. Coordinates in units of whole boat length.
    A long keel with a 2-sided beak at either end, folded refolds within.
    """
    panels=[]
    def sheet(verts,side=0,kind=0):
        panels.append((np.array(verts,dtype=float),side,kind))
    for s in (-1,1):
        # front parts of each side, center slightly swollen
        keel=[(-.319,0,-.077),(-.108,.064*s,-.095),(.11,.064*s,-.095),(.319,0,-.077)]
        brim=[(-.5,0,.155),(-.20,.131*s,.099),(0.,.155*s,.094),(.2,.131*s,.099),(.5,0,.155)]
        sheet([keel[0],brim[0],brim[1]],s)
        sheet([keel[0],brim[1],keel[1]],s)
        sheet([brim[1],brim[2],keel[1]],s)
        sheet([keel[1],brim[2],keel[2]],s)
        sheet([keel[2],brim[2],brim[3]],s)
        sheet([keel[2],brim[3],keel[3]],s)
        sheet([keel[3],brim[3],brim[4]],s)
        # the two long origami lapel folds at the central overlap
        sheet([(-.202,.132*s,.100),(0.,.156*s,.096),(.159,.138*s,.100),(-.045,.098*s,-.034)],s,1)
        for p,q in zip(brim,brim[1:]):
            sheet([p,q,(q[0]*.973,q[1]*.945,q[2]-.029),(p[0]*.973,p[1]*.945,p[2]-.029)],s,1)
        for k in [-1,1]:
            sheet([(.32*k,0.,-.074),(.5*k,0.,.154),(.29*k,.07*s,.083),(.151*k,.049*s,-.065)],s,1)
            sheet([(.151*k,.049*s,-.065),(.29*k,.07*s,.083),(.217*k,.023*s,.059)],s,1)
        # central peaked double fold, faceted
        sheet([(-.255,0.,.029),(-.008,-s*.006,.272),(.0,.073*s,-.062)],s,2)
        sheet([(.0,.073*s,-.062),(-.008,-s*.006,.272),(.255,.0,.04)],s,2)
    sheet([(-.319,0.,-.077),(-.108,.064,-.095),(.11,.064,-.095),(.319,0,-.077),(.11,-.064,-.095),(-.108,-.064,-.095)])
    return panels
# Desk and physical trajectory, shared with the fluid solver
H=3.70
edge=-.338
gravity=9.81/.18
release=0
def rigid(t):
    """local-to-world transform for the unbroken rigid body.
    Physical seconds since departure. Rotation about moving centre of mass."""
    cg=vc((0.,0.,.496))
    a0=.194
    w=2.11
    p0=vc((edge,0.,H))+ry(a0)@vc((.336,0.,.496))
    v0=vc((1.96,.06,-.87))
    if t>=0:
        p=p0+v0*t+vc((0.,0.,-.5*gravity*t*t))
        T=ry(a0+w*t)@rx(-.14*t)@rz(-.31*t)
    else:
        # Gradually slip until the rightward tip exceeds the last support.
        f=exp(w/a0*t)
        ang=a0*f
        pivot=vc((.336-.79*(1.-exp(t/.93)),0.,.496))
        T=ry(ang)
        p=vc((edge,0.,H))+T@pivot
    return T,p-T@cg
def touchdown():
    pts=thrown(np.linspace(-.1,.4,96)[None,:],np.linspace(.5,1,400)[:,None]).reshape(-1,3)
    l,h=0.,.6
    for i in range(31):
        t=.5*(l+h)
        T,p=rigid(t)
        v=pts@T[2]+p[2]
        if v.min()<0:h=t
        else:l=t
    return l,pts[v.argmin()]@T.T+p
if __name__=='__main__':
    print(touchdown())
    for t in [-.45,-.27,-.16,-.10,-.03,0,.05,.15,.25,.30,.32,.34]:
        T,p=rigid(t);print(t,p, p+T@vc([0.,0.,rim]))

def readcv(path,flags=1):
    import cv2
    return cv2.imdecode(np.fromfile(str(path),np.uint8),flags)
def writecv(path,img,*opt):
    import cv2
    r=cv2.imencode(Path(path).suffix,img,*opt)
    assert r[0]
    r[1].tofile(str(path))
