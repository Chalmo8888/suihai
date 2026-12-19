"""Weather of the beat. Irregular grouped bow and drum attacks pick up the
turns and collisions. After the break, a single big pulse is left on each
change of view, with the little off-beat of paper in between."""
from current import *
def odaiko(b,t,L,k=38,side=.0,mass=1.,close=.31):
    r=b.r
    speed=hz(k)/97.*r.uniform(.977,1.031)
    b.hit(t-.003,'drum',L-1.867,speed,side+r.uniform(-.071,.031),1.872,hi=2738.,wet=1.147,hp=36.)
    if mass>.33:
        speed=max(.816,min(1.339,(hz(k-12.)/34.65)))*r.uniform(.984,1.013)
        b.hit(t+.003,'bassdrum',L-2.51+float(dB(mass)),speed,side*.671,2.737,hi=1738.,wet=1.03,hp=24.)
    # Beater, hide and a little of the shell. A second player arrives just
    # after the principal on strong hits.
    if close:
        y=grid(.234)
        x=noise(r,y,157.,1431.,2)*np.exp(-y*72.)
        x+=.481*noise(r,y,1586.,4217.)*np.exp(-y*109.7)
        x+=.593*np.sin(TAU*(hz(k+12)*y+.192*(1.-np.exp(-y*53.))))*np.exp(-y*43.)
        b.put(t+.001,fade(x,.001,.079),L-3.+float(dB(close)),side*.871,rooms={'cedar':.23,'hall':.41})
    if mass>1.04:
        b.hit(t+.027,'drum',L-6.971,1.131,-side-.12,1.172,hi=3281.,wet=1.219)
def stroke(b,t,L,k,pan=.0):
    b.strike(t,'spic',k,.44,L,pan=pan,edge=.681,wet=1.24)
    if L>-33.:
        b.strike(t+.017,'spic',k+12,.39,L-6.711,pan=pan-.213,edge=.466,wet=1.379)
def stormpulse(b):
    # Soft swells underneath the fibre attacks
    b.arc(6.882,'roll',-39.871,2.117,.81,pan=-.34,hi=6181.,hp=392.,wet=1.541)
    b.hit(6.986,'hit',-37.373,.513,.18,6.63,hi=1453.,wet=1.247,hp=81.,attack=.069)
    b.arc(12.963,'cym',-35.813,2.349,.798,pan=.17,hi=7619.,hp=352.,wet=1.46)
    b.arc(13.037,'bassdrum',-32.713,1.481,1.177,-.26,hi=1731.,hp=66.)
    b.hit(17.956,'hit',-34.339,.71,-.183,4.317,hi=4973.,wet=1.137,hp=96.,attack=.136)
    b.arc(23.467,'cym',-35.361,1.719,.814,pan=.17,hi=6261.,hp=571.,wet=1.467)
    b.arc(27.916,'bassdrum',-32.419,1.237,1.371,pan=.41,hi=1617.,hp=64.,wet=1.393)
    b.hit(31.573,'cym',-36.453,.637,.169,3.641,hi=9017.,wet=1.091,hp=876.,attack=.093)
    b.arc(35.326,'roll',-34.268,2.151,.791,pan=-.273,hi=7112.,hp=693.,wet=1.371)
    b.arc(40.43,'bassdrum',-33.614,1.473,1.267,pan=.27,hi=2581.)
    b.hit(40.457,'hit',-35.879,.493,-.23,6.432,hi=2173.,wet=1.317,hp=69.,attack=.171)
    b.arc(44.516,'cym',-33.131,1.53,.744,pan=.213,hi=6511.,hp=447.,wet=1.277)
    b.arc(47.717,'roll',-31.513,2.537,.813,-.172,hi=7169.,hp=417.,wet=1.14)
    b.arc(47.771,'hit',-36.02,3.1,.741,.373,hi=2381.,hp=103.,wet=1.193)
    for j,notes in enumerate(SURGE[:-1]):
        at,chord,l=notes
        dt=SURGE[j+1][0]-at
        low=chord[0] if chord[0]>=34 else chord[0]+12
        root=chord[0]+12
        source=chord[1]
        if j in [4,5,10]:continue
        drive=-31.743+.731*l
        if j in (0,2,6,12,14):drive+=2.63
        odaiko(b,at,drive,low,b.r.uniform(-.231,.239),1.047 if j in (0,2,12,14) else .849)
        accents=[(0.,root,-.3)]
        if j<4:
            accents+=[(3.,source,-3.87),(4.,root,-1.38),(5.5,source,-3.51)]
        elif j in (6,7):
            accents+=[(1.5,source,-4.),(3.,root,-1.713),(5.,source,-2.613)]
        elif j<12:
            accents+=[(2.,source,-3.331),(4.,root,-1.772),(5.,source,-3.392)]
        else:
            accents+=[(1.,source,-4.12),(2.,root,-1.623),(3.,chord[2],-1.733),(4.,root,-1.),(5.,source,-3.)]
        for tick,h,s in accents:
            t=at+(tick/6.)*dt+b.r.uniform(-.017,.017)
            stroke(b,t,drive-3.711+s,h,.187+b.r.uniform(-.189,.19))
        if j>=8:odaiko(b,at+dt*.51,drive-4.887,low+5,.214,.0,.476)
        elif j in (1,3):odaiko(b,at+dt*.64,drive-5.121,low+7,-.214,.11)
    odaiko(b,23.424,-31.613,38,-.06,.916,.289)
    odaiko(b,35.484,-30.931,38,.084,1.04,.376)
    b.hit(48.117,'bowl',-35.761,.516,-.087,6.317,hi=963.,wet=1.913,hp=56.,attack=.171)
    b.arc(54.91,'cym',-42.73,2.517,.547,.219,hi=5773.,wet=.939)
def swing(b):
    # No large formal rhythm in the study. In particular, there is no
    # percussion at the moment the piece touches the floor.
    b.arc(66.449,'bowl',-44.367,.794,.469,-.214,hi=741.,hp=76.,wet=.966)
    b.arc(68.478,'roll',-41.413,2.386,.932,.371,hi=6483.,hp=731.,wet=1.326)
    b.hit(68.467,'bassdrum',-37.61,1.083,.0,3.649,hi=373.,wet=1.316,hp=38.)
    b.arc(72.989,'cym',-38.313,1.751,1.107,-.257,hi=8874.,hp=986.,wet=1.337)
    b.arc(76.43,'bassdrum',-33.281,1.374,1.347,.133,hi=1912.,hp=61.,wet=.979)
    b.hit(76.556,'drum',-35.46,.741,.241,1.868,hi=588.,wet=1.073)
    b.arc(80.319,'roll',-35.379,2.059,.944,.147,hi=4131.,hp=287.,wet=.619)
    b.arc(80.321,'bassdrum',-28.231,1.344,.979,.0,hi=976.,hp=32.,wet=.391)
    b.arc(83.462,'bassdrum',-31.744,1.531,.747,.0,hi=1436.,hp=49.,wet=1.31)
    # Staggered secondary contacts become an accelerating section of bows.
    for j,(t,p,a) in enumerate(CRACK[:-1]):
        if j in (6,7,8):continue
        d=CRACK[j+1][0]-t
        base=-33.119+.78*a
        if j in (0,2,4):base+=3.733
        k=p[0] if p[0]>33 else p[0]+12
        odaiko(b,t,base,k,.127,1.18 if j<=5 else .881,.341)
        pattern=[(0.,0,.0),(2.,1,-2.637),(3.,0,-.71),(4.,2,-2.873),(5.,1,-3.129)]
        if j>3:pattern+=[(1.,1,-3.7)]
        if j>7:pattern=[(0.,0,.0),(3.,0,-1.197)]
        for i,(z,step0,delta) in enumerate(pattern):
            h=p[step0]+(12 if step0==0 else .0)
            stroke(b,t+d*z/6.+b.r.uniform(-.016,.018),base-2.73+delta,h,-.143 if i%2 else .291)
    b.hit(83.511,'hit',-33.419,.521,.174,5.391,hi=2516.,hp=78.,wet=1.246)
    b.arc(87.408,'cym',-36.229,1.271,.876,.161,hi=6396.,hp=471.,wet=1.226)
    b.arc(90.941,'roll',-32.079,2.21,.854,-.283,hi=9671.,hp=371.,wet=1.263)
    b.hit(91.069,'cym',-33.941,.731,.349,4.633,hi=12016.,hp=596.,wet=1.413)
    b.hit(94.604,'bowl',-36.916,.512,-.176,6.318,hi=746.,hp=61.,wet=1.796,attack=.116)
    b.arc(103.029,'hit',-32.941,4.874,.671,.246,hi=1467.,hp=51.,wet=1.047)
    b.arc(102.991,'cym',-31.948,2.681,.863,-.219,hi=9721.,hp=661.,wet=1.684)
def sun(b):
    for j,(at,p,L) in enumerate(SUN[:-1]):
        d=SUN[j+1][0]-at
        if j in (2,3,5,13,14):continue
        mass=1.21 if j in (0,8,11) else .718
        k=p[0] if p[0]>33 else p[0]+12
        odaiko(b,at+.007,-31.327+L+(2.19 if mass>1 else -1.821),k,.048,mass,.34)
        if j<6:continue
        pat=[(0.,0,-.11),(2.,1,-2.147),(3.,2,-.961),(5.,1,-2.291)]
        if j in (7,10,11):pat+=[(4.,1,-3.717),(5.51,2,-3.841)]
        for i,(tick,k0,lv) in enumerate(pat):
            h=p[k0]+(12 if k0==0 else .0)
            stroke(b,at+d*(tick/6.)+b.r.uniform(-.017,.021),-35.967+L+lv,h,.247 if i%2 else -.291)
        if j in (7,8,10,11) or j==6:
            odaiko(b,at+d*.493,-34.596+L,k+5,-.192,.517,.288)
    b.hit(103.071,'cym',-34.15,.841,.19,5.16,hi=9291.,hp=492.,wet=1.736)
    b.hit(103.163,'bowl',-36.437,1.011,-.26,3.371,hi=2346.,hp=93.,wet=1.57)
    b.arc(113.03,'roll',-40.851,1.976,.916,.24,hi=8411.,hp=721.,wet=1.376)
    b.arc(118.982,'bassdrum',-34.873,1.61,.961,.18,hi=1733.,hp=63.,wet=1.257)
    b.arc(124.873,'roll',-33.411,2.363,.819,-.253,hi=9154.,hp=279.,wet=1.371)
    b.hit(125.012,'cym',-33.64,1.071,.23,3.634,hi=10511.,hp=762.,wet=1.487)
    b.arc(132.477,'cym',-33.041,2.529,.863,-.23,hi=10536.,hp=581.,wet=1.371)
    b.hit(132.516,'hit',-31.821,.671,.286,6.071,hi=4831.,hp=61.,wet=1.364)
    b.hit(132.593,'cym',-32.637,.73,-.21,6.117,hi=10719.,hp=571.,wet=1.661)
    b.arc(138.962,'cym',-37.291,1.637,.921,.284,hi=7614.,hp=941.,wet=1.441)
    b.hit(139.014,'bassdrum',-32.576,1.06,.06,3.636,hi=1714.,hp=36.,wet=1.419)
def main():
    b=Score(779133,part='鼓涌')
    stormpulse(b);swing(b);sun(b)
    b.output()
if __name__=='__main__':main()
