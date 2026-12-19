"""Scoring the room, a fall and the breaking cup. The clock in the room
dilates, so contacts are projected into the timeline using its inverse map.
The pan, attack velocity and approximate mode frequencies of falling chips
are recovered directly from the rigid bodies photographed by Cycles.
"""
from porcelain import *
from sounding import wind
import csv
def soundclock(t):
    j=np.searchsorted(TP,t,side='right')-1
    j=int(np.clip(j,0,len(ROOM)-1))
    s=11+j
    a=.0;h=1.
    for _ in range(18):
        v=.5*(a+h)
        if timefield(s,v)<t:a=v
        else:h=v
    u=.5*(a+h)
    return s,u,T0[s]+(T0[s+1]-T0[s])*u
def project(point,s,u):
    pos,q,f,ap,focus,roll=studio_cam(s,u)
    front=normal(q-pos)
    right=normal(np.cross(front,vc([0.,0.,1.])))
    top=normal(np.cross(right,front))
    ray=point-pos
    z=max(.156,np.dot(ray,front))
    x=np.dot(ray,right)*cos(roll)-np.dot(ray,top)*sin(roll)
    return x*f/(z*18.),np.linalg.norm(ray)
def collisions():
    a=np.load(ART/'shards.npz')
    poses=a['motion']
    dt=float(a['dt']);hit=float(a['impact'])
    hull=a['hull']
    pos=poses[:,:,:,-1].astype('d')
    L=np.max(np.linalg.norm(hull,axis=-1),axis=1)
    impulse=np.diff(pos[:,:,2],n=2,axis=0)/dt+gravity*dt
    bot=np.einsum('knd,nbd->knb',poses[:,:,2,:3],hull).min(2)+pos[:,:,2]
    times=np.arange(1,len(poses)-1)[:,None]*dt
    contact=(bot[1:-1]<.000019)&(times>a['delay'][None,:])&(times<TP[-1]-hit)
    row=[]
    for k,i in zip(*np.nonzero(contact&(impulse>.352))):
        tm=hit+(k+1)*dt
        s,u,sec=soundclock(tm)
        pt=pos[k+1,i].copy();pt[2]=.0
        x,dist=project(pt,s,u)
        row.append((sec,i,s,tm,impulse[k,i]*.18,L[i]*180.,x,dist*.18))
    with (BUS/'落地记录.csv').open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f)
        out.writerow(['全片秒','瓷片','镜头','物理秒','竖直速度增量 米每秒','片心到边缘 毫米','银幕横坐标 ±1','到镜头 米'])
        for data in row:out.writerow([round(a,6) for a in data])
    return row
def tick(b,r,sec,kick,mm,x,dist,dream):
    size=np.clip((mm-5.)/47.,0.,1.)
    velocity=np.clip((kick-.04)/.66,0.,1.)
    # Frequency scales down with the size of each piece. A common glaze
    # and the same stone keep the family of sounds together.
    tone=(4247.-3291.*(size**.69))*r.uniform(.91,1.11)
    pan=.759*np.tanh(x*.937)
    dr=1.34*max(0.,abs(x)-1.)
    level=-42.7+min(1.,velocity**.577)*8.84+size*3.561-min(3.,dist*1.731)-min(6.8,dr)+dream
    rooms={'cedar':.191,'kiln':.319}
    glint(b,r,sec,tone,level-3.5,pan,.113+r.uniform(.062,.317)+size*.19,rooms,10277.,.247,.729)
    # Contact against slate. The second mode dies quickly.
    t=grid(.114)
    w=noise(r,t,217.,12822.,2)*np.exp(-t*196.)
    w+=.571*noise(r,t,693.,4411.)*np.exp(-t*117.)
    w+=1.261*np.sin(TAU*(418.-192.*size)*t+.317)*np.exp(-t*77.)
    b.put(sec-.0006,fade(w,.00046,.026),level-.7,pan,rooms=rooms,window=.026)
    k=r.choice(['ceramic','ceramic','ice','tink'])
    b.take(sec-.0004,k,level-2.397,pan,rooms,speed=(1.261-.693*size)*r.uniform(.731,1.21),
         t0=.0011,dur=.041+r.uniform(.0,.053),lo=387.,hi=9714.,att=.0008,rel=.046)
def grain(b,r,origin,pitch,level,pan,n,qs=1.):
    """Stress cracks. A cluster, a short silence, a second smaller branch."""
    for j in range(n):
        drift=j/(n+.00001)
        at=origin+.201*qs*drift**1.69+r.uniform(.0,.0034)
        L=level-3.43-drift*8.72-(0. if j==0 else r.uniform(.0,6.1))
        t=grid((.097-.072*drift)*qs)
        f=pitch*r.uniform(.39,1.421)
        v=noise(r,t,786.,11308.,2)*np.exp(-t*282./qs)
        v+=filter0(noise(r,t,284.,7941.),f*.791,f*1.046,2)*np.exp(-t*127./qs)
        v+=.56*np.sin(TAU*f*t)*np.exp(-t*179./qs)
        v+=noise(r,t,141.,671.,2)*.81*np.exp(-t*137./qs)
        tpan=pan+r.uniform(-.074,.071)+drift*.142
        b.put(at,fade(v,.00022,.007),L,tpan,rooms={'table':.146,'kiln':.229},window=.028)
    glint(b,r,origin+.004,pitch,level-7.3,pan,.237*qs,{'cedar':.239,'kiln':.39},8617.,.277,.891)
def chamber(b,r):
    # Air in a tall timber room. Daylight through the lattice.
    air(b,'room',.881,6.93,51.,4271.,-41.92,[(54.91,-23.),(55.18,-.2),(57.31,.0),(61.7,-1.),
      (65.23,1.4),(67.133,.0),(72.392,-4.),(75.409,-4.),(76.72,-1.),(79.713,-4.),(80.27,-17.),(80.4,-55.)],spatial=1.147)
    air(b,'trees',.87,12.86,241.,6171.,-44.76,[(55.127,-29.),(56.612,-4.1),(59.21,1.),(62.792,.0),(65.61,-3.),
       (68.6,-5.),(71.61,-3.),(75.421,-11.),(77.73,-6.),(79.23,-12.),(80.273,-35.)],pan=-.317,rooms={'cedar':.77,'kiln':.441})
    # First movement low in the bowl
    b.take(55.128,'ripples',-43.02,.071,{'cedar':.213,'kiln':.212},speed=.779,t0=3.704,dur=3.163,lo=97.,hi=3511.,att=.413,rel=1.563)
    b.take(55.538,'oak2',-43.93,-.119,{'table':.173,'cedar':.409},speed=.395,t0=.013,dur=.366,lo=74.,hi=1877.,att=.024,rel=.197)
    b.take(55.569,'wood',-36.147,-.108,{'table':.11,'cedar':.391},speed=2.363,t0=.005,dur=.275,lo=117.,hi=1984.,att=.005,rel=.121)
    b.take(55.943,'drag',-50.27,-.231,{'cedar':.73},speed=.511,t0=1.295,dur=.441,lo=134.,hi=1272.,att=.102,rel=.142)
    for sec in (56.844,60.562,62.588,63.551,65.239,65.917):
        silk(b,r,sec,r.uniform(-49.3,-44.37),r.uniform(-.39,.29),r.uniform(1.03,3.36),{'cedar':.44,'kiln':.39})
    # Very small rubbing, the foot moves slowly towards the end of the table
    for (at,off,d,l,vel,side) in [(58.182,1.18,.718,-47.37,.517,-.07),(60.689,.113,1.191,-42.1,.489,.073),
            (62.549,.312,.412,-43.11,.736,.219),(63.348,1.696,.849,-41.667,.386,.166),
            (65.342,1.31,.38,-39.2,.518,-.139),(65.584,.26,.963,-35.29,.563,-.133)]:
        b.take(at,'drag',l-5.871,side,{'table':.341,'cedar':.296},speed=vel,t0=off,dur=d,lo=136.,hi=1664.,att=d*.192,rel=d*.358)
        t=grid(d)
        grain0=noise(r,t,118.,1091.,2)
        z=np.sin(pi*t/d)**1.184
        dust=grain0*(1.+.74*watery(r,t,16.14)+.29*watery(r,t,46.8))
        dust+=reson(dust,418,4.81)
        b.put(at,fade(dust*z,.013,.097),l-.361,side,rooms={'table':.417,'cedar':.199})
    b.take(65.791,'oak1',-51.375,-.071,{'cedar':.37,'kiln':.184},speed=.247,t0=.116,dur=.62,lo=138,hi=921,att=.147,rel=.21)
    at=soundclock(.0)[2]
    b.take(at-.009,'wood',-34.717,-.19,{'table':.209,'cedar':.429,'kiln':.246},speed=1.917,t0=.004,dur=.33,lo=81.,hi=2336.,rel=.129)
    b.take(at,'ceramic',-35.63,-.16,{'table':.27,'kiln':.411},speed=.797,t0=.001,dur=.088,lo=319.,hi=5317.,rel=.046)
    glint(b,r,at+.009,657.8,-38.37,-.16,1.681,{'cedar':.49,'hall':.417},5991.,.917,.243)
    b.take(at+.12,'pages',-41.94,-.23,{'cedar':.441},speed=.614,t0=1.968,dur=.537,lo=196.,hi=5227.,att=.027,rel=.28)
    # The table falls away. The ear follows the rim, then one drop.
    air(b,'ripples',.396,17.08,94.,4866.,-34.641,[(64.671,-37.),(66.446,-11.),(68.453,-3.),(69.751,.0),(72.704,1.77),
        (74.217,-2.),(76.479,-5.16),(76.93,-16.),(78.503,-27.)],pan=.279,rooms={'cedar':.25,'kiln':.277,'sea':.113})
    air(b,'lake',.24,14.64,43.,1081.,-33.734,[(66.571,-27.),(68.62,-5.),(70.802,-3.),(72.214,1.73),(73.42,.0),
        (74.39,-6.),(76.82,-12.),(79.81,-9.),(80.312,-42.)],pan=.117,rooms={'pool':.111})
    b.take(68.631,'water0',-34.13,.441,{'cedar':.431,'sea':.293},speed=.356,t0=.269,dur=3.23,lo=81.,hi=2272.,att=.572,rel=1.167)
    b.take(71.872,'water2',-32.64,.232,{'cedar':.37,'pool':.37},speed=.297,t0=1.387,dur=2.54,lo=78.,hi=3373.,att=.536,rel=1.1)
    b.take(72.711,'river',-35.113,.203,{'kiln':.29},speed=.498,t0=4.716,dur=2.971,lo=202.,hi=5174.,att=.677,rel=1.794)
    for j,sec in enumerate([69.03,70.41,71.666,71.79,72.512,72.932,73.181,73.333,73.481,73.522,73.786,74.041,74.54,74.939,75.823,76.346]):
        fr=r.choice([329.,559.,660.,887.,1179.,1320.,1760.])*r.uniform(.961,1.051)
        bead(b,r,sec,fr,(-39.97 if j>6 else -41.78)-r.random()*6.9,r.uniform(-.22,.49),{'sea':.531,'cedar':.231},r.uniform(.092,.184),3)
    # One droplet comes into focus, revealing an upside-down image
    glint(b,r,74.633,1319.33,-38.873,.11,2.57,{'sea':.671,'canyon':.427},4367.,.5,.144,True)
    b.take(73.691,'bell_3_short_r01',-42.9,-.039,{'hall':.7},speed=.685,t0=.0,dur=1.047,lo=961.,hi=5516.,rev=True,att=.746,rel=.092)
    wind(b,r,66.903,6.374,-33.67,.066,2.374)
    wind(b,r,71.667,6.04,-34.378,-.196,.72)
    b.take(75.761,'swish1',-34.112,-.31,{'sea':.379},speed=.351,t0=.018,dur=1.107,lo=52.,hi=3315.,rev=True,att=.49,rel=.287)
    b.take(76.391,'cloth3',-36.741,-.186,{'table':.13,'cedar':.472},speed=.436,t0=.117,dur=1.873,lo=76.,hi=1983.,att=.173,rel=.857)
    wind(b,r,76.214,4.246,-29.371,.071,1.33)
    b.take(78.032,'swish2',-27.593,.11,{'cedar':.219},speed=.268,t0=.069,dur=2.391,lo=37.,hi=3692.,rev=True,att=1.12,rel=.202)
    b.take(79.04,'ceramic',-35.887,-.049,{'table':.167},speed=.181,t0=.011,dur=1.289,lo=57.,hi=4677.,rev=True,att=.967,rel=.117)
    b.take(79.27,'falls',-33.373,.162,speed=.463,t0=12.391,dur=1.137,lo=56.,hi=991.,att=.937,rel=.133)

def fracture(b,r):
    # One note on the slate, followed by a sudden collapse of the air in the
    # room. The actual crack clock is accelerated only *after* this silence.
    at=T0[18]
    chamber0={'table':.133,'cedar':.243,'kiln':.184}
    b.take(at-.001,'ceramic',-23.837,.034,chamber0,speed=.946,t0=.0,dur=.092,lo=117.,hi=9469.,rel=.061)
    b.take(at+.002,'wood',-28.835,.013,{'cedar':.299},speed=1.718,t0=.004,dur=.164,lo=78.,hi=2774.,rel=.129)
    glint(b,r,at+.001,684.3,-24.516,.019,1.061,chamber0,9467.,.911,.57)
    glint(b,r,at+.004,1952.19,-30.961,.089,.769,{'cedar':.134},5668.,.21,.417)
    fall(b,at+.001,43.67,-24.812,high=1442.,d=.549,power=11.54)
    b.take(at+.002,'drum',-30.29,.0,{'table':.153},speed=.836,t0=.119,dur=.183,lo=51.,hi=383.,rel=.136)
    # From a low, invisible hinge into the first hairline fracture on P18.
    for a,p,l,side,n,qs in [
        (81.278,1148.,-38.21,-.23,4,.361),
        (81.428,983.,-34.61,-.21,7,.521),
        (81.739,649.,-31.093,-.167,8,1.37),
        (81.783,961.,-34.74,-.146,10,.449),
        (82.009,1741.,-36.132,-.07,3,.582),
        (82.233,2176.,-33.93,-.042,5,.527),
        (82.327,2112.,-28.71,.034,13,.856),
        (82.45,698.,-29.41,.187,21,1.431),
        (82.732,1377.,-31.681,.261,6,.818),
        (83.095,1046.,-32.042,.217,9,.937),
        (83.319,712.,-27.173,.3,15,1.171)]:
        grain(b,r,a,p,l,side,n,qs)
    b.take(81.248,'crumple',-37.87,-.29,{'table':.169,'kiln':.21},speed=.412,t0=.359,dur=.693,lo=137.,hi=5212.,att=.051,rel=.293)
    b.take(81.586,'torn',-29.921,-.183,{'table':.194,'cedar':.373},speed=.173,t0=.06,dur=1.531,lo=131.,hi=5172.,att=.166,rel=.729)
    b.take(82.221,'ice',-38.879,.21,{'table':.24,'hall':.234},speed=.287,t0=.008,dur=.786,lo=941.,hi=7193.,att=.039,rel=.276)
    b.take(82.133,'glass',-40.199,.073,{'kiln':.29},speed=.224,t0=.091,dur=1.377,lo=97.,hi=2886.,rev=True,att=.919,rel=.066)
    fall(b,81.732,38.889,-33.823,high=633.,d=1.437,power=3.713)
    fall(b,82.321,43.695,-31.483,high=1171.,d=1.881,power=2.561)
    # Let the first layer come apart very slowly, then allow increasingly
    # close-shaded ceramic rather than a single glass crash.
    def throw(when,key,L,pan,speed,offset,d,hp,lp):
        b.take(when,key,L-({"glass":3.64,"ice":3.5,"tink":4.1,"ceramic":.64}[key]),pan,{'cedar':.217,'kiln':.311,'hall':.119},speed=speed,t0=offset,dur=d,lo=hp,hi=lp,att=.00197,rel=min(.41,d*.54))
    for args in [
        (83.516,'ceramic',-27.717,-.17,.437,.001,1.391,71.,6493.),
        (83.601,'glass',-29.338,.112,.461,.0,1.429,471.,7541.),
        (83.732,'ice',-35.811,.376,.197,.111,1.77,279.,3894.),
        (84.274,'ceramic',-34.84,-.253,.769,.152,.413,292.,7721.),
        (85.292,'tink',-32.411,-.242,.361,.094,.745,121.,7319.),
        (85.583,'ice',-30.178,.136,.53,.008,.611,317.,7911.),
        (86.117,'ceramic',-33.936,.171,.813,.187,.537,219.,7187.),
        (86.873,'ceramic',-32.872,.361,.324,.105,1.013,141.,5812.),
        (87.514,'glass',-28.211,-.366,.312,.001,1.936,180.,7119.),
        (87.774,'ceramic',-29.177,-.141,.683,.0,.93,172.,7342.),
        (88.693,'ice',-32.511,.231,.811,.094,.463,791.,7393.),
        (89.372,'tink',-34.187,.129,.523,.418,.54,197.,5818.),
        (90.146,'ceramic',-32.331,.446,.918,.114,.339,193.,7931.),
        (91.019,'ceramic',-25.91,-.211,.982,.0,1.121,71.,9781.),
        (91.067,'glass',-27.223,.232,.671,.001,1.31,293.,8533.),
        (91.263,'ice',-30.37,-.49,.474,.054,.911,237.,7713.),
        (92.741,'ceramic',-30.473,-.212,.483,.093,.81,273.,7514.),
        (93.117,'tink',-31.731,.431,.329,.113,1.131,214.,5217.),
        (94.551,'ceramic',-34.63,-.04,.261,.091,.977,133.,3471.)]:
        throw(*args)
    for u,side,key,l,d in [(83.554,-.02,36.714,-23.187,2.891),(85.573,-.13,48.83,-28.959,1.917),(87.514,.17,36.714,-25.019,1.91),
            (89.28,-.1,43.65,-31.831,1.219),(91.011,.0,32.707,-22.781,3.21),(93.277,.11,48.999,-31.384,1.914)]:
        fall(b,u,key,l,pan=side,high=1439.,d=d,power=5.674/d)
        b.take(u,'wood',l-7.92,side,{'cedar':.371,'kiln':.316},speed=r.uniform(.731,1.246),t0=.001,dur=.682,lo=43.,hi=1271.,rel=.264)
    for i,at in enumerate([83.51,83.573,83.941,84.139,84.711,85.41,86.436,87.511,88.273,88.371,89.71,91.057,91.339]):
        grain(b,r,at,r.uniform(643.,2138.),r.uniform(-41.62,-33.021),r.uniform(-.37,.48),r.integers(3,16),r.uniform(.58,1.9))
    # Map the gravity simulation to sound. Put distant impacts under the
    # water as soon as the camera moves with a single piece of the pine.
    rows=collisions()
    for sec,i,s,tm,impulse,mm,x,dist in rows:
        ride=float(np.interp(sec,[83.5,85.,87.51,89.93,91.023,94.43,94.72,96.27,97.8,98.],
                             [.0,.9,1.71,1.39,3.181,.0,-6.317,-11.39,-22.51,-39.]))
        tick(b,r,sec,impulse,mm,x,dist,ride)
    print(len(rows),'projected contacts')
def curtain(b,r):
    # The fountain first breaks its own surface on the right hand side.
    air(b,'room',.711,17.034,67.,2531.,-43.61,[(81.05,-35.),(82.68,1.),(85.332,-2.),(90.374,-2.61),(94.367,.0),(96.719,-24.)],spatial=.84)
    air(b,'water1',.223,.236,66.,1591.,-33.33,[(82.901,-33.),(84.673,-.531),(85.63,.0),(88.11,1.),(91.017,-3.72),(93.08,-3.),(95.93,-36.)],pan=.167,rooms={'pool':.223,'kiln':.26})
    air(b,'river',.381,10.93,194.,4213.,-31.71,[(83.819,-27.),(85.27,-7.),(86.714,-5.),(87.522,-.87),(90.43,1.61),(91.733,1.95),
        (93.313,.0),(94.519,-4.),(95.687,-13.),(97.76,-40.)],pan=.15,spatial=1.19,rooms={'cedar':.161,'sea':.147})
    air(b,'falls',.493,26.711,63.,521.,-31.43,[(84.729,-29.),(87.31,-1.33),(90.47,-3.),(91.21,.0),(93.41,.0),(94.331,-3.),(96.921,-22.)],spatial=.86)
    air(b,'ripples',.593,21.393,152.,3819.,-32.239,[(85.611,-32.),(87.541,.0),(89.761,1.81),(91.31,-.323),(93.04,-.5),(94.61,-5.11),(96.932,-37.)],pan=-.213,spatial=1.031,rooms={'hall':.19})
    b.take(83.288,'water0',-32.415,.248,{'kiln':.472},speed=.29,t0=.077,dur=2.76,lo=128.,hi=2391.,att=.359,rel=1.137)
    b.take(85.328,'water2',-29.171,.197,{'kiln':.328,'pool':.24},speed=.38,t0=.017,dur=3.149,lo=102.,hi=3589.,att=.184,rel=1.17)
    b.take(87.382,'water1',-27.811,.321,{'kiln':.427},speed=.66,t0=.118,dur=1.928,lo=138.,hi=6217.,att=.171,rel=.7)
    b.take(88.439,'lake',-27.473,.213,{'kiln':.361},speed=.574,t0=17.749,dur=2.631,lo=85.,hi=5321.,att=1.223,rel=.872)
    b.take(90.91,'water0',-25.461,.15,{'kiln':.319},speed=.629,t0=.019,dur=2.763,lo=92.,hi=7518.,att=.136,rel=1.356)
    b.take(91.127,'water2',-27.145,-.306,{'kiln':.213,'hall':.167},speed=.872,t0=.119,dur=3.1,lo=137.,hi=6047.,att=.08,rel=1.314)
    b.take(92.703,'water1',-29.712,.314,{'kiln':.244},speed=.794,t0=.479,dur=2.57,lo=83.,hi=5718.,att=.771,rel=.962)
    for sec in [85.77,86.12,86.839,87.933,88.694,88.711,89.933,90.883,91.071,91.873,91.921,92.58,93.41,93.792,94.087,94.471,95.67]:
        bead(b,r,sec,r.uniform(381.,1220.),r.uniform(-41.211,-34.762),r.uniform(-.38,.57),{'kiln':.349,'sea':.19},r.uniform(.119,.281),4)
    for k,sec,dur,L,side,speed,start in [('swish1',83.163,.737,-35.697,-.27,.511,.067),('swish2',86.914,1.116,-33.551,.43,.463,.047),
            ('swish2',89.611,.941,-32.71,-.423,.523,.013),('swish1',90.311,.908,-30.003,.416,.537,.036),
            ('swish1',92.361,1.291,-33.24,-.297,.377,.086),('swish2',93.919,1.051,-32.371,.17,.536,.016)]:
        a=sample(k,speed,start,dur,79.,3617.,True,True,2,.147,.271)
        pan=side*np.linspace(1.,-1.,len(a),dtype='f')
        b.put(sec,a,L,pan,rooms={'cedar':.19,'kiln':.279})
    b.take(94.183,'submersion',-32.721,.073,{'pool':.274},speed=.474,t0=13.77,dur=6.187,lo=91.,hi=2156.,att=1.221,rel=1.31)
    b.take(94.711,'ceramic',-37.14,.091,{'sea':.471,'canyon':.287},speed=.157,t0=.008,dur=2.97,lo=61.,hi=2561.,rel=1.172,att=.21,rev=True)
    b.take(96.199,'swish1',-30.812,.02,{'pool':.071},speed=.312,t0=.084,dur=1.781,lo=47.,hi=1593.,att=1.29,rel=.16,rev=True)
    b.take(96.971,'crumple',-35.971,.208,{'table':.41},speed=.39,t0=.741,dur=1.114,lo=137.,hi=3121.,rel=.28,att=.321)
def main():
    r=np.random.default_rng(31918)
    b=Desk()
    print('release',soundclock(.0),'impact',soundclock(TP[7]))
    chamber(b,r)
    fracture(b,r)
    curtain(b,r)
    a=b.finish()
    a*=veil([0.,79.812,80.38,80.47,80.501,80.661,80.947,81.163,81.286,82.811,83.51,94.49,95.21,97.5,99.,101.2],
            [.0,.0,-5.681,-8.74,.0,.0,-17.271,-24.,.0,.0,-.41,-.19,-2.1,-.7,-8.,-81.])[:,None]
    b.record('坠瓷')
if __name__=='__main__':main()
