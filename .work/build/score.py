"""Timed vector tracks. Screen coordinates, clockwise angles and opacity [0,1]."""
from dataclasses import dataclass
from functools import lru_cache
from math import ceil, sin, cos, pi, radians, sqrt, exp
from pathlib import Path
import random
import re
import json
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.boundsPen import BoundsPen

ROOT = Path(__file__).resolve().parents[2]
K, RED, WINE, BONE, PINK, MINT = '#100e16', '#ff2949', '#8c1235', '#ffffff', '#ffabae', '#64f5e1'
GREY, DEEP, TEAL, INK = '#837383', '#360e24', '#133c42', '#070810'
SCARLET, CHERRY, GARNET = '#ff2838', '#c9102b', '#530a19'
B = 10/29
BEAT = 2.38069
GRAPHIC_LEAD = .08
TAU = 2*pi


def lrc(name):
    return [(int(m)*60+float(s), words.strip()) for m, s, words in
            re.findall(r'\[(\d+):([\d.]+)\](.*)', (ROOT/name).read_text(encoding='utf-8-sig'))
            if int(m)*60+float(s) > 8]


en, cn = lrc('lyric.txt'), lrc('tlyric.txt')
assert [a for a, _ in en] == [b for b, _ in cn]
for i, (t, words) in enumerate(en):
    if words.startswith('Sinking'):
        cn[i], cn[i+1] = cn[i+1], cn[i]
lines = [(t, words, cn[i][1]) for i, (t, words) in enumerate(en)]

# Hand-marked on the MP3 vocal stem and checked against the source video.
# The final verse says "Breathe" in the video, "Breath" in the LRC.
vocals = json.loads(Path(__file__).with_name('vocals.json').read_text(encoding='utf-8'))
assert len(vocals) == len(lines)
last_end = 0
for index, row in enumerate(vocals):
    expected = lines[index][1].replace('Breath me in', 'Breathe me in')
    assert re.findall(r"[a-z]+(?:'[a-z]+)?",expected.lower()) == [
        token.lower().rstrip('?') for token,_,_ in row], index
    for token, start, stop in row:
        assert last_end <= start < stop <= 210000 and stop-start >= 66, (index,token)
        last_end = stop


def sat(t):
    return min(1, max(0, t))


def out(t):
    return 1-(1-sat(t))**3


def into(t):
    return sat(t)**3


def smooth(t):
    return .5-.5*cos(pi*sat(t))


def back(t):
    t = sat(t)-1
    return 1+2.5*t**3+1.5*t*t


def mix(a, b, t):
    return a+(b-a)*t


def fmt(n):
    return f'{n:.3f}'.rstrip('0').rstrip('.') or '0'


def g(xml, x=0, y=0, a=0, sx=1, sy=None, opacity=1):
    return (f'<g transform="translate({fmt(x)} {fmt(y)}) rotate({fmt(a)}) '
            f'scale({fmt(sx)} {fmt(sx if sy is None else sy)})" opacity="{fmt(opacity)}">{xml}</g>')


def paint(f, s, w, alpha=1):
    st = f' stroke="{s}" stroke-width="{fmt(w)}"' if s else ''
    return f' fill="{f or "none"}"{st} opacity="{fmt(alpha)}"'


def path(d, f=None, s=None, w=1, op=1):
    return f'<path d="{d}"{paint(f,s,w,op)}/>'


def circle(x, y, r, f=None, s=None, w=1, op=1):
    return f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(r)}"{paint(f,s,w,op)}/>'


def rect(x, y, w, h, f=None, s=None, sw=1, op=1, r=0):
    return (f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" '
            f'rx="{fmt(r)}"{paint(f,s,sw,op)}/>')


def svg(contents):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360" viewBox="0 0 480 360">'
            f'<g transform="translate(240 180)" stroke-linejoin="round" stroke-linecap="round">{contents}</g></svg>')


@dataclass(frozen=True)
class Art:
    name: str
    xml: str
    width: float = 480
    height: float = 360


faces = {'heavy':'impact.ttf', 'italic':'georgiaz.ttf', 'book':'georgiai.ttf',
         'mono':'JetBrainsMono-Bold.ttf', 'sans':'ariblk.ttf', 'narrow':'ARIALNB.TTF',
         'cn':'Noto Sans SC Bold (TrueType).otf', 'seal':'Source Han Serif SC Heavy (TrueType).ttf',
         'symbol':'seguisym.ttf'}


@lru_cache(None)
def font(face):
    ft = TTFont('C:/Windows/Fonts/'+faces[face], fontNumber=0, lazy=True)
    return ft.getBestCmap(), ft.getGlyphSet(), ft['head'].unitsPerEm


@lru_cache(None)
def glyph(face, ch):
    cmap, gs, em = font(face)
    if ord(ch) not in cmap:
        for fb in ('cn','symbol','heavy'):
            if ord(ch) in font(fb)[0]:
                return glyph(fb, ch)
        raise ValueError(f'no glyph: {ch!r}')
    item = gs[cmap[ord(ch)]]
    p = SVGPathPen(gs, ntos=lambda v: str(round(v)))
    bounds = BoundsPen(gs)
    item.draw(p)
    item.draw(bounds)
    return p.getCommands(), bounds.bounds, item.width, em


@lru_cache(None)
def lettering(text, face='heavy', tracking=0):
    raw, coords, dx = [], [], 0
    for ch in text.replace('\xa0',' '):
        d, bbox, w, em = glyph(face, ch)
        if bbox:
            x1,y1,x2,y2 = bbox
            coords.append((dx+x1/em, y1/em, dx+x2/em, y2/em))
            raw.append((d,dx,em))
        dx += w/em+tracking
    x1,y1 = min(r[0] for r in coords), min(r[1] for r in coords)
    x2,y2 = max(r[2] for r in coords), max(r[3] for r in coords)
    return raw, x1,y1,x2,y2


def typepath(text, width, col=BONE, face='heavy', tracking=0, height=None, outline=None, sw=1, segment=None):
    raw,x1,y1,x2,y2 = lettering(text,face,tracking)
    fx = width/(x2-x1)
    fy = fx if height is None else height/(y2-y1)
    a = []
    for d,dx,em in (raw if segment is None else raw[slice(*segment)]):
        t = f'translate({fmt((dx-(x2+x1)/2)*fx)} {fmt((y1+y2)/2*fy)}) scale({fx/em:.7f} {-fy/em:.7f})'
        st = f' stroke="{outline}" stroke-width="{fmt(sw*em/fx)}"' if outline else ''
        a.append(f'<path transform="{t}" d="{d}" fill="{col}"{st}/>')
    return ''.join(a)


def label(text, x, y, width, col=BONE, face='mono', angle=0, track=.08, height=None):
    return g(typepath(text,width,col,face,track,height),x,y,angle)


@lru_cache(None)
def word(text, style='bold', col=BONE, face='heavy', ratio=1, track=0, segment=None):
    raw,x1,y1,x2,y2 = lettering(text, face, track)
    aspect = (x2-x1)/(y2-y1)*ratio
    w = min(445, 284*aspect)
    h = w/aspect
    st = min(7,h*.047)
    outline = K if col != K else BONE
    d = ''
    left,right = -w/2-15,w/2+15
    name = text
    if segment is not None:
        # Keep the entire typeset line's origin, em size and baseline on each
        # individual costume. Split the printed bands at the inter-word gaps.
        start,stop = segment
        name = ''.join(text.split())[start:stop].lstrip('-')
        gap = glyph(face,' ')[2]/glyph(face,' ')[3]+track
        def split(j):
            return (raw[j][1]-(x1+x2+gap)/2)*w/(x2-x1)
        if start:
            left = split(start)
        if stop<len(raw):
            right = split(stop)
    if style in ('slug','tag','note','strip'):
        bg = {'slug':SCARLET,'tag':K,'note':BONE,'strip':CHERRY}[style]
        pad = min(26,h*.27)
        if style in ('slug','strip'):
            d += rect(left+3,-h/2-pad+5,right-left,h+2*pad,K)
        d += rect(left,-h/2-pad,right-left,h+2*pad,bg)
        if style == 'tag' and (not segment or not segment[0]):
            d += rect(left,-h/2-pad,10,h+2*pad,SCARLET)
    if style == 'cut':
        shadow = CHERRY if col==BONE else BONE
        d += g(typepath(text,w,shadow,face,track,h,K,st,segment),5,7)
    if style == 'line':
        d += typepath(text,w,'none',face,track,h,col,max(1.8,h*.028),segment)
    else:
        if style in ('cut','bold'):
            d += typepath(text,w,col,face,track,h,outline,st*1.8,segment)
        d += typepath(text,w,col,face,track,h,segment=segment)
    return Art(name,d,w,h)


@dataclass
class Clip:
    start: float
    end: float
    pic: Art
    fn: object
    hit: float

    def pose(self, t):
        u = sat((t-self.start)/(self.end-self.start))
        x,y,width,a,alpha = self.fn(u, u*(self.end-self.start))
        scale = width/self.pic.width*100
        return (x-240,180-y,max(1.5,min(scale,150)),90+a,100*(1-sat(alpha)))


voice_layers = [f'v{i}' for i in range(max(map(len,vocals)))]
layers = {
    'base':'01 / 色场', 'wall':'02 / 印刷底纹', 'halo':'03 / 共振', 'shade':'04 / 残像',
    'orbit':'05 / 轨道', 'arc':'06 / 导线', 'unit':'07 / 标本', 'sub':'08 / 内核',
    'detail':'09 / 机械', 'glint':'10 / 高光',
    **{f'f{i}':f'11.{i+1} / 碎片' for i in range(7)},
    'echo':'12 / 回声',
    **{key:f'13.{i+1} / 声部' for i,key in enumerate(voice_layers)},
    'trans':'14 / 译词', 'top':'15 / 前景', 'grain':'16 / 网印', 'wipe':'17 / 快门',
}
tracks = {k:[] for k in layers}


def add(layer, a, b, art, fn, hit=0):
    if b-a < .009:
        return
    if layer != 'trans' and layer not in voice_layers:
        lead = min(GRAPHIC_LEAD, max(0, a))
        a -= lead
        b -= lead
    tracks[layer].append(Clip(a,b,art,fn,hit))


def move(layer, a, b, art, start, end=None, ease=lambda u:u, hit=0):
    def full(p):
        return tuple(p)+(0,1)[len(p)-3:]
    q, r = full(start), full(end or start)
    add(layer,a,b,art,lambda u,t:[mix(i,j,ease(u)) for i,j in zip(q,r)],hit)


def check():
    for layer, items in tracks.items():
        items.sort(key=lambda c:c.start)
        for left,right in zip(items,items[1:]):
            if left.end > right.start+.0001:
                raise ValueError(f'overlap {layer}: {left.pic.name} {left.start}-{left.end} / '
                                 f'{right.pic.name} {right.start}-{right.end}')


def fit(clip, aid):
    # Estimate quadratic Bezier coefficients, splitting until the projected error is subpixel.
    def part(a, b, p, q):
        dt = b-a
        m = (a+b)//2
        mid = clip.pose(m/1000)
        k = [4*(v-.5*(x+y)) for x,y,v in zip(p,q,mid)]
        def good(t):
            u = (t-a)/dt
            return all(abs(x+(y-x)*u+u*(1-u)*z-v)<eps for x,y,z,v,eps in
                       zip(p,q,k,clip.pose(t/1000),(.65,.65,.28,.35,1.4)))
        if dt>39 and (dt>255 or not (good(round(a+.25*dt)) and good(round(a+.75*dt)))):
            yield from part(a,m,p,mid)
            yield from part(m,b,mid,q)
        else:
            yield [a,aid,*p,*[0 if abs(v)<.18 else v for v in k],clip.hit]
    a,b = round(clip.start*1000),round(clip.end*1000)
    p, q = clip.pose(a/1000),clip.pose(b/1000)
    yield from part(a,b,p,q)
    yield [b,0,*q,0,0,0,0,0,0]


def encode(items):
    pics, ids = [], {}
    timeline = [[0,0,0,0,100,90,100,0,0,0,0,0,0]]
    for clip in items:
        if clip.pic.xml not in ids:
            pics.append(clip.pic)
            ids[clip.pic.xml] = len(pics)
        timeline.extend(fit(clip,ids[clip.pic.xml]))
    timeline.append([999999,0,0,0,100,90,100,0,0,0,0,0,0])
    def rnd(v):
        v = round(v,2)
        return int(v) if v==int(v) else v
    data = [[rnd(n) for n in arr] for arr in zip(*timeline)]
    from bisect import bisect_right
    data.append([bisect_right(data[0], k*250) for k in range(860)])
    return pics,data
