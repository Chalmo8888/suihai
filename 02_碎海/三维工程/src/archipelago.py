"""Rock stacks, broken porcelain and pine on either side of a passage of light."""
from terrain import *
from pine import plant,prototype
from thicket import grove,moss
import argparse
def gate(data,q=0,solo=False):
    lod=min(3,q+2)
    canopy=min(3,q+1)
    tip,ledge=kiln_piece(data,(-11.61,-2.34,-.08),12.21,12.94,0,.32,.289,.036,-.044,1,0,60221,lod,.081)
    print('Wind pine',tip.round(3))
    roost=moss(data,ledge,q)
    plant(data,roost,3.476,canopy,-.132,-.117,1.16)
    if solo:return
    # A smaller tree sweeps out of a seam into the passage.
    root=ledge(.349,.965)
    for k in range(5):
        p=ledge(.286+.061*k/4.,.978)
        crag(data,p-vc([.0,.0,.176]),1.471-.13*k,1.063-.128*k,k+312,.72,1,.67,.162,.61)
    plant(data,root+vec3(.121,.016,.32),1.813,min(2,q+1),.26,.12,1.13,-1,3)
    for k in range(3):
        root=ledge(.817+.051*k,.16)
        plant(data,root,1.134-.237*k,min(1,q+1),.193,-.121,.81,1,k+1)
    tip2,ledge2=kiln_piece(data,(10.612,3.13,-.07),9.426,8.413,2,-.463,.227,-.043,.118,1,1,61452,lod,.104)
    tip2=ledge2(.931,.39)
    for k in range(6):
        a=2.391*k
        crag(data,tip2+vec3(.237*cos(a),.227*sin(a),-.48),.92,.613-.076*cos(a),910+k,.712,1,.788,.291,.892)
    plant(data,tip2,2.079,min(2,q+1),-.217,.037,1.316,1,1)
    for k in range(4):
        root=ledge2(.272+.171*k,.143)
        crag(data,root,1.023+.622*cos(k*4.71),.691,k+513,.651,1,.83,.462,.751)
        if k%2==0:plant(data,root+vec3(-.073,.085,.54),1.193+.11*k,min(1,q+1),.42,-.118,.841,1,k+2)
    # A half-submerged ridge enters at the lower right corner.
    tip3,ledge3=kiln_piece(data,(9.118,-8.613,-.11),11.916,5.273,3,-.342,.318,-.031,.113,1,3,18229,lod,.086)
    for k in range(5):
        root=ledge3(.331+.116*k,.053)
        crag(data,root,1.52,.711,k+451,.78,1,.83,.46,.66)
        if k in [1,3]:plant(data,root+vec3(.0,.0,.628),1.431+.14*k,min(1,q+1),.161,-.02,.85,1,k+1)
def arch(data,q=0):
    rng=np.random.default_rng(194613)
    # Fragments have a glaze side, a coarse through-body face and a real back
    pieces=[
       (-23.19,6.81,12.23,11.73,1,.69,3),
       (-17.54,15.78,6.72,5.648,3,.93,1),
       (-7.113,20.283,6.612,5.391,4,.31,0),
       (17.26,24.736,9.441,5.259,0,-.42,3),
       (26.741,13.844,9.186,7.848,1,-.82,2),
       (-33.628,24.446,12.338,9.177,0,.813,0),
       (17.963,45.766,10.011,7.344,2,-.831,0),
       (37.873,56.382,15.352,14.926,1,-.814,1),
       (-19.179,53.616,11.386,11.003,1,.78,2),
       (-6.141,41.016,5.883,4.112,2,.421,1),
       (13.91,12.483,4.736,2.294,3,-.371,0),
       (37.61,3.111,13.122,17.24,1,-.881,1),
       (27.521,82.519,9.613,8.354,3,.711,0),
       (-37.227,93.331,19.56,18.452,4,1.33,1)]
    for k,(x,y,w,h,shape,a,ink) in enumerate(pieces):
        lod=1+(q>0 and k<6)
        if k==0: x-=6.7;h*=.53
        if k==6:x+=7.478
        if k==4:x+=3.118
        p,edge=kiln_piece(data,(x,y,-.13),w,h,shape,a,rng.uniform(.212,.339),rng.uniform(-.217,.223),
                         rng.uniform(-.26,.264),rng.choice((-1,1)),ink,420+k,lod,rng.uniform(.051,.121))
        if k not in (0,5,7,11):
            p=edge(.923,.531)
            plant(data,p,h*rng.uniform(.173,.397),min(1,q) if k in (1,2,3,6,8,9) else 0,
                  rng.uniform(-.621,.743),rng.uniform(-.221,.21),rng.uniform(.721,1.391),rng.choice((-1,1)),k%4)
def forest(data,q=0):
    rng=np.random.default_rng(73199637)
    def mound(x,y,w,h,seed,near=1,lod=1):
        # A granite peak has attached fingers, weathered lower buttresses,
        # bare vertical faces, vegetation only where a ledge would hold soil.
        groups=[3,5,7][near]
        for k in range(groups):
            d=rng.uniform(.12,.49)*w if k else 0.
            az=2.399963*k+.217*seed
            a,b=x+d*cos(az),y+d*sin(az)
            width=w*(rng.uniform(.226,.633) if k else .943)
            height=h*(rng.uniform(.304,.957) if k else 1.)
            steep=rng.uniform(.231,1.11)
            m=max(0,lod-(1 if k>1 else 0))
            top,p,n=crag(data,(a,b,-.23),width,height,m*391+seed*693+k,rng.uniform(.557,1.236),
                         m,.69 if near==0 else .913,steep,rng.uniform(.317,.74))
            if k<3 and width>1.5 and height>1.6 and (near>0 or y<141. and k<1):
                grove(data,p,n,seed*57+k+395,width,height,1 if q>0 and near>0 else 0)
            if near>0 and k<3:
                if rng.random()<.76:
                    plant(data,top,np.clip(height*.136,.57,2.72),min(near-1,1)*min(q,1),
                          rng.uniform(-.46,.61),rng.uniform(-.19,.14),rng.uniform(.76,1.37),rng.choice((-1,1)),seed%5)
        # A few lesser stacks take the straightness out of the waterline.
        for k in range([0,4,7][near]):
            d=rng.uniform(.307,.67)*w
            a=2.399*k-.071*seed
            if (x+d*cos(a))**2<15.:continue
            top,p,n=crag(data,(x+d*cos(a),y+d*sin(a),-.12),w*rng.uniform(.12,.25),h*rng.uniform(.091,.341),314781+seed*81+k,.687,min(lod,1),.96,.42,.68)
    landmarks=[
      (-19.,-1.,7.7,5.86,2),(-10.1,1.7,6.419,5.244,2),
      (13.962,1.9,6.834,6.738,2),(15.281,-8.17,8.391,3.462,2),
      (11.643,16.61,3.317,1.579,2),(-8.721,19.31,4.671,3.917,2),
      (-25.75,11.5,11.433,12.47,1),(-14.865,26.792,9.611,8.427,1),
      (20.15,21.91,14.04,12.031,1),(16.821,41.49,8.31,6.781,1),
      (-9.017,49.087,9.75,5.17,1),(-3.56,77.493,8.182,5.693,1),
      (32.452,68.47,19.383,23.79,1),(-35.961,52.484,19.697,21.09,1),
      (-50.691,10.66,24.437,31.981,1),(33.28,11.399,12.96,19.313,1),
      (9.836,31.521,2.962,1.924,1),(-3.17,30.147,3.741,2.118,1),
      (-18.51,66.877,18.936,19.944,1),(24.443,98.314,16.77,7.873,1)]
    for k,(x,y,w,h,lvl) in enumerate(landmarks):
        if k==1: x-=4.416;y+=3.74;h*=.516
        if k in (8,9,10,11,12,13,15):h*=.708
        if k in (2,3):x+=2.21;h*=.73
        if k in (6,8,7,9,16,17):w*=.817
        if k==16:x+=5.719
        if k==11:x-=.84
        if k in (2,7,12,13):h*=.817
        if k==9:x+=7.63;h*=.81
        if k==0:x-=4.675;y+=5.141;h*=.54
        if k==8:x+=3.811;y+=4.217
        if k==19:x+=5.23
        lod=(1 if q==0 else 2 if lvl==2 or q>1 else 1)
        mound(x,y,w,h,134+k,lvl,lod)
    for j,(dist,spread) in enumerate([(91.,86.),(146.,125.),(235.,212.),(370.,312.),(517.,416.)]):
        for k in range(-8,9):
            x=k/8.*spread+rng.uniform(-.047,.054)*dist
            y=dist+rng.uniform(-.162,.121)*dist
            if abs(x/y-.171)<.141:continue
            w=rng.uniform(.091,.238)*dist
            h=rng.uniform(.049,.157)*dist
            h*=.272+.641*min(1.,abs(x/y-.161)*2.76)
            mound(x,y,w,h,2234+127*j+k,0,0 if j>1 or q==0 else 1)
            if j<3 and k%2==1:
                crag(data,(x-w*.48,y-w*.29,-.27),w*.43,h*1.23,29476+123*j+k,.484,1,.91,1.186,.493)
def build(q,solo=False):
    t=time.time()
    data=Data()
    gate(data,q,solo)
    print('Gate',data.info(),time.time()-t,flush=True)
    if not solo:
        arch(data,q)
        print('Arch',data.info(),time.time()-t,flush=True)
        forest(data,q)
        print('Terrain',data.info(),time.time()-t,flush=True)
    a,b=data.data()
    assert np.isfinite(a).all() and b.min()>=0 and b.max()<len(a)
    return a,b
def bake(q,solo=False):
    p,f=build(q,solo)
    prefix=('pine' if solo else 'coast')+str(q)
    np.save(ART/(prefix+'v.npy'),p);np.save(ART/(prefix+'i.npy'),f)
    if not solo:
        from shoal import shoal
        shoal(q)
    print(prefix,p.shape,f.shape,p[:,:3].min(0),p[:,:3].max(0),round((p.nbytes+f.nbytes)/1.e6,1),'MB',flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('quality',type=int,nargs='*')
    a.add_argument('--solo',action='store_true')
    b=a.parse_args()
    for q in b.quality or [0]:bake(q,b.solo)
