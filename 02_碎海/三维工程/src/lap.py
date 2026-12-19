"""Optics of wet folded paper in the morning tracking shots."""
from lagoon import src,uniforms
CLOSE=(25,27,28,29,30,31)
PAPER=(.891,.349,1.82,.644)
SHORT_WAVE=1.245
def program(r):
    header='#define WET_PAPER\n'+src('weather.glsl')
    return r.program(header+src('swells.glsl','ocean.vert'),
                header+src('swells.glsl','origami.glsl','china.glsl','dawn.glsl','lap.glsl','surf.glsl'),
                [(r.waterBuffers[0],'2f','horizontal')],r.waterBuffers[1])
def choose(r,key):
    if not hasattr(r,'standardMirror'):r.standardMirror=r.water
    if key:
        if not hasattr(r,'foldMirror'):r.foldMirror=program(r)
        r.water=r.foldMirror
        uniforms(r.water[0],lap=key[0],curlWater=key[1])
    else:r.water=r.standardMirror
def optics(r,st):
    if hasattr(r,'mirrorTest'):return
    if st.s in CLOSE and st.showBoat:
        choose(r,(PAPER,SHORT_WAVE))
    elif hasattr(r,'standardMirror'):
        r.water=r.standardMirror
