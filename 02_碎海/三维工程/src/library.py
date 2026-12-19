"""Acquire individual, open-licensed recordings, not whole music cues."""
from world import *
import json,hashlib,urllib.request as ur,urllib.parse as up,time,re,concurrent.futures as cf
BANK=ROOT/'原声'/'采样'
INDEX=BANK/'sources.json'
VS='sgossner/VSCO-2-CE'
META='facebookincubator/Meta-open-sound'
def index():
    old=ROOT.parent/'01_归潮'
    db=old/'工作区/音色索引'
    prev=old/'原声/采样'
    if INDEX.exists() and 'cloth1.ogg' in json.loads(INDEX.read_bytes()):return json.loads(INDEX.read_bytes())
    q=json.loads((prev/'samples.json').read_bytes())
    out={k:v for k,v in q.items() if k.split('.')[0] not in ('gate','motor','lever','clink','anvil','chain','anchor')}
    def add(repo,record,label,p):
        out[label]=['https://raw.githubusercontent.com/'+repo+'/'+record['sha']+'/'+up.quote(p['path']),p['sha'],p['size']]
    recordings={
        'ceramic':'CERMImpt_CeramicSmallImpact_OS_01',
        'wood':'WOODImpt_LargeWoodDrop_OS_01',
        'drag':'WOODFric_LargeWoodMetalDrag_OS_01',
        'oak1':'WOODFric_CreaksCreepy_OS_01',
        'oak2':'WOODFric_CreaksCreepy_OS_02',
        'glass':'GLASBrk_GlassBottleBreak_OS_01',
        'tink':'GLASImpt_GlassBottleDrop_OS_01',
        'leaf':'VEGELeaf_MovementThroughBushes_OS_01',
        'room':'AMBHome_RoomTone_LOOP_01',
        'trees':'WINDVege_LightWindTreesBirds_LOOP_01',
        'lake':'AMBLake_LakeShore_LOOP_01',
        'beach':'AMBSea_BeachWavesStonesBirds_LOOP_01',
        'water0':'BOATRow_RowboatOarRowing_OS_01',
        'water1':'BOATRow_RowboatOarRowing_OS_03',
        'water2':'BOATRow_RowboatOarRowing_OS_05',
        'falls':'WATRFall_Waterfall_LOOP_01',
        'river':'WATRFlow_River_LOOP_01',
        'pages':'PAPRHndl_BookPageTurns_OS_01',
        'crumple':'PAPRHndl_PaperCrumple_OS_01',
        'torn':'PAPRRip_PaperTear_OS_01',
        'wisp':'PAPRImpt_PaperBallDrop_OS_01',
        'flag':'CLOTHFlp_FlagFlapping_LOOP_01',
        **{f'cloth{i}':f'CLOTHMvmt_ClothingMovement_OS_0{i}' for i in range(1,5)},
        'book':'OBJBook_BookOpen_OS_01',
        'swish1':'SWSH_Swoosh_OS_01',
        'swish2':'SWSH_Swoosh_OS_04',
    }
    m=json.loads((db/'piano.json').read_bytes())
    cand={Path(x['path']).stem:x for x in m['tree'] if 'oculus-audio-pack/ogg/' in x['path']}
    for key,rec in recordings.items():
        if rec in cand:add(META,m,key+'.ogg',cand[rec])
        else:print('skipped',key)
    s=json.loads((db/'strings.json').read_bytes())
    choose=[('flute','Woodwinds/Flute/susNV',r'NV_([ACEG][34])_v1_1.wav'),
            ('breath','Woodwinds/Flute/expvib',r'expvib_([ACEG][34])_v1_1.wav'),
            ('reed','Woodwinds/Clarinet/susLong',r'Long_([A-G]#?[23])_v1_rr1_sum.wav'),
            ('solo','Strings/Solo Violin/Arco Vib',r'Vib_([A-G]#?[345])_p.wav'),
            ('trem','Strings/Violin Section/Trem',r'Trem_([A-G]#?[234])_v1.wav')]
    for k,dir0,regex in choose:
        for p in s['tree']:
            if p['path'].startswith(dir0+'/') and p['type']=='blob':
                m=re.search(regex,p['path'])
                if m:add(VS,s,k+'_'+m[1]+'.wav',p)
    return out
def verify(body,sha,length):
    return len(body)==length and hashlib.sha1(b'blob '+str(len(body)).encode()+b'\0'+body).hexdigest()==sha
def load(req):
    name,(url,sha,n)=req
    out=BANK/name
    if out.is_file() and verify(out.read_bytes(),sha,n):return
    source=ROOT.parent/'01_归潮/原声/采样'/name
    if source.is_file():
        data=source.read_bytes()
        if verify(data,sha,n):
            out.write_bytes(data)
            return
    assert url.startswith(('https://raw.githubusercontent.com/'+VS+'/', 'https://raw.githubusercontent.com/'+META+'/'))
    for i in range(4):
        try:
            with ur.urlopen(ur.Request(url,headers={'User-Agent':'Ceramic-Film / audio library'}),timeout=28) as r:data=r.read()
            assert verify(data,sha,n)
            out.write_bytes(data)
            return
        except Exception as e:
            if i==3:print('UNAVAILABLE',name,e,flush=True);return
            time.sleep(i+2)
if __name__=='__main__':
    BANK.mkdir(exist_ok=True)
    q=index()
    print(len(q),round(sum(x[2] for x in q.values())/1.e6,2),'MB',flush=True)
    INDEX.write_text(json.dumps(q,indent=1,ensure_ascii=False),encoding='utf8')
    with cf.ThreadPoolExecutor(max_workers=4) as w:list(w.map(load,q.items()))
    print('Not fetched:',[n for n in q if not (BANK/n).exists()],flush=True)
