"""Packing and integrity checks for the release copy and the original timeline."""
from conform import *
from credits import AUDIO
import csv,hashlib
def timecode(n):
    h,r=divmod(n,24*3600)
    m,r=divmod(r,24*60)
    s,f=divmod(r,24)
    return f'{h:02d}:{m:02d}:{s:02d}:{f:02d}'
def shotlist():
    f=ROOT/'创作'/'镜头表.csv'
    with f.open('w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['段','镜头','正片入点（含）','正片出点（不含）','剪辑工程首帧','剪辑工程末帧','帧数','时长（秒）','场景工程','场景首帧','原始素材'])
        for s,p in HEADERS.items():
            frame=ENTRY[s]
            if s<0:scene='书法';cn='海';i=''
            elif s<11:scene='海上　风暴';cn=SHOT[s][0];i=1+frame-ENTRY[0]
            elif s in ROOM:scene='书斋　坠瓷';cn=SHOT[s][0];i=1+frame-ENTRY[11]
            else:scene='海上　群山';cn=SHOT[s][0];i=1+frame-ENTRY[23]
            w.writerow(['序' if s==-1 else 'P%02d'%s,cn,timecode(frame),timecode(frame+FRAMES[s]),frame+1,
                        frame+FRAMES[s],FRAMES[s],FRAMES[s]/24.,scene,i,p.name])
    print('Shot list',len(HEADERS),timecode(TOTAL),flush=True)
def credit():
    OUT.mkdir(parents=True,exist_ok=True)
    data=['《碎海》声音素材署名','','发布影片时可将下面的署名放入作品简介。','',AUDIO,'',
          '配乐用到 VSCO 2 Community Edition 和 Meta Piano 的单音采样。画面用到 Poly Haven 的环境光与表面纹理。这些采样和视觉资源按 CC0 提供。',
          'https://github.com/sgossner/VSCO-2-CE','https://github.com/facebookincubator/Meta-open-sound/tree/main/systems/instruments/meta-piano',
          'https://polyhaven.com/license','']
    (OUT/'素材署名.txt').write_text('\n'.join(data),encoding='utf-8-sig')
def cut_tail():
    # Retain the final nineteen and a half seconds with its own exact
    # 936000-sample stereo programme. Use the same first-generation sources.
    target=ROOT/'样片'/'碎海　片尾定稿.mp4'
    shots=[30,31]
    for s in shots:correct(s)
    f=DEV/'tail.mov'
    n,marks=reel(shots,f,'closing')
    assert n==468
    encode(f,target,n,marks,1920,'slow',10,15.25)
    from loupe import analysis,audio
    audio(target,ENTRY[30],n,'hd','closing')
    analysis(target,'closing',ENTRY[30],n,'hd',log=False)
    f.unlink()
    print('Closing proof OK',target,flush=True)
def impact(large=False):
    # The companion to the first eighteen-second reel, starting at the
    # very next frame. Same sound master as the full cut.
    target=ROOT/'样片'/'碎海　瓷裂水生　修订版.mp4'
    previous=target.with_name('碎海　瓷裂水生.mp4')
    shots=list(range(15,21))
    for s in shots:correct(s)
    f=DEV/'breaking.mov'
    n,marks=reel(shots,f,'breaking')
    assert n==432
    encode(f,target,n,marks,1920,'medium',5,15.25)
    from loupe import analysis,audio
    audio(target,ENTRY[15],n,'hd','breaking')
    analysis(target,'breaking',ENTRY[15],n,'hd',log=True)
    if large:
        big=target.with_name('碎海　瓷裂水生　超清.mp4')
        encode(f,big,n,marks,3840,'slow',7,14.0)
        audio(big,ENTRY[15],n,'4k','breaking4k')
        analysis(big,'breaking4k',ENTRY[15],n,'4k',log=False)
    f.unlink()
    from continuity import verify_paths,inspect
    verify_paths()
    peaks=inspect(target,'after')
    assert peaks[61]['scores'][127]<26.,peaks[61]
    # Refresh the original preview link only after checking the new export.
    if not previous.exists() or not previous.samefile(target):
        tmp=previous.with_suffix('.link.part.mp4')
        tmp.unlink(missing_ok=True)
        try:
            os.link(target,tmp)
            os.replace(tmp,previous)
        except PermissionError:
            print('Original link is in use. Revised preview available at',target,flush=True)
        finally:
            tmp.unlink(missing_ok=True)
    print('Impact proof OK',target,flush=True)
def storm():
    # First encounter with the blue cliff and the turn at its foot.
    # Use the final storm camera cuts and the exact final audio time span.
    target=ROOT/'样片'/'碎海　逢山.mp4'
    shots=[1,2,3,4]
    for s in shots:correct(s)
    f=DEV/'bluecliff.mov'
    n,marks=reel(shots,f,'bluecliff')
    assert n==444
    encode(f,target,n,marks,1920,'slow',5,14.7)
    from loupe import analysis,audio
    audio(target,ENTRY[1],n,'hd','bluecliff')
    analysis(target,'bluecliff',ENTRY[1],n,'hd',log=True)
    f.unlink()
    print('Storm proof OK',target,flush=True)
def bridge():
    # The round trip of the paper boat. Preserve the signed 24-bit samples
    # at the same points as in the complete timeline.
    target=ROOT/'样片'/'碎海　天圆.mp4'
    shots=[8,9,10,11]
    for s in shots:correct(s)
    f=DEV/'circle.mov'
    n,marks=reel(shots,f,'circle')
    assert n==384
    encode(f,target,n,marks,1920,'slow',6,14.5)
    from loupe import analysis,audio
    audio(target,ENTRY[8],n,'hd','circle')
    analysis(target,'circle',ENTRY[8],n,'hd',log=True)
    f.unlink()
    print('Crane proof OK',target,flush=True)
def inkwater():
    # Final branch close-up, suspended pigment, refraction and rising coast.
    # The sun streak crosses the nominal edit between shots 23 and 24.
    target=ROOT/'样片'/'碎海　入墨.mp4'
    shots=[22,23,24]
    for s in shots:correct(s)
    f=DEV/'inkwater.mov'
    n,marks=reel(shots,f,'inkwater')
    assert n==336
    encode(f,target,n,marks,1920,'slow',5,14.2)
    from loupe import analysis,audio
    audio(target,ENTRY[22],n,'hd','inkwater')
    analysis(target,'inkwater',ENTRY[22],n,'hd',log=True)
    f.unlink()
    print('Ink proof OK',target,flush=True)
def packets(c):
    for pkt in c.demux(c.streams.video[0]):
        if pkt.pts is not None:yield pkt
def unchanged():
    # The same camera tracks and field order, losslessly remuxed. Compare
    # every coded frame with its individual shot, including the first and last.
    with av.open(str(FILES['mov'])) as m:
        packets_m=packets(m)
        n=0
        for s,p in HEADERS.items():
            with av.open(str(p)) as a:
                k=0
                for x in packets(a):
                    y=next(packets_m)
                    assert x.size==y.size and memoryview(x)==memoryview(y),(s,k,x.size,y.size)
                    assert x.pts*x.time_base==Fraction(k,24)
                    assert y.pts*y.time_base==Fraction(n,24)
                    k+=1;n+=1
                assert k==FRAMES[s]
                print('Shot',p.name,k,'byte-identical ProRes packets',flush=True)
        assert n==TOTAL and next(packets_m,None) is None
        print('Master verified',n,'frames',flush=True)
def release_files():
    d=[*sorted(OUT.glob('*')),ROOT/'样片'/'碎海　片尾定稿.mp4',ROOT/'样片'/'碎海　瓷裂水生　修订版.mp4']
    d+=list((ROOT/'样片').glob('碎海　瓷裂水生　超清.mp4'))
    d+=list((ROOT/'样片').glob('碎海　逢山.mp4'))
    d+=list((ROOT/'样片').glob('碎海　天圆.mp4'))
    d+=list((ROOT/'样片').glob('碎海　入墨.mp4'))
    d+=sorted((ROOT/'原声').glob('*.*'))+sorted((ROOT/'原声'/'分轨').glob('*.wav'))
    d+=sorted(p for p in (ROOT/'原声'/'采样').rglob('*') if p.is_file())
    # These four comparison files are linked by the projection report.
    d+=[TMP/'检查'/'重拍'/f for f in ('水珠连续三帧.jpg','水珠慢放对照.mp4')]
    d+=[TMP/'检查'/f for f in ('对照_4k.png','对照_hd.png')]
    d+=sorted(p for p in (ROOT/'创作').glob('*') if p.suffix in ('.md','.csv','.png'))
    d+=sorted((ROOT/'剧照').glob('*.png'))
    d+=list(HEADERS.values())
    d += [ROOT/'build.ps1',DCC/'制作说明.md',DCC/'requirements.txt']
    for folder in (DCC/'src',DCC/'assets'):
        d+=sorted(p for p in folder.iterdir() if p.is_file() and not p.name.startswith('.'))
    d+=sorted(p for p in DCC.glob('*.blend') if '校样' not in p.name)
    d+=sorted(p for p in (DCC/'缓存').rglob('*') if p.is_file() and p.suffix in ('.pc2','.abc','.vdb'))
    return [p for p in d if p.is_file() and '.part' not in p.name]
def sha():
    rows=[]
    for p in release_files():
        name=p.relative_to(ROOT).as_posix()
        with p.open('rb') as src:
            digest=hashlib.file_digest(src,'sha256').hexdigest()
        rows.append(f'{digest}  {name}')
        if len(rows)%20==1:print(len(rows),name,flush=True)
    assert len(rows)>130
    (DCC/'文件校验.sha256').write_text('\n'.join(rows)+'\n',encoding='utf-8')
    print('SHA-256',len(rows),'files',flush=True)
def validate():
    text=(DCC/'文件校验.sha256').read_text(encoding='utf8')
    for i,row in enumerate(text.splitlines()):
        sig,ref=row.split('  ',1)
        with (ROOT/ref).open('rb') as src:
            assert hashlib.file_digest(src,'sha256').hexdigest()==sig,ref
        if i%25==0:print(i+1,ref,flush=True)
    print('Full hash verification OK',i+1,flush=True)
if __name__=='__main__':
    commands={'list':shotlist,'credits':credit,'storm':storm,'bridge':bridge,'inkwater':inkwater,'tail':cut_tail,'impact':impact,'macro':lambda:impact(True),'packets':unchanged,'hash':sha,'verify':validate}
    for cmd in sys.argv[1:]:commands[cmd]()
