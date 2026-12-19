"""One-off optical pickup of the morning waterline. Retain the first
exposure until every frame of the new cut and reel has been verified."""
from expose import *
from lap import CLOSE
box=TMP/'film'/'Mirror'
changes=(25,30,31)
def first():
    box.mkdir(exist_ok=True)
    retakes=[]
    for s in changes:
        p=finish.path(s)
        if not valid(s):continue
        old=box/p.name
        if not old.exists():
            if (box/'published').exists():continue
            os.link(p,old)
            shots=(ROOT/'剧照').glob(f'P{s:02d}　*.png')
            for q in shots:
                if not (box/q.name).exists():shutil.copyfile(q,box/q.name)
            if s==31:
                for q in (ROOT/'剧照').glob('片尾　*.png'):
                    if not (box/q.name).exists():shutil.copyfile(q,box/q.name)
                proof=ROOT/'样片'/'碎海　片尾定稿.mp4'
                if not (box/proof.name).exists():shutil.copyfile(proof,box/proof.name)
        if p.samefile(old):retakes.append(s)
    return retakes
if __name__=='__main__':
    retakes=first()
    print('Retakes pending',retakes,flush=True)
    args=argparse.Namespace(shots=list(range(25,32)),quality=2,lens=None,temporal=None,single=False,reshoots=retakes)
    run(args)
    if all(valid(s) and (not (box/finish.path(s).name).exists() or not finish.path(s).samefile(box/finish.path(s).name)) for s in args.shots):
        (box/'published').write_text('Printed. Verify with mirrorcheck.py\n',encoding='utf8')
        print('Optical pickup ready',flush=True)
