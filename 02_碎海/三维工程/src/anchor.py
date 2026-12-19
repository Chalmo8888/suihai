"""Lens and lighting studies against the inner glaze."""
from lagoon import *
def study(j):
    s=State()
    s.s=j
    s.wall=(0.,-19.7,41.,17.46)
    s.sun=(-.416,.84,.316)
    s.tm=27.624
    s.eye=(1.372,-6.71,1.08);s.target=(-.39,.42,.891)
    s.lens=32.
    s.cover=.072
    s.wallAz=.64
    if j==1:
        s.tm=28.42;s.sun=(.345,.956,.319)
        s.eye=(1.1,-10.47,2.43);s.target=(1.96,3.18,2.51)
        s.lens=39.
    if j==2:
        s.tm=26.738;s.sun=(-.225,.96,.21)
        s.eye=(-3.47,-10.982,1.494);s.target=(.64,1.62,2.057)
        s.lens=28.;s.wallAz=.63
    if j==3:
        s.tm=27.83;s.eye=(2.47,-6.11,.68);s.target=(-.259,.0,.561)
        s.lens=45.;s.wallAz=.621
    if j==4:
        s.tm=34.837;s.eye=(1.301,-4.356,1.091);s.target=(-.23,.0,.516)
        s.lens=44.;s.wallAz=.715
    if j==5:
        s.tm=19.78;s.eye=(-.81,-18.,2.87);s.target=(1.,.0,4.63)
        s.lens=26.6;s.wallAz=.583
    if j==6:
        s.tm=13.942;s.eye=(6.78,-12.61,4.44);s.target=(.352,.1,2.58)
        s.lens=38.;s.wallAz=.717;s.wall=(0.,-43.,62.,26.)
    if j==7:
        s.tm=31.472;s.eye=(3.1,-10.33,10.92);s.target=(.613,1.2,1.322)
        s.lens=35.3;s.wallAz=.717;s.wall=(.0,-24.,35.,13.1)
    return s
if __name__=='__main__':
    r=SeaStudio((1152,576),1)
    for j in range(8):
        st=study(j)
        out=r.preview(st);print(j,st.pos,flush=True)
        writecv(PRE/f'{sys.argv[1]}_{j:02d}.jpg',out,[1,96])
        pace()
