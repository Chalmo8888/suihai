"""Re-expose the pullback at the end of P00 without recompressing its macro.
Only the onset of spray changed, at .52*144 frames. Supersampled exposures
before frame 75 lie entirely before that instant. Keep each such ProRes
packet unmodified and independently check both ranges before publishing.
"""
import finish
from conform import *
from deliver import packets
from time import monotonic
work=TMP/'film'/'Wakeup'
work.mkdir(parents=True,exist_ok=True)
old=HEADERS[0]
pivot=75
n=FRAMES[0]
piece=work/'spray.mov'
joined=work/'joined.mov'
assert (pivot-.5+.191)/n<.52<(pivot+.5-.191)/n
def glue(tail,work=work,old=old,pivot=pivot,n=n,joined=joined):
    table=work/'splice.ffconcat'
    cut=framesec(pivot)
    table.write_text('ffconcat version 1.0\n'+f"file '{old.as_posix()}'\noutpoint {cut}\nduration {cut}\nfile '{tail.as_posix()}'\n",encoding='utf8')
    run(['-f','concat','-safe','0','-i',table,'-map','0:v:0','-c:v','copy',*BR,'-an','-movflags','+write_colr',joined],'Reel')
    assert first(joined)==first(old)==(1,1,1,1)
    assert signal(joined)==(1,1,1)
    assert probe(joined)==(W,H,n,24)
    i=0
    with av.open(str(joined)) as dest:
        received=packets(dest)
        for p,length in ((old,pivot),(tail,n-pivot)):
            with av.open(str(p)) as src:
                sent=packets(src)
                for j in range(length):
                    a=next(sent);b=next(received)
                    assert a.size==b.size and memoryview(a)==memoryview(b)
                    assert a.pts*a.time_base==Fraction(j,24)
                    assert b.pts*b.time_base==Fraction(i,24)
                    i+=1
                if p==tail:assert next(sent,None) is None
        assert next(received,None) is None
    print('Verified every optical packet',i,flush=True)
def draw():
    from expose import Guard,BUDGET,SeaStudio,frameok,take,temp
    from pace import cool_gate
    if (work/'done').exists():return
    assert probe(old)==(W,H,n,24)
    cool_gate(force=True,park=True)
    studio=SeaStudio((W,H),2)
    studio.unsteady='required';studio.cull=True;studio.guard=guard=Guard()
    try:
        t=monotonic()
        for i in range(pivot,n):
            if frameok(0,i):continue
            assert shutil.disk_usage(ROOT).free>12*1024**3
            st=monotonic()
            rgb=studio.render(lambda dt:take(0,(i+.5+dt)/n),*BUDGET[0],float(i))
            assert np.isfinite(rgb[::12,::12]).all() and rgb[::12,::12].max()>.08
            finish.storeframe(rgb,0,i,False)
            d=monotonic()
            print(time.strftime('%H:%M:%S'),f'P00_{i:04d}',f'{d-st:.2f}s elapsed {d-t:.1f} hold {guard.total:.1f} T',temp(),flush=True)
    finally:studio.ctx.release()
    negatives=[finish.framefile(0,i) for i in range(pivot,n)]
    with subprocess.Popen(finish.prores_cmd(piece),stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW) as p:
        for neg in negatives:
            with neg.open('rb') as f:shutil.copyfileobj(f,p.stdin,length=1024*1024*4)
        p.stdin.close()
        if p.wait():raise RuntimeError('Encoding P00')
    assert probe(piece)==(W,H,n-pivot,24)
    glue(piece)
    backup=work/'first.mov'
    if not backup.exists():os.link(old,backup)
    os.replace(joined,old)
    (work/'done').write_text('P00 spray v2\n',encoding='utf8')
    for neg in negatives:neg.unlink()
    piece.unlink()
    print('READY',old,flush=True)
def test(work=work,old=old,pivot=pivot,n=n,joined=joined):
    # Copy both ranges from a known original. Apart from the container,
    # splitting and rejoining that original must be an identity operation.
    proof=work/'proof.mov'
    run(['-ss',framesec(pivot),'-i',old,'-map','0:v:0','-c:v','copy',*BR,'-an','-movflags','+write_colr',proof],'Split proof')
    glue(proof,work,old,pivot,n,joined)
    print('Lossless reassembly test OK')
    proof.unlink();joined.unlink()
if __name__=='__main__':
    if '--test' in sys.argv:test()
    else:draw()
