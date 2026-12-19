"""Replace only the nine revised room exposures of the P23 shot.
The remainder (the ink volume and the ascent) is carried byte for byte.
"""
from expose import *
from specular import COUNT,folder
from pace import cool_gate
import pickup,conform,subprocess
from deliver import packets,av,Fraction
s=23
total=int(DUR[s])
work=folder/'diffuse'
original=finish.path(s)
tail=work/'ascent.mov'
piece=work/'exposure.mov'
joined=work/'joined.mov'
def verify(a,b,skip,cnt):
    with av.open(str(a)) as src,av.open(str(b)) as end:
        old=packets(src);new=packets(end)
        for i in range(skip):next(old)
        for n in range(cnt):
            f=next(old);g=next(new)
            assert memoryview(f)==memoryview(g) and f.pts*f.time_base==Fraction(n+skip,24)
            assert g.pts*g.time_base==Fraction(n,24)
        assert next(old,None) is None and next(new,None) is None
    print('Confirmed original camera frames',skip,'through',cnt+skip-1,flush=True)
def assemble():
    frames=[finish.framefile(s,i) for i in range(COUNT)]
    assert all(frameok(s,i) for i in range(COUNT))
    with subprocess.Popen(finish.prores_cmd(piece),stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as p:
        for src in frames:
            with src.open('rb') as b:shutil.copyfileobj(b,p.stdin,length=4194304)
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding P23')
    assert finish.probe(piece)==(finish.W,finish.H,COUNT,24)
    conform.run(['-ss',conform.framesec(COUNT),'-i',original,'-map','0:v:0','-c:v','copy',*conform.BR,'-an','-movflags','+write_colr',tail],'P23 ascent')
    verify(original,tail,COUNT,total-COUNT)
    pickup.glue(tail,work,piece,COUNT,total,joined)
    verify(joined,tail,COUNT,total-COUNT)
    backup=work/'first.mov'
    if not backup.exists():os.link(original,backup)
    os.replace(joined,original)
    (work/'done').write_text('P23 diffuse bracket\n',encoding='utf8')
    for p in [piece,tail]+frames:p.unlink()
    print('Finished',original,flush=True)
def draw():
    assert valid(s)
    if (work/'done').exists():return
    conform.correct(s)
    cool_gate(force=True,park=True)
    studio=SeaStudio((finish.W,finish.H),2)
    studio.cull=True;studio.guard=Guard();studio.unsteady='required'
    try:
        for n in range(COUNT):
            if frameok(s,n):continue
            a=monotonic()
            img=studio.render(lambda dt:take(s,(n+.5+dt)/total),*BUDGET[s],float(CUT[s]+n))
            assert np.isfinite(img).all() and img[::8,::8].max()>.2
            finish.storeframe(img,s,n,False)
            print(tag(s,n),round(monotonic()-a,3),temp(),flush=True)
    finally:studio.ctx.release()
    assemble()
if __name__=='__main__':draw()
