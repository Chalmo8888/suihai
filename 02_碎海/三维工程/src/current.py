"""The rotating and the released forms of the string choir."""
from libretto import *
SURGE=[(12.992,[38,45,50,57,64],.0),(15.553,[38,50,53,57,65],1.271),
       (18.169,[34,46,53,57,62],1.61),(20.783,[36,43,52,55,62],.693),
       (23.428,[38,45,50,57,64],-1.819),(25.934,[33,45,52,60,64],-.831),
       (28.013,[31,43,50,58,65],.461),(29.672,[31,46,53,58,65],1.013),
       (31.476,[29,41,48,57,65],.631),(33.385,[36,43,48,55,64],.697),
       (35.478,[38,45,50,57,62],-1.411),(37.998,[34,46,53,57,62],1.091),
       (40.48,[36,43,52,55,64],1.49),(42.502,[34,46,53,57,65],2.171),
       (44.527,[33,45,52,57,64],2.618),(46.484,[33,46,52,58,64],2.81),
       (47.826,[],.0)]
CRACK=[(83.424,[38,45,50,57,62],.0),(85.448,[38,45,53,57,64],.731),
       (87.469,[34,46,53,57,62],1.147),(89.216,[34,41,50,57,65],1.874),
       (90.966,[36,43,52,55,62],2.63),(92.719,[36,48,52,57,64],1.811),
       (94.486,[33,45,50,57,64],.156),(96.626,[33,45,52,57,62],-1.61),
       (98.365,[29,41,48,57,64],-1.018),(100.176,[31,43,50,55,62],2.167),
       (101.879,[33,45,52,57,64],2.867),(103.048,[],.0)]
BREATHE=[(.0,.47),(.217,.84),(.564,1.),(.853,.924),(1.131,.467)]
LIFT=[(.0,.196),(.283,.633),(.701,.871),(.967,1.13),(1.17,.536)]
LONG=[(.0,.78),(.211,.964),(.717,.973),(1.131,.781)]
DECAY=[(.0,.83),(.176,1.),(.51,.86),(.767,.54),(1.09,.133)]
def part(b,kind,L,notes,**kw):
    for row in notes:
        s,h,d=row[:3]
        adj=row[3] if len(row)>3 else .0
        if len(row)>4:more=row[4]
        else:more={}
        b.bow(s,kind,h,d,L+adj,**dict(kw,**more))
def shallow(b):
    b.bow(3.214,'cello',45,4.62,-42.11,att=2.371,rel=1.096,arc=DECAY,wet=1.66,edge=.11)
    b.bow(5.11,'bass',38,7.817,-35.31,att=1.43,rel=1.1,edge=.13,wet=1.19,arc=BREATHE)
    b.bow(6.03,'viola',57,4.06,-39.81,att=1.82,rel=1.13,edge=.173,wet=1.43)
    b.bow(7.041,'violin',64,5.436,-38.011,att=1.39,rel=1.229,arc=BREATHE,edge=.23,wet=1.54)
    b.bow(8.731,'cello',50,4.913,-34.417,att=.899,rel=.571,arc=LIFT,edge=.277,wet=1.421)
    b.bow(10.938,'viola',60,2.28,-36.863,att=.739,rel=.476,edge=.361,wet=1.38)
    b.bow(11.214,'trem',69,2.07,-37.823,att=1.21,rel=.431,arc=LIFT,edge=.373,wet=1.32)
def chords(b,seq,lvl,rough):
    inst=['bass','cello','viola','violin','violin']
    levels=[-30.9,-30.31,-34.81,-34.117,-35.7]
    pans=[.123,.281,-.014,-.376,-.178]
    for j in range(len(seq)-1):
        at,chord,L=seq[j]
        d=seq[j+1][0]-at
        if not chord:continue
        for k,(kind,h) in enumerate(zip(inst,chord)):
            if j>0 and seq[j-1][1][k]==h and j%2:continue
            stretch=0.
            if j<len(seq)-2 and k<len(seq[j+1][1]) and seq[j+1][1][k]==h and j%2==0:
                stretch=seq[j+2][0]-seq[j+1][0]
            if k==3 and j%3==0:continue
            if k==4 and j%4==0:continue
            a=b.r.uniform(.14,.379)
            r=b.r.uniform(.31,.59)
            shape=(LONG if stretch>.001 else (LIFT if j%3==1 else BREATHE if k%2 else LONG))
            if j==len(seq)-2:shape=LIFT
            if k==0 and h<31:h+=12
            if k==1 and h<41:kind='bass'
            if k==2 and h<49:kind='cello'
            t=at+b.r.uniform(-.026,.033)
            b.bow(t,kind,h,d+stretch+.044,levels[k]+lvl+L+b.r.uniform(-.267,.193),
              pan=pans[k]+b.r.uniform(-.049,.049),arc=shape,att=a,rel=r,edge=rough+b.r.uniform(-.113,.137),wet=1.224)
        if j%3!=1 or j>=len(seq)-4:
            k=chord[0]
            if k>=35:k-=12
            b.low(at,k,d+.091,-36.373+lvl+L,att=min(.27,d*.38),rel=.417)
def storm(b):
    chords(b,SURGE,-.487,.466)
    # Inward pressure of the wall: a third, icy string at the edge of hearing
    part(b,'trem',-35.987,[(14.57,69,2.967),(17.29,65,2.671,.91),(20.022,67,2.913,.81),
         (22.84,69,2.066,-3.2),(25.991,72,2.43,-2.89),(28.018,70,3.391,-.47),
         (31.601,69,2.,.237),(33.39,67,2.11,-.914),(37.257,69,3.19,-.764),
         (40.421,72,2.34),(42.431,74,2.21,1.29),(44.432,76,3.447,1.656)],edge=.457,wet=1.292,att=.472,arc=LIFT)
    part(b,'horn',-31.873,[(13.442,45,3.147,-1.472),(16.343,50,1.823,.73),(18.192,46,2.62,.42),(20.839,48,2.61,-.118),
          (23.391,45,2.017,-3.43),(25.781,40,2.211,-3.037),
          (27.971,43,3.03,-1.071),(31.431,41,1.99), (33.39,43,2.257,.041),
          (35.512,45,2.577,-2.61),(38.,46,2.632,.69),(40.491,48,1.97,1.04),
          (42.521,50,1.929,1.43),(44.531,52,1.887,1.76),(46.389,53,1.429,1.34)],
          pan=.346,edge=.461,att=.36,rel=.361,wet=1.34,arc=LIFT)
    part(b,'horn',-35.2,[(17.714,57,2.441,-.66),(20.359,55,2.166,-2.41),
          (34.312,52,1.173,-1.13),(40.175,55,2.337),(42.369,57,2.117,.44),(44.309,57,2.191,1.68),(46.512,58,1.391,1.187)],
          pan=-.137,edge=.53,wet=1.21,att=.326,rel=.346)
    # Strip out everything but a fifth and an almost harmonic high note.
    b.bow(48.047,'cello',45,6.674,-34.146,pan=.07,edge=.211,att=1.214,rel=1.023,wet=1.21,arc=DECAY)
    b.bow(48.566,'violin',76,5.103,-38.42,pan=-.23,edge=.266,att=1.74,rel=1.09,wet=1.82,arc=BREATHE)
    b.bow(49.933,'viola',62,4.811,-38.917,pan=.243,edge=.159,att=.988,rel=1.146,wet=1.46,arc=BREATHE)
    b.bow(52.295,'trem',57,2.648,-37.418,edge=.183,wet=.831,att=.623,rel=.112,arc=LIFT)
def flight(b):
    # The room: the fourth is heard once, turned upside down.
    b.bow(59.13,'cello',50,5.617,-39.317,att=1.63,rel=1.661,wet=1.14,edge=.203)
    b.bow(61.739,'viola',57,4.17,-41.78,att=1.04,rel=1.371,wet=1.31,edge=.146)
    b.bow(64.276,'bass',33,2.343,-41.231,att=.66,rel=.471,wet=1.026,edge=.13)
    part(b,'cello',-33.073,[(67.173,45,3.62,-1.313),(70.333,46,3.626,.0),(73.796,48,2.744,.913),(76.423,46,2.176,.64),(78.347,45,1.86,.83)],
         edge=.387,wet=1.31,att=.516,rel=.363,arc=LONG)
    part(b,'viola',-37.219,[(68.593,57,4.386,-.617),(72.761,55,3.96),(76.441,57,2.619,.781),(78.991,58,1.261,2.718)],
         edge=.336,wet=1.321,att=.47,rel=.48,arc=LIFT)
    part(b,'violin',-35.921,[(68.97,64,1.917,-.573),(70.693,65,2.287,-1.233),(72.852,69,2.33,.077),(75.01,67,1.793,.137),
                            (76.497,65,1.87,.773),(78.413,64,1.811,1.197)],att=.394,rel=.339,edge=.42,wet=1.313,arc=BREATHE)
    b.bow(67.166,'bass',38,5.773,-35.643,wet=1.114,att=1.106,rel=.764,edge=.19)
    b.bow(72.683,'bass',36,3.871,-34.384,wet=1.214,att=.447,rel=.543,edge=.31)
    b.bow(76.439,'bass',34,3.719,-31.074,wet=1.031,att=.451,rel=.243,edge=.39,arc=LIFT)
    b.bow(76.463,'trem',69,3.786,-34.212,wet=1.16,att=.717,rel=.171,edge=.54,arc=LIFT)
    b.bow(78.441,'trem',70,1.823,-34.117,wet=.918,att=.463,rel=.21,edge=.431,arc=LIFT)
    b.low(78.091,29,2.164,-33.971,att=.711,rel=.237)
    chords(b,CRACK,-.941,.42)
    part(b,'trem',-35.716,[(83.48,69,2.274,-.524),(85.436,74,2.257,.37),(87.393,77,2.116,-.06),
            (89.129,76,1.916,.47),(90.919,79,2.69,.644),(93.532,76,2.91,-.633),
            (98.613,69,3.1,.417),(101.284,76,1.862,.831)],att=.43,rel=.489,wet=1.397,edge=.517,arc=BREATHE)
    part(b,'horn',-33.34,[(83.551,50,3.937,-1.416),(87.407,53,3.623,.614),(90.966,55,3.437,2.36),(94.367,52,2.91,-.593),
            (97.161,45,2.276,-1.617),(99.31,43,2.11,.073),(101.282,45,1.827,1.891)],
            pan=.286,wet=1.366,edge=.486,att=.377,arc=LIFT)
    b.bow(100.318,'violin',69,3.01,-33.231,edge=.614,wet=1.413,att=.664,rel=.487,arc=LIFT)
    b.bow(101.428,'violin',76,1.786,-34.113,edge=.714,wet=1.166,att=.717,rel=.277,arc=LIFT)
def choir(b):
    # Wide, legato arcs. Don't articulate the inner voice across the bar
    # while the same note is held. The highest violin waits for the gate.
    inst=['bass','cello','cello','viola','violin','violin']
    L0=[-32.17,-32.313,-33.391,-34.618,-34.978,-35.19]
    seat=[.102,.31,.163,.071,-.369,-.188]
    for part0,(name,L,pan) in enumerate(zip(inst,L0,seat)):
        j=0
        while j<len(SUN)-1:
            a,p,l=SUN[j]
            end=j+1
            while end<len(SUN)-1 and end-j<2 and SUN[end][1][part0]==p[part0] and SUN[end][0]<138.98 and abs(l-SUN[end][2])<1.56:
                end+=1
            duration=SUN[end][0]-a
            pitch=p[part0]
            s=name
            if part0==0 and pitch<29:pitch+=12
            if name=='violin' and pitch<60:s='viola'
            if j==14:
                duration*=.76+.041*part0
                arc=DECAY
            elif j in (1,3,5,7,9,10,12,13):arc=LIFT
            else:arc=LONG if end-j>1 else BREATHE
            gap=b.r.uniform(.053,.114)
            att=min(duration*.29,b.r.uniform(.217,.441))
            rel=min(duration*.29,b.r.uniform(.271,.411)) if j!=14 else 1.043
            if j==0:att=.236
            time=a+b.r.uniform(-.049,.033)
            bright=.54+.146*(7<=j<=12)-.181*(2<=j<=4)-.31*(j==14)
            b.bow(time,s,pitch,duration+gap,l+L+b.r.uniform(-.413,.373),pan=pan+b.r.uniform(-.063,.063),edge=bright,
                  wet=1.347,att=att,rel=rel,arc=arc)
            j=end
    for j in [0,4,6,7,8,9,10,11,12,14]:
        t,n,L=SUN[j]
        d=SUN[j+1][0]-t
        h=n[0]
        if h>=35:h-=12
        b.low(t,h,d,-37.612+.91*L,att=.271,rel=.523)
    # Broad horn line against the motion of the camera.
    part(b,'horn',-32.612,[(102.721,50,2.913,.641),(105.634,52,2.79,.213),
           (108.372,50,2.39,-2.042),(110.678,49,2.38,-2.261),(112.891,47,3.281,-1.091),
           (115.961,45,2.86,-1.921),(118.882,47,1.679),(120.493,50,1.691,.461),
           (121.886,52,2.097,.491),(124.008,57,1.09,.739),(124.879,62,2.73,1.932),
           (127.383,61,2.691,1.037),(129.977,59,2.64,1.67),(132.387,62,3.541,3.081),
           (135.697,57,3.337,1.279),(138.89,50,3.67,-3.31,{'arc':DECAY,'rel':1.03})],
           edge=.613,wet=1.466,att=.283,rel=.342,arc=LONG,pan=.285)
    part(b,'horn',-34.013,[(102.971,45,2.781,-.714),(105.692,45,2.789,-2.616),
           (118.983,40,3.161,-2.63),(121.977,45,3.023,.349),(124.937,50,2.628,1.141),
           (127.413,52,2.429,.713),(129.824,50,2.63,1.241),(132.433,55,3.471,2.319),
           (135.778,52,3.231,1.172),(138.923,45,3.67,-3.711,{'arc':DECAY})],
           edge=.573,wet=1.431,att=.412,rel=.417,arc=LIFT,pan=-.239)
    # Very soft bow change as the paper boat turns from the mountains.
    b.bow(142.118,'violin',69,4.238,-41.977,att=1.13,rel=1.31,edge=.129,wet=1.517,arc=DECAY)
    b.bow(142.848,'cello',50,4.247,-39.79,att=.837,rel=1.147,edge=.173,wet=1.271,arc=DECAY)
def main():
    b=Score(932661,part='长弓')
    for fn in [shallow,storm,flight,choir]:
        print(fn.__name__,len(b.log),flush=True)
        fn(b)
    b.output()
if __name__=='__main__':main()
