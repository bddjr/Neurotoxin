"""Check the distributable files, not intermediate costume data."""
import json
import hashlib
import subprocess
import sys
from xml.etree import ElementTree as XML
from zipfile import ZipFile
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[2]
with ZipFile(root/'Neurotoxin.sb3') as z:
    assert z.testzip() is None
    doc = json.loads(z.read('project.json'))
    assert doc['extensions']==['pen']
    targets = doc['targets']
    art = set()
    warning, ends = {}, {}
    syringe = {'片尾 / 药液','片尾 / 活塞','片尾 / 针筒'}
    start, bottom, end = 200020, 208412, 208445
    axes = ('横坐标','纵坐标','缩放','方向','虚像')
    for t in targets:
        assert 0<=t['currentCostume']<len(t['costumes'])
        for c in t['costumes']:
            name = c['md5ext']
            art.add(name)
            data = z.read(name)
            assert hashlib.md5(data).hexdigest()==c['assetId']
            xml = XML.fromstring(data)
            assert (xml.get('width'),xml.get('height'),xml.get('viewBox'))==('480','360','0 0 480 360')
            assert all(node.tag.split('}')[-1] in ('svg','g','path','circle','rect','polygon','ellipse','line') for node in xml.iter())
        for bid,obj in t['blocks'].items():
            if obj['next']:
                assert t['blocks'][obj['next']]['parent']==bid
            assert (obj['parent'] is None)==obj['topLevel']
            for entry in obj['inputs'].values():
                for child in entry[1:]:
                    if isinstance(child,str):
                        assert t['blocks'][child]['parent']==bid
        tracks = dict(t['lists'].values())
        if '时刻' in tracks:
            assert tracks['时刻']==sorted(tracks['时刻'])
            assert max(tracks['造型'])<=len(t['costumes'])
            assert len({len(v) for k,v in tracks.items() if k!='索引'})==1
            assert 0<min(tracks['索引'])<=max(tracks['索引'])<len(tracks['时刻'])
            # Check both endpoints of each visible segment, including the last before a hide.
            for i,cid in enumerate(tracks['造型']):
                if not cid:
                    continue
                ms = tracks['时刻'][i]
                name = t['costumes'][cid-1]['name']
                if ms>=2381 and name not in syringe and name not in warning:
                    continue
                assert ms==ends.get(name,start if name in syringe else 0), (name,ms)
                ends[name] = tracks['时刻'][i+1]
                if name=='片尾 / 活塞':
                    assert not ms<bottom<ends[name], (name,ms)
                assert not tracks['拍幅'][i] and not any(tracks[k+'弧'][i] for k in axes), (name,ms)
                for j in (i,i+1):
                    pose = tuple(tracks[k][j] for k in axes)
                    if name in syringe:
                        u = min(1,(tracks['时刻'][j]-start)/(bottom-start))
                        x = (29-62*u)*2/3 if name=='片尾 / 活塞' else 0
                        assert abs(pose[0]-x)<.01 and pose[1:]==(-144,66.67,90,0), (name,ms,pose)
                    else:
                        assert pose==warning.setdefault(name,pose) and pose[-1]==0, (name,ms,pose)
    assert len(warning)==6 and {'三角警告','警告 / WARNING','画面可能引起不适，谨慎观看',
                                'Viewer discretion is advised.'} <= warning.keys()
    assert ends=={**dict.fromkeys(warning,2381),**dict.fromkeys(syringe,end)}, ends
    track = z.read(targets[0]['sounds'][0]['md5ext'])
    assert track==(root/'neurotoxin_audio.mp3').read_bytes()
    assert len(z.namelist()) == len(art)+2
    print('ZIP OK. Identical MP3:',len(track),'bytes. Unique 480x360 SVG paths-only costumes:',len(art))
    print('Total costumes:',sum(len(t['costumes']) for t in targets),'JSON:',len(z.read('project.json')))
    names = {c['name'] for t in targets for c in t['costumes']}
    assert {'画面由 bddjr 使用 GPT 6.3 Astra 制作','使用 Python 脚本生成 SB3 文件，在原版 Scratch 中运行',
            '收束 / 水平光带'} <= names
    assert '音频版权归原作者所有' not in names

    # Reconstruct visible onsets from the packaged tracks, including split titles.
    from collections import defaultdict
    onsets = defaultdict(list)
    for t in targets:
        if not t['name'].startswith('13.'):
            continue
        tracks = dict(t['lists'].values())
        previous = 0
        for ms, cid, ghost in zip(tracks['时刻'], tracks['造型'], tracks['虚像']):
            if cid and not previous:
                name = t['costumes'][cid-1]['name'].split(' / ')[0].lower()
                onsets[ms].append((name,ghost))
            previous = cid
    words = json.loads(Path(__file__).with_name('vocals.json').read_text(encoding='utf-8'))
    for i,line in enumerate(words):
        for text,start,end in line:
            expected = [text.lower()]
            if text.lower()=='dose' and i in (15,17,19,46,48,50):
                expected = list('dose')
            elif text=='neurotoxin':
                expected = ['neur' if i==23 else 'neuro','toxin']
            visible = [n for n,g in onsets[start-17] if g<=5]
            assert all(n in visible for n in expected), (i,text,start,visible)
    print('Checked',sum(map(len,words)),'sung word onsets across',len(words),'lines.')

if '--movie' in sys.argv:
    filename = str(root/'Neurotoxin-preview.mp4')
    reader = subprocess.Popen(['ffmpeg','-loglevel','error','-i',filename,'-an','-vf','scale=96:72,format=gray','-f','rawvideo','pipe:1'],
                              stdout=subprocess.PIPE)
    a = np.frombuffer(reader.communicate()[0],np.uint8).reshape(-1,72,96)
    assert len(a)==6300 and reader.returncode==0
    diffs = np.abs(np.diff(a.astype(np.int16),axis=0)).mean(axis=(1,2))
    low = np.flatnonzero(a.std(axis=(1,2))<3)
    print('Frames:',len(a),'Motion MAD:',np.percentile(diffs,[0,5,50,95,100]),'Near-solid frames:',low)
    print('Minimum 1s mean absolute change:',np.min(np.convolve(diffs,np.ones(30)/30,mode='valid')))
    assert np.min(np.convolve(diffs,np.ones(30)/30,mode='valid'))>.15
