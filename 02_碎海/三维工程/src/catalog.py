"""Validate the artwork and stock resources actually retained in the project."""
from world import *
import json,hashlib,csv
from credits import AUDIO
def audio():
    d=ROOT/'原声'/'采样'
    db=json.loads((d/'sources.json').read_bytes())
    for name,(url,expected,length) in db.items():
        data=(d/name).read_bytes()
        sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        assert sha==expected and len(data)==length,name
    print(len(db),'audio and license files verified')
def art():
    idx={}
    root=TMP/'cache'
    for kind in ['hdris','textures']:idx.update(json.loads((root/f'assets_t={kind}.json').read_bytes()))
    rows=[]
    for meta in sorted(root.glob('files_*.json')):
        key=meta.stem[6:]
        authors='、'.join(idx[key]['authors'])
        db=json.loads(meta.read_bytes())
        for p in sorted(ART.glob(key+'_*')):
            c,size=p.stem[len(key)+1:].rsplit('_',1)
            record=db[c][size][p.suffix[1:]]
            dig=hashlib.md5(p.read_bytes()).hexdigest()
            assert dig==record['md5'],p
            rows.append([p.name,authors,'CC0','https://polyhaven.com/a/'+key,record['url'],dig])
    assert len(rows)==len([p for p in ART.iterdir() if p.suffix.lower() in ['.hdr','.jpg']])
    with (ROOT/'创作'/'环境与材质来源.csv').open('w',encoding='utf-8-sig',newline='') as handle:
        w=csv.writer(handle)
        w.writerow(['文件','作者','许可','页面','原文件','MD5'])
        w.writerows(rows)
    print(len(rows),'environment and material maps verified')
def instructions():
    lines=['# 《碎海》素材与声音署名','',
        '影片的三维场景、摄影机运动、模拟、书法时序、编曲和剪辑在本项目中制作。画内只出现「海」「碎海」和「舟」。','',
        '## 声音','',
        '音效素材的署名已写入成片和有声样片的文件注释中。若发布平台会移除文件注释，可将下面这段文字一并放入作品简介。','',
        '> '+AUDIO,'',
        '音乐包含自行编写的拨弦合成音色、[VSCO 2 Community Edition](https://github.com/sgossner/VSCO-2-CE) 与 [Meta Piano](https://github.com/facebookincubator/Meta-open-sound/tree/main/systems/instruments/meta-piano) 的单音采样。两套乐器采样随附的许可均为 CC0。','',
        '可在 [Meta Open Sound](https://github.com/facebookincubator/Meta-open-sound/tree/main/corpora/oculus-audio-pack) 查阅录音来源。[音效署名原文](../原声/采样/Oculus_ATTRIBUTION.md)和[逐文件来源及哈希](../原声/采样/sources.json)与许可原文保存在「原声/采样」。','',
        '## 画面','',
        '使用 ImageGen 制作静态美术素材。书法原稿与本轮提供的黑字参考图一致。动画在三维场景中逐帧渲染，题字用笔画路径、扩散场和粒子合成。没有使用视频生成模型。','',
        '环境光与实物表面细节选自 [Poly Haven](https://polyhaven.com/license)，按 CC0 使用。下表列出正片取用的主要资源。试光时保留的其他资源也列入[完整索引](环境与材质来源.csv)。','',
        '| 用途 | 资源 | 作者 |','| --- | --- | --- |']
    for purpose,slug,by in [
        ('风暴环境','approaching_storm','Greg Zaal'),
        ('破晓环境','kloppenheim_06_puresky','Greg Zaal、Jarod Guest'),
        ('案面木纹','fine_grained_wood','Rob Tuytel'),
        ('木器磨损','dark_wooden_planks','Amal Kumar'),
        ('石板地面','slate_floor','Dimitrios Savva'),
        ('松树树皮','knotted_pine_bark','Dimitrios Savva'),
        ('山岩','rock_face_03','Dario Barresi、Rico Cilliers'),
        ('岩苔','mossy_rock','Rob Tuytel'),
        ('峭壁','marble_cliff_05','Amal Kumar'),
        ('断面层理','rock_wall_09','Dimitrios Savva')]:
        lines.append(f'| {purpose} | [{slug}](https://polyhaven.com/a/{slug}) | {by} |')
    (ROOT/'创作'/'素材与声音署名.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':
    audio();art();instructions()
