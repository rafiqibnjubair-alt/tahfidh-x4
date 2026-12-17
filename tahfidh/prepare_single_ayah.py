#!/usr/bin/env python3
"""Experimental single-ayah pack from the pinned, matching QCF page images.
Never cut a measured glyph or invent text. Ambiguous source crops are unavailable.
"""
import json,struct,zlib,sys,math
from pathlib import Path
from collections import defaultdict
from PIL import Image
src,out=map(Path,sys.argv[1:])
W,H=480,672
out.mkdir(parents=True,exist_ok=True)
pieces=defaultdict(list); marks=defaultdict(int); pages={}; unsafe={}
def rect(b): return (b['x'],b['y'],b['x']+b['width'],b['y']+b['height'])
def intersection(a,b):
    x,y=max(a[0],b[0]),max(a[1],b[1]); X,Y=min(a[2],b[2]),min(a[3],b[3])
    return (x,y,X,Y) if x<X and y<Y else None
def has_ink(im): return im.point(lambda p:255 if p<245 else 0).getbbox() is not None
for p in range(1,605):
    im=Image.open(src/'images/hafs'/f'{p:03}.webp').convert('L')
    geom=json.loads((src/'coordinates/ayah'/f'{p:03}.json').read_text())
    layout=json.loads((src/'layout'/f'page-{p:03}.json').read_text())
    assert geom['coordinate_system']==layout['coordinate_system']=='hafs-qcf-v1-rendered-1'
    assert im.size==(geom['reference_width'],geom['reference_height'])
    lines={l['line']:l['glyphs'] for l in layout['lines']}
    for ay in geom['ayahs']:
        key=(ay['surah'],ay['ayah']); ident=f'{key[0]}:{key[1]}'
        pages.setdefault(key,p); marks[key]+=len(ay['markers'])
        for seg in sorted(ay['segments'],key=lambda s:s['line']):
            b=rect(seg); assert 0<=b[0]<b[2]<=im.width and 0<=b[1]<b[3]<=im.height
            own=[]; foreign=[]
            for glyph in lines[seg['line']]:
                if glyph.get('box') is None: continue
                g=rect(glyph['box'])
                if glyph.get('ayah_id')==ident: own.append(g)
                else: foreign.append(g)
            if not own or any(intersection(g,b)!=g for g in own):
                unsafe[key]='glyph geometry mismatch'; continue
            # Do not copy ink that may belong to an adjacent verse.
            if any(has_ink(im.crop(c)) for g in foreign if (c:=intersection(g,b))):
                unsafe[key]='adjacent glyph ink intersects crop'; continue
            # Divide a source line only in a gap between glyph bounding boxes.
            # Treat each group of intersecting glyph x-ranges as indivisible.
            spans=[]
            for x,_,X,_ in sorted(own):
                if spans and x<=spans[-1][1]: spans[-1][1]=max(spans[-1][1],X)
                else: spans.append([x,X])
            cuts=[(a[1]+b_[0])//2 for a,b_ in zip(spans,spans[1:])]
            cuts=[x for x in cuts if b[0]<x<b[2] and not has_ink(im.crop((x,b[1],x+1,b[3])))]
            # Reading order is right to left. Prefer a target of 365 source pixels.
            right=b[2]
            while right>b[0]:
                if right-b[0]<=365: left=b[0]
                else:
                    eligible=[x for x in cuts if max(b[0],right-365)<=x<right]
                    if eligible: left=min(eligible)
                    else:
                        earlier=[x for x in cuts if b[0]<x<right]
                        left=max(earlier) if earlier else b[0]
                # All source columns retained, including the cut's blank column.
                crop=im.crop((left,b[1],right,b[3]))
                if has_ink(crop): pieces[key].append(crop)
                right=left
assert len(pages)==6236 and len(marks)==6236
counts=[0]*114
for s,a in pages: counts[s-1]=max(counts[s-1],a)
assert sum(counts)==6236 and all((s,a) in pages for s,n in enumerate(counts,1) for a in range(1,n+1))
assert all(n==1 for n in marks.values())
report=[]
for (s,a),p in sorted(pages.items()):
    k=(s,a); chunks=pieces[k]
    if not chunks or k in unsafe:
        report.append({'surah':s,'ayah':a,'reason':unsafe.get(k,'missing ink')})
        continue
    # Uniform scale within an ayah, limited by the widest indivisible crop.
    scale=min(1.7 if len(chunks)<=2 else 1.15,432/max(c.width for c in chunks),110/max(c.height for c in chunks))
    rows=[c.resize((max(1,round(c.width*scale)),max(1,round(c.height*scale))),Image.Resampling.LANCZOS) for c in chunks]
    frames=[]; group=[]; used=0
    for row in rows:
        if group and used+20+row.height>H-40:
            frames.append(group);group=[];used=0
        used+=(20 if group else 0)+row.height;group.append(row)
    if group:frames.append(group)
    assert 1<=len(frames)<=255
    d=out/f'{s:03}';d.mkdir(exist_ok=True)
    path=d/f'{a:03}.ayp'
    with path.open('wb') as f:
        f.write(struct.pack('<4s4H',b'AY01',s,a,p,len(frames)))
        for group in frames:
            image=Image.new('L',(W,H),255)
            y=(H-sum(row.height for row in group)-20*(len(group)-1))//2
            for row in group:
                image.paste(row,((W-row.width)//2,y));y+=row.height+20
            ink=image.point(lambda v:255 if v<205 else 0).convert('1',dither=Image.Dither.NONE)
            bb=ink.getbbox()
            assert bb and bb[0]>=20 and bb[2]<=W-20 and bb[1]>=16 and bb[3]<=H-16
            raw=ink.tobytes();assert len(raw)==W*H//8
            f.write(struct.pack('<I',zlib.crc32(raw)&0xffffffff));f.write(raw)
raw=struct.pack('<114H',*counts)
(out/'counts.bin').write_bytes(b'AYI1'+struct.pack('<I',zlib.crc32(raw)&0xffffffff)+raw)
(out/'REVIEW-REQUIRED.txt').write_text('Candidate only. Full visual verification against authoritative text required. No READY marker. Unavailable verses must not be guessed.\n')
(out/'report.json').write_text(json.dumps({'total':6236,'available':6236-len(report),'unavailable':report},indent=2))
print('Candidate ayahs:',6236-len(report),'Unavailable for review:',len(report))
