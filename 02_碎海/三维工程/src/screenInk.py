"""A short contact print of the closing. Replace this temp mix in the master."""
from orchard import *
def main():
    b=Desk(END-139.,139.)
    b.put(139.,segment(readbus('纸墨'),139.,END-139.))
    b.put(139.,segment(readbus('回声'),139.,END-139.))
    b.take(138.991,'surge',-40.3,.0,speed=.724,t0=6.419,dur=15.773,lo=82,hi=3519,att=.361,rel=1.367)
    b.take(138.991,'beach',-39.1,-.061,speed=.867,t0=12.,dur=15.582,lo=52,hi=1572,att=.39,rel=1.1)
    b.take(138.991,'ripples',-41.1,.05,{'sea':.231},speed=.708,t0=1.122,dur=15.371,lo=180,hi=4221,att=.513,rel=2.73)
    b.take(144.23,'water2',-38.7,-.23,{'sea':.28},speed=.735,t0=.411,dur=3.097,lo=78,hi=3161,att=.57,rel=.716)
    b.take(139.21,'water1',-38.1,.143,{'sea':.216},speed=.624,t0=.068,dur=3.22,lo=147,hi=4673,att=.62,rel=1.11)
    a=fade(b.finish(),.074,.56)
    a=limitpeak(a*db(8.),.84)
    report(a,'片尾试映')
    file24(BUS/'试映.wav',a)
if __name__=='__main__':main()
