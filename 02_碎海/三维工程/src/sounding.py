"""Storm sound design. The horizon of the mix is deliberately low, occasionally
broken by splashes at the lens. The three flashes are timed from take.py.
"""
from porcelain import *

def wind(b,r,start,dur,level,pan,rush=1.,tower=False):
    """Side wind, including a little of the sound across a paper fold."""
    t=grid(dur)
    e=watery(r,t,1.13)
    w=noise(r,t,41.,251.,2)
    tone=filter0(w,73.,211.,2)
    gust=(1.+.41*e+.11*watery(r,t,4.21))
    h=watery(r,t,.692)
    tilt=1.+.63*h+.13*watery(r,t,7.7)
    x=noise(r,t,213.,1306.,1)*.477
    x+=reson(x,371./rush,6.31)*.921+reson(x,617./rush,4.37)*.262
    x+=.093*noise(r,t,1228.,7204.,2)
    v=(x*tilt+.31*tone+1.081*w)*gust
    if tower:
        z=268./rush
        p=z*(1.+.042*watery(r,t,1.83)+.017*watery(r,t,7.3))
        y=np.sin(TAU*np.mod(np.cumsum(p,dtype='d')/SR,1.)).astype('f')
        v+=.146*tilt*y*smooth(h,-.371,.86)+.449*reson(w,z,9.17)
    v*=np.sin(pi*t/dur)**1.28
    b.put(start,fade(v,.23,.28),level,pan+.31*watery(r,t,.41),rooms={'sea':.174} if tower else None)

def comb(b,r,at,level,side,vel,n,weight=1.,free=False):
    """A crest passes the listener, then finer droplets arrive behind it."""
    key=['water0','water1','water2'][n%3]
    spaces={'sea':.214}
    an=[.07,.18,.092][n%3]
    w=sample(key,vel,.006,dur=1.818/vel,lo=77.,hi=12341.,rel=.779/vel)
    t=stamp(len(w))*vel
    b.put(at-an/vel,w,level-1.33,side*(1.-1.51*smooth(t,.024,1.13)),rooms=spaces)
    tk=[7.51,19.148,21.068,29.75,35.186,5.201,11.53,2.136][n%8]
    # Foam successively crosses both sides of the microphone
    d=.735/vel
    w=sample('lake',vel*.823,max(0.,tk-.579),dur=d+1.47/vel,lo=79.,hi=9521.,att=d,rel=d*1.318)
    t=stamp(len(w))
    b.put(at-d,w,level-.317,-side*(smooth(t,d*.481,d*1.663)-.35),spatial=1.181)
    # Low, soft front under the hiss
    t=grid(2.702/vel)
    u=t*vel
    z=watery(r,t,8.7)
    rumble=noise(r,t,39.,193./max(.63,weight))+.232*noise(r,t,295.,1483.)
    rumble*=np.exp(-sq((u-.79)/.536))*(1.+z*.316)
    b.put(at-.875/vel,rumble,level-1.13+1.38*(weight-1.),side*.33)
    if free:return
    t=grid(1.91/vel);q=t*vel
    for sign in (-1,1):
        s=noise(r,t,1786.,10951.)+.74*noise(r,t,383.,1576.)
        a=s*(1.+.478*watery(r,t,11.93)+.297*watery(r,t,49.31))
        y=1.-smooth(q,.127,1.491)
        b.put(at-.14/vel+.046*sign,fade(a*y,.166/vel,.38),level-11.73,sign*.681)
    for i in range(3+n%4):
        sec=at+r.uniform(.032,.68)/vel
        bead(b,r,sec,vel*r.uniform(629,2143),level-r.uniform(15.3,21.8),r.uniform(-.68,.68),d=r.uniform(.079,.193),count=1)

def thunder(b,r,sec,level,side=-.23,dur=5.,light=False):
    """Sum the staggered pressure fronts of a long channel. No stock thunder."""
    space={'canyon':.35,'sea':.226}
    for j in range(3):
        t=grid(dur*(1.126 if j==0 else r.uniform(.59,1.)))
        frac=t/t[-1]
        imp=np.zeros_like(t)
        for i in range(82):
            c=(r.random()**1.87)*.914
            s=r.uniform(.0017,.0734)*(.463+2.*c)
            j0=max(0,int((c-3.*s)*len(t)))
            j1=min(len(t),int((c+3.*s)*len(t)))
            imp[j0:j1]+=r.uniform(.66,1.34)*np.exp(-sq((frac[j0:j1]-c)/s))
        amp=imp*(.496+2.19*frac)*np.exp(-frac*1.313)
        x=noise(r,t,27.,113.,3)*(.838+.242*watery(r,t,9.3))
        y=noise(r,t,97.,471.,3)
        x+=y*(.11+.417*np.exp(-t*1.447))
        x+=noise(r,t,556.,2973.,2)*.167*np.exp(-t*4.28)
        x=filter0(np.tanh(x*.716),25.,2391.)
        x*=amp*smooth(frac,1.,.511)
        b.put(sec+j*.123,fade(x,.048 if light else .011,.113),level-2.448-j*.63,side*.369+[0.,-.63,.617][j],rooms={'sea':.111})
    if light:return
    for j,(dt,amp) in enumerate([(0.,.0),(.041,-4.837),(.178,-4.71),(.281,-2.379),(.491,-6.968)]):
        t=grid(.841)
        a=noise(r,t,478.,3214.)*.417+noise(r,t,163.,966.)*.537
        a+=noise(r,t,6827.,13919.)*.21
        a*=np.exp(-t*22.7)
        a+=noise(r,t,53.,412.,2)*np.exp(-t*9.266)
        b.put(sec+dt,fade(a,.00083,.193),level+amp,side+r.uniform(-.167,.167),rooms=space)
    b.take(sec-.004,'torn',level-2.717,side,space,speed=.317,t0=.101,dur=.592,lo=47.,hi=8467.,rel=.274)
    b.take(sec+.011,'wood',level-2.281,side,space,speed=.646,t0=.0,dur=.983,lo=37.,hi=2261.,rel=.439)
    fall(b,sec+.016,32.7,level-1.07,pan=side*.16,high=1724,d=.931,power=5.47)
def intro(b,r):
    # The sea begins as the resonant underside of the brush strokes.
    air(b,'surge',.441,17.794,48.,811.,-37.5,[(2.2,-28.),(4.91,-6.75),(6.451,1.),(7.162,-3.),(9.424,1.),(11.27,2.),(13.8,-7.),(15.,-40.)])
    air(b,'ripples',.461,6.915,217.,3271.,-39.8,[(4.36,-35.),(6.29,-5.),(7.18,.0),(10.19,-2.),(11.422,2.),(13.33,-29.)],pan=-.117,rooms={'sea':.207})
    b.take(4.49,'pages',-40.373,.145,{'table':.311,'sea':.179},speed=.312,t0=.3,dur=2.182,lo=93.,hi=1617.,rev=True,att=.71,rel=.437)
    b.take(5.58,'swish1',-35.55,-.109,{'sea':.417},speed=.311,t0=.03,dur=1.41,rev=True,lo=67.,hi=1154.,att=.67,rel=.38)
    # First barely audible drip. The same scale of sound returns at 108.5.
    bead(b,r,6.958,643.,-32.633,.023,{'kiln':.291,'sea':.433},.412,3)
    b.take(6.952,'water1',-36.38,-.096,{'sea':.312},speed=.687,t0=1.47,dur=.873,lo=336.,hi=5116.,rel=.279)
    for at,pitch,level,pan in [(7.813,512,-39.68,.112),(8.523,1541,-43.,-.122),(8.937,1273,-39.41,-.22),(9.743,737,-41.07,.171),
                               (10.534,1334,-37.93,-.27),(10.813,774,-40.74,.171),(11.148,1867,-42.88,-.071),(11.816,968,-36.55,.242)]:
        bead(b,r,at,pitch,level,pan,{'kiln':.255},.14,3)
    for at,p in ((7.481,-.119),(8.62,.092),(10.169,-.19),(10.832,.2),(11.481,.18)):
        silk(b,r,at,r.uniform(-44.,-40.),p,r.uniform(1.03,2.29),{'table':.336,'sea':.229})
    wind(b,r,7.31,6.4,-34.18,.27,1.732)
    b.take(9.67,'flag',-41.62,-.21,{'sea':.271},speed=.623,t0=8.41,dur=4.18,lo=169.,hi=4096.,att=1.7,rel=.92)
    # Isolated flecks move with the camera pull back
    b.take(11.416,'river',-36.62,-.181,speed=.876,t0=21.29,dur=2.381,lo=662.,hi=8741.,att=.854,rel=.76)
    comb(b,r,12.422,-30.22,.313,.741,4,.8)

def storm(b,r):
    # Low storm, moving peaks and two much closer sheets of rain.
    air(b,'falls',.813,3.62,37.,623.,-29.61,[(7.042,-31.),(11.8,-12.),(13.83,-4.),(19.,2.),(23.82,-3.92),(25.61,-6.),
          (29.13,.0),(32.,-3.),(34.11,.0),(36.3,-4.),(39.86,-1.5),(43.76,-6.),(44.61,-.22),(46.82,.5),(48.51,-1.),(49.6,-27.),(51.121,-48.)],spatial=.61)
    air(b,'surge',.766,1.183,61.,6911.,-27.17,[(10.411,-35.),(12.87,-1.),(15.513,.55),(17.07,-3.),
            (18.335,-1.),(18.843,-13.),(19.339,-9.),(20.381,.0),(22.612,1.5),(23.948,-4.),(25.53,-6.7),(27.743,-1.),
            (29.335,2.),(31.318,.0),(33.079,-3.29),(35.39,-4.87),(36.243,-7.),(38.38,.0),
            (40.59,-4.),(43.29,-5.),(44.76,1.),(47.26,-1.),(48.41,-8.),(49.291,-27.),(50.321,-48.)],spatial=1.061)
    air(b,'rain',.929,1.21,743.,11473.,-33.61,[(9.48,-36.),(12.937,-3.),(14.973,-1.),(16.83,2.),(18.412,.0),
        (18.95,-17.),(19.41,-12.),(20.,-1.),(21.641,1.),(24.617,-3.32),(26.68,-3.),(28.33,-1.),
        (30.45,-1.),(32.725,-3.11),(34.628,1.),(36.123,-5.),(38.812,.0),(40.422,-3.),
        (41.35,-8.),(44.12,-9.),(44.571,-2.),(45.737,1.),(47.978,-2.),(48.576,-8.),(49.875,-41.)],spatial=1.226)
    air(b,'rainsheet',.853,4.314,254.,9364.,-36.771,[(11.361,-33.),(13.718,.0),(16.81,-3.),(18.41,-1.),(18.78,-12.),(20.178,-3.),
        (21.493,-2.),(23.819,1.),(25.137,-2.),(27.541,-.181),(29.327,-4.),(31.134,-1.),
        (33.8,1.),(35.92,-3.),(37.15,-7.),(39.39,-1.),(41.,-12.),(44.13,-19.),(44.677,-3.),(47.41,1.),(48.72,-4.),(49.661,-31.)],pan=-.093,spatial=1.119)
    # Paper rattles in the stronger of the gusts
    air(b,'flag',.718,.597,106.,4273.,-36.13,[(11.553,-32.),(13.647,1.),(15.,-1.73),(16.687,-4.),(17.87,1.),(18.57,-13.),
            (20.319,-5.),(21.311,-3.),(23.716,-14.),(26.331,-19.),(27.616,-13.),(28.11,-2.),(29.776,2.),(30.523,-4.),(32.275,-37.)],pan=-.083,rooms={'sea':.23})
    air(b,'flag',.849,3.021,101.,5211.,-36.81,[(32.469,-21.),(33.866,-2.),(36.696,-12.),(38.857,-4.),(39.613,.0),(41.8,-15.),
            (44.08,-18.),(44.694,2.),(46.323,-3.),(47.014,2.),(48.217,-3.),(49.293,-32.)],pan=.103)
    for a,d,l,p,s in [(10.74,6.14,-32.81,-.29,.82),(14.466,4.73,-31.7,.23,1.37),(18.06,6.01,-33.49,-.43,.6),
                      (21.739,5.927,-32.7,.14,1.694),(25.473,7.361,-30.71,.39,1.318),(31.71,5.04,-31.77,-.453,1.93),
                      (35.41,5.893,-31.76,.278,.932),(38.982,6.891,-30.872,-.18,1.41),(42.803,6.081,-29.38,.272,.685)]:
        wind(b,r,a,d,l,p,s,True)
    # Roll across the frame, keyed to the 6DOF trajectory and the optical axis.
    for j,(sec,db0,pan0,v,weight) in enumerate([
        (13.612,-30.7,.371,.893,1.062),(14.927,-23.14,.392,.812,1.46),
        (16.233,-26.91,-.273,.727,1.21),(17.583,-29.4,.13,.888,.94),
        (18.273,-23.22,-.273,.734,1.71),(19.531,-28.72,.21,1.13,1.1),
        (21.377,-26.91,.441,.791,1.31),(22.931,-25.83,.17,.681,1.09),
        (24.168,-33.38,-.279,.973,1.),(26.836,-29.49,.523,.876,1.13),
        (28.662,-26.66,-.206,1.112,1.),(29.71,-25.281,.476,.89,1.03),
        (31.478,-30.44,-.282,.849,1.32),(32.806,-29.67,.141,.781,1.17),
        (34.37,-26.713,-.398,.667,1.611),(35.279,-33.18,.393,.738,1.12),
        (38.331,-27.77,.392,.749,1.55),(39.853,-28.33,-.294,.891,1.17),
        (41.063,-32.796,.23,.961,1.11),(43.051,-35.313,-.26,.718,1.01),
        (44.872,-26.697,.27,.921,1.41),(46.26,-28.377,.432,1.087,1.01),
        (47.754,-24.888,.154,.662,1.36),(48.491,-28.61,-.064,.569,1.5)
        ]):
        comb(b,r,sec,db0,pan0,v,j,weight,db0<-30)
    # First complete occlusion by the near wave. Briefly move inside the water.
    b.take(18.125,'submersion',-25.73,.084,{'pool':.19},speed=1.166,t0=26.49,dur=2.151,lo=48.,hi=871.,att=.48,rel=.917)
    b.take(18.37,'bubble',-33.01,-.18,{'pool':.319},speed=.756,t0=7.293,dur=1.195,lo=79.,hi=802.,att=.33,rel=.381)
    b.take(18.886,'water1',-27.9,.364,{'sea':.167},speed=1.166,t0=1.31,dur=1.061,lo=135.,hi=5961.,att=.223,rel=.413)
    # Break or whistle where a tight turn throws the tail past the camera
    b.take(28.617,'swish2',-30.53,-.16,{'sea':.277},speed=.308,lo=33.,hi=2467.,att=.173,rel=.691)
    b.take(29.663,'river',-33.31,.21,{'sea':.147},speed=.771,t0=2.783,dur=1.958,lo=137.,hi=4981.,att=.679,rel=.871)
    for t,side,L,d in [(13.523,.13,-36.32,1.217),(15.329,-.13,-33.91,.982),(16.847,-.033,-33.233,1.43),
                       (20.401,.186,-34.83,1.591),(21.871,.212,-35.31,1.066),(23.338,.153,-36.709,.874),
                       (28.173,-.19,-31.663,.9),(28.716,.093,-34.51,1.812),(29.375,.176,-30.601,1.473),
                       (32.316,-.081,-36.999,1.321),(38.553,.121,-35.316,1.387),(44.693,.071,-31.624,1.221),
                       (45.574,-.115,-33.511,1.7),(46.925,.124,-33.613,.79),(47.81,.237,-31.44,1.557)]:
        silk(b,r,t,L,side,d,{'sea':.297})
    thunder(b,r,10.986,-32.28,-.22,5.74,True)
    thunder(b,r,21.114,-30.19,.21,5.4,True)
    thunder(b,r,32.684,-27.33,-.17,5.,True)
    thunder(b,r,41.261,-29.137,.27,5.822,True)
    thunder(b,r,46.716,-24.661,-.32,3.5)
    # Tight discharge just before the camera breaks through the crown of water
    thunder(b,r,47.751,-21.512,.274,3.16)
    b.take(47.127,'crumple',-29.29,-.163,{'sea':.24},speed=.477,t0=.217,dur=.728,lo=168.,hi=5321.,rev=True,att=.551,rel=.071)
    fall(b,47.921,36.713,-23.13,d=1.97,power=2.242,high=2613)
    b.take(47.921,'bassdrum',-28.31,.0,{'sea':.11},speed=.971,t0=.004,dur=2.678,lo=33.,hi=521.,att=.026,rel=1.089)
def held(b,r):
    # With the surge missing, a few air bubbles hang over the audience.
    air(b,'submersion',.478,16.372,34.,681.,-31.733,[(48.101,-34.),(48.724,-3.),(49.364,.0),(51.417,-3.),(52.051,-1.),(53.071,-7.),(54.737,-19.),(55.046,-48.)],rooms={'pool':.219})
    b.take(48.037,'river',-30.02,.171,{'sea':.292},speed=.346,t0=10.551,dur=2.279,lo=71.,hi=3276.,att=.317,rel=1.417)
    b.take(49.066,'water2',-34.35,.219,{'sea':.316,'pool':.251},speed=.314,t0=1.511,dur=2.331,lo=181.,hi=1421.,att=.199,rel=1.631)
    for j,sec in enumerate([49.236,49.54,49.567,49.793,50.684,50.851,51.519,51.627,52.816,53.117]):
        f=r.choice([443.,590.,880.,1318.,1747.])*r.uniform(.953,1.026)
        bead(b,r,sec,f,r.uniform(-43.317,-36.81),r.uniform(-.59,.59),{'sea':.58,'pool':.14},r.uniform(.117,.31),1)
    wind(b,r,49.175,5.782,-36.43,-.062,1.8)
    b.take(51.822,'swish1',-31.14,-.081,{'pool':.114},speed=.188,t0=.016,dur=3.119,lo=37.,hi=1073.,rev=True,att=1.441,rel=.472)
    b.take(52.763,'falls',-36.08,.129,speed=1.122,t0=27.313,dur=2.255,lo=172.,hi=5349.,rev=True,att=1.222,rel=.124)
def main():
    r=np.random.default_rng(9135571)
    b=Desk()
    intro(b,r)
    storm(b,r)
    held(b,r)
    a=b.finish()
    # Draw a breath when submerged; sudden silence as the circular edge aligns.
    a*=veil([0.,18.437,18.801,19.077,19.423,48.37,49.316,50.313,51.84,53.771,54.971,55.118,56.132,57.4],
             [0.,0.,-2.873,-3.541,0.,0.,-2.457,-1.,.0,1.1,.71,-13.,-24.,-98.])[:,None]
    b.record('夜航')
if __name__=='__main__':main()
