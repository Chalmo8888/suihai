"""Offline 48 kHz / 24 bit print master. Gains and side chains are shared
across the two stems, so unity-gain digital recombination is bit-exact.
"""
from orchard import *
import pyloudnorm as pyln
import csv
from math import log
FX={'夜航':-4.10,'纸墨':1.43,'回声':-.88,'松风':-2.41,'坠瓷':-.89}
MX={'长弓':-2.14,'折弦':1.18,'越山':-.27,'鼓涌':.37}
SCORE=TRACKS/'碎海　原声配乐.wav'
PRINT=TRACKS/'碎海　终混.wav'
def ride(points):
    return veil(*zip(*points))
def correction(name):
    # Anticipation, the near-silent room and the last six pen lifts.
    d={
    '夜航':[(.0,.68),(9.,.74),(12.,.02),(32.,-.16),(39.,.3),(46.,.13),(47.9,.43),(49.1,.02),(54.,1.29)],
    '松风':[(98.,.22),(104.,.81),(108.,.19),(125.,1.11),(134.,.29),(142.,.52),(146.,.19),(151.,.31),(154.,-.47)],
    '回声':[(0.,.61),(24.,-.05),(54.,.11),(61.,.39),(67.,.39),(74.,.11),(90.,-.29),(140.,.0),(142.,.58)],
    '坠瓷':[(55.,1.91),(57.,1.77),(68.,1.11),(71.,.32),(77.,.61),(79.7,.56),(80.52,.32),(81.07,1.431),(82.,.68),(84.,.29),(87.,-.08),(92.,-.47),(94.57,.34),(98.,.216)],
    '纸墨':[(0.,.311),(5.552,.13),(144.,.5),(147.,1.24),(150.,.87),(153.,1.12),(153.78,.21),(155.,.08),(155.62,.0),(156.,.11)],
    '长弓':[(0.,.04),(11.,-.36),(26.,.17),(43.,-.14),(49.,.18),(68.,.09),(76.,.14),(88.,-.48),(93.,-.49),(106.,.44),(115.,.08),(127.,-.35),(133.,-.48),(138.,-.22),(142.,.07)],
    '越山':[(6.,.17),(19.,.34),(24.,.49),(31.,.11),(42.,.24),(47.,-.27),(49.,.36),(65.,.08),(81.,.08),(93.,-.18),(96.,.0),(113.,.59),(129.,.23),(137.,.16),(139.,.0)],
    '鼓涌':[(0.,.44),(40.,.18),(44.,.57),(47.,.38),(76.,.16),(88.,.21),(98.,.29),(111.,.14),(119.,-.33),(135.,.13),(139.,.41)],
    '折弦':[(.0,.05),(9.,.23),(17.,.48),(33.,.36),(43.,-.13),(48.,.52),(63.,.14),(79.,.44),(91.,.24),(98.,.0),(111.,.06),(125.,.67),(139.,.17),(146.,.7)]}
    return ride(d[name])
def bell(x,f,Q,level):
    # Constant-Q peaking eq 
    A=10.**(level/40.)
    w=2.*pi*f/SR
    k=np.sin(w)/(2*Q)
    b=[1.+k*A,-2.*np.cos(w),1.-k*A]
    a=[1.+k/A,-2.*np.cos(w),1.-k/A]
    return sig.lfilter(b,a,x,axis=0).astype('f')
def combine(group):
    out=np.zeros((ticks(END),2),'f')
    for key,level in group.items():
        w=readbus(key)
        w*=db(level)*correction(key)[:,None]
        if key=='长弓':w=bell(w,346.,.857,-.73)
        if key=='鼓涌':w=bell(w,94.,1.28,.37)
        if key=='坠瓷':w=bell(w,3381.,.96,-.58)
        if key=='夜航':w=bell(w,1278.,.743,-.37)
        if key=='纸墨':w=bell(w,4730.,.96,-.34)
        out+=w
        del w
    if '长弓' in group:
        out=bell(out,8457.,.612,.773)
        out=bell(out,150.,.766,.257)
    else:
        out=bell(out,119.,.869,.31)
    out=filter0(out,21.,None,2)
    # Narrow only the lowest side energy for small speakers; no crossover
    # in the mono fold-down.
    side=sig.sosfiltfilt(sig.butter(2,84.,fs=SR,output='sos'),(out[:,0]-out[:,1])*.5)*.734
    out[:,0]-=side;out[:,1]+=side
    return out
N=SR//1000
def expand(g,n):return np.interp(np.arange(n,dtype='f')/N-(.5-.5/N),np.arange(len(g)),g).astype('f')
def comp(x):
    # Linked channels, .065 second average and an 8.6 dB soft knee,
    # with a very low 1.2:1 ratio at the top.
    a=np.mean(x.reshape(-1,N*2)**2,axis=1)
    a=ndi.uniform_filter1d(a,65)
    k=dB(np.sqrt(np.maximum(a,1.e-13)))+22.51
    z=np.where(k>4.3,k,np.clip(k+4.3,.0,8.6)**2/17.2)/6.
    z=ndi.maximum_filter1d(z,119,origin=32)
    z=ndi.gaussian_filter1d(z,38.)
    print('Dynamics dB max, average',np.max(z),np.mean(z),flush=True)
    return expand(db(-z),len(x))
def intersample(x):
    # Evaluate peaks in the reconstructed signal with a VHQ 4x polyphase
    # interpolator, discarding guard intervals on either side of each block.
    out=[]
    for i in range(0,len(x),SR*5):
        j=min(len(x),i+5*SR)
        a=max(0,i-2048);b=min(len(x),j+2048)
        q=soxr.resample(x[a:b],SR,4*SR,quality='VHQ')[(i-a)*4:(j-a)*4]
        out.append(np.max(np.abs(q.reshape(-1,4*N*2)),axis=1))
    return np.concatenate(out)
def safeguard(x,target):
    met=pyln.Meter(SR)
    l0=met.integrated_loudness(x)
    gain=float(db(target-l0))
    m=intersample(x)*gain
    # At most a handful of dB reduction on isolated transients, 3 ms attack.
    req=np.maximum(0.,dB(m)+1.73)
    fast=ndi.maximum_filter1d(req,13,origin=2)
    req1=np.maximum(ndi.uniform_filter1d(fast,5),req)
    req2=ndi.maximum_filter1d(req,54,origin=20)
    relax=sig.lfilter([.020615],[1.,-.979385],req2)
    z=np.maximum(req1,.917*relax)
    z=np.maximum(z,ndi.gaussian_filter1d(z,1.831))
    print('Normalisation dB %.2f, limit %.2f dB for %.2f seconds'%(target-l0,np.max(z),np.count_nonzero(z>.025)*.001),flush=True)
    return expand(db(-z)*gain,len(x))
def checks(x,tag):
    m=pyln.Meter(SR).integrated_loudness(x)
    r=np.corrcoef(x[:,0],x[:,1])[0,1]
    p=float(dB(np.max(intersample(x))))
    assert np.isfinite(x).all() and p<=-1.45 and abs(m+16.6)<.37
    print(tag,"%.2f LUFS, %.2f dBTP, %.3f L/R"%(m,p,r),flush=True)
    return dict(integrated=round(float(m),3),peak=round(p,3),lr=round(float(r),4))
# Explicit TPDF dither and rounding to the 24-bit lattice, without a
# persistent noise floor during digital black.
def quant(x,seed):
    assert peak(x)<.999
    r=np.random.default_rng(seed)
    out=np.zeros(x.shape,np.int32)
    for j in range(0,len(x),SR*4):
        q=x[j:j+SR*4].astype('d')
        g=r.random(q.shape)-r.random(q.shape)
        g*=np.minimum(1.,np.abs(q)*2097152.)
        out[j:j+len(q)]=np.rint(q*8388608.+g).astype(np.int32)
    return out
def storeprint(p,q):
    assert q.min()>=-8388608 and q.max()<8388608
    sf.write(p,q*256,SR,subtype='PCM_24')
    print(p.name, len(q),flush=True)
def album(mx):
    # End the separate score on the reverb tail of the guqin.
    mx=fade(mx[ticks(2.48):ticks(152.68)],.17,1.714)
    mx*=comp(mx)[:,None]
    mx*=safeguard(mx,-16.50)[:,None]
    r=checks(mx,'Album')
    storeprint(SCORE,quant(mx,7241423))
    return r
def mix():
    mx=combine(MX)
    data={'album':album(mx)}
    fx=combine(FX)
    # Small broad fader rides, no artificial room tone under the strike.
    dyn=ride([(0.,.664),(5.,.68),(9.,.2),(12.9,.07),(33.,.03),(44.,-.09),(48.,.03),
      (51.,.42),(55.,.47),(56.52,1.03),(59.,1.28),(63.,.84),(69.,.41),(73.,.29),(79.,.14),
      (80.42,.28),(82.,.47),(84.,.08),(91.,-.07),(95.,.14),(102.,.11),(108.,.36),(112.,.39),
      (116.,.31),(119.,.05),(124.,-.12),(132.,-.06),(138.1,.0),(142.,.28),(146.,1.23),
      (149.,1.1),(152.,.96),(153.86,.5),(155.6,.21),(157.,.11),(157.96,-4.),(158.47,-94.)])
    dyn*=comp(mx+fx)
    dyn*=safeguard(times(mx+fx,dyn),-16.6)
    mx=quant(times(mx,dyn),45934);fx=quant(times(fx,dyn),76936)
    storeprint(STEMS/'音乐.wav',mx)
    storeprint(STEMS/'音效.wav',fx)
    del dyn
    q=mx+fx
    storeprint(PRINT,q)
    del mx,fx
    data['film']=checks(q.astype('f')/8388608.,'Film')
    a,sr=sf.read(PRINT,dtype='int32')
    assert sr==48000 and (a%256==0).all() and (a//256==q).all()
    for name in ('音乐','音效'):
        b,sr=sf.read(STEMS/(name+'.wav'),dtype='int32')
        assert sr==48000
        a-=b
    assert np.count_nonzero(a)==0
    print('24-bit null test PASSED')
    (BUS/'console.json').write_text(json.dumps(data,indent=2),encoding='utf8')
if __name__=='__main__':mix()
