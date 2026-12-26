# v5 visual system for the Count Stock briefing (Yuri, 21/12: "too much empty screen, amateur design").
# All 24 scenes are in scenes5.py; admin screens run on a laptop, counter screens on a phone.
# - Captions live in their own band at the bottom; every other element stays inside #stage (y < 930).
# - Something moves at all times: drifting background, phone float, camera moves, hand, illustrations.
# - Real app screens inside a phone with a camera (zoom/pan), a hand that taps and types, isometric drawings.
# Run: python3 -I v5.py -> v5.html ; node overlap.mjs 0.1 (must say "no overlaps") ; node render.mjs ... ; python3 -I mix.py silent out
import json, re, html, math, os, subprocess, random

VO = json.load(open('vo-durations.json'))
NAR = {s['id']: s['text'] for s in json.load(open('narration.json'))}
BOX = json.load(open('assets/shots/boxes.json'))
OUT = os.environ.get('OUT', 'v5.html')

STAGE_H = 930
K = 0.5                                    # shot px (780 x 1688) -> phone screen px (390 x 844)
BZ = 14                                    # bezel
AMBER, GREEN, RED, CYAN = '#FFB547', '#2BD17E', '#FF5A5F', '#7FD3FF'

els, caps, tw = [], [], []
uid = [0]
def nid(p='e'):
    uid[0] += 1
    return f'{p}{uid[0]}'
def r2(x): return round(x, 3)
def T(s): tw.append(s)

def clip(inner, start, dur, style='', cls='', id_=None, to=None):
    id_ = id_ or nid()
    (to if to is not None else els).append(
        f'<div id="{id_}" class="clip {cls}" data-start="{r2(start)}" data-duration="{r2(max(dur, 0.05))}" style="{style}">{inner}</div>')
    return id_

def fade_in(sel, t, d=0.45, y=18, x=0):
    T(f"tl.fromTo('{sel}',{{opacity:0,y:{y},x:{x}}},{{opacity:1,y:0,x:0,duration:{d},ease:'power3.out'}},{r2(t)});")
def pop(sel, t, d=0.5, s0=0.5):
    T(f"tl.fromTo('{sel}',{{opacity:0,scale:{s0}}},{{opacity:1,scale:1,duration:{d},ease:'back.out(2)'}},{r2(t)});")
def out(sel, t, d=0.35, y=-14):
    T(f"tl.to('{sel}',{{opacity:0,y:{y},duration:{d},ease:'power2.in'}},{r2(t)});")

# ---------- narration timing ----------
def weight(s): return len(s) + 7 * len(re.findall(r'[.?!]', s)) + 3 * len(re.findall(r'[,:]', s))

SPLITS = {}                                # sid -> (phrase, gap seconds, cut seconds in the wav)
def silence_cut(sid, est):
    """Real pause in the voice nearest to the estimated time, to cut the clip there."""
    err = subprocess.run(['ffmpeg', '-hide_banner', '-i', f'assets/vo/{sid}.wav', '-af', 'silencedetect=noise=-38dB:d=0.12', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', err)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
    mids = [(a + b) / 2 for a, b in zip(st, en)]
    return min(mids, key=lambda m: abs(m - est))

def split_voice(sid, phrase, gap):
    text = NAR[sid]; i = text.index(phrase)
    est = VO[sid] * weight(text[:i]) / weight(text)
    cut = silence_cut(sid, est)
    SPLITS[sid] = (phrase, gap, cut)

def wt(sid, phrase, v0, k=0.0):
    text = NAR[sid]; i = text.find(phrase)
    assert i >= 0, (sid, phrase)
    t = VO[sid] * weight(text[:i]) / weight(text)
    if sid in SPLITS:
        p, gap, cut = SPLITS[sid]
        j = text.index(p)
        if i >= j:                         # re-anchor on the real cut, so later cues follow the delayed second part
            t = cut + gap + (VO[sid] - cut) * (weight(text[j:i]) / max(weight(text[j:]), 1))
        else:
            t = cut * weight(text[:i]) / max(weight(text[:j]), 1)
    return v0 + t + k

def chunks(text):
    out_ = []
    for s in re.split(r'(?<=[.?!])\s+', text.strip()):
        if len(s) <= 84: out_.append(s); continue
        cur = ''
        for p in re.split(r'(?<=,)\s+', s):
            if cur and len(cur) + len(p) + 1 > 84: out_.append(cur); cur = p
            else: cur = (cur + ' ' + p).strip()
        if cur: out_.append(cur)
    return out_

def captions(sid, v0, end):
    text = NAR[sid]; cs = chunks(text); pos = 0; starts = []
    for c in cs:
        i = text.index(c, pos); pos = i + len(c)
        starts.append(wt(sid, c[:25], v0))
    starts.append(end)
    for c, a, b in zip(cs, starts, starts[1:]):
        cid = clip(f'<span>{html.escape(c)}</span>', a, b - a, cls='cap', to=caps)
        T(f"tl.fromTo('#{cid}',{{opacity:0}},{{opacity:1,duration:0.15}},{r2(a)});")

def voice(sid, v0):
    if sid in SPLITS:
        p, gap, cut = SPLITS[sid]
        os.makedirs('assets/vo5', exist_ok=True)
        a, b = f'assets/vo5/{sid}-a.wav', f'assets/vo5/{sid}-b.wav'
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', f'assets/vo/{sid}.wav', '-t', str(cut), a], check=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(cut), '-i', f'assets/vo/{sid}.wav', b], check=True)
        els.append(f'<audio id="{nid("vo")}" src="{a}" data-start="{r2(v0)}" data-duration="{r2(cut)}"></audio>')
        els.append(f'<audio id="{nid("vo")}" src="{b}" data-start="{r2(v0 + cut + gap)}" data-duration="{r2(VO[sid] - cut)}"></audio>')
        return VO[sid] + gap
    els.append(f'<audio id="{nid("vo")}" src="assets/vo/{sid}.wav" data-start="{r2(v0)}" data-duration="{VO[sid]}"></audio>')
    return VO[sid]

TL = [0.0]
def scene(sid, pre=0.9, post=1.3):
    s = TL[0]; v0 = s + pre
    v = voice(sid, v0)
    e = v0 + v + post
    captions(sid, v0, e - 0.4)
    TL[0] = e
    return s, v0, e, (lambda phrase, k=0.0: wt(sid, phrase, v0, k))

# ---------- headings and cards ----------
def heading(num, kicker, title, s, e):
    words = ' '.join(f'<span class="w"><span>{html.escape(w)}</span></span>' for w in title.split())
    hid = clip(f'<div class="kick"><b>{num}</b>{kicker}</div><div class="ttl">{words}</div><div class="bar"></div>', s, e - s, 'left:120px;top:58px;width:1150px')
    T(f"tl.fromTo('#{hid} .kick',{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.5,ease:'power3.out'}},{r2(s + 0.2)});")
    T(f"tl.fromTo('#{hid} .w>span',{{yPercent:110}},{{yPercent:0,duration:0.65,ease:'power3.out',stagger:0.07}},{r2(s + 0.3)});")
    T(f"tl.fromTo('#{hid} .bar',{{width:0}},{{width:140,duration:0.8,ease:'power3.inOut'}},{r2(s + 0.6)});")
    out(f'#{hid}', e - 0.45)
    return hid

def hx(inner, t, end, style, anim='fade', cls=''):
    hid = clip(inner, t, end - t, style, cls)
    if anim == 'pop': pop(f'#{hid}', t)
    elif anim == 'left': fade_in(f'#{hid}', t, y=0, x=-40)
    elif anim: fade_in(f'#{hid}', t)
    return hid

def counter(sel, t, a, b, d, suffix=''):
    v = nid('c')
    T(f"const {v}={{n:{a}}};tl.fromTo({v},{{n:{a}}},{{n:{b},duration:{d},ease:'power1.inOut',onUpdate:()=>{{document.querySelector('{sel}').textContent=Math.round({v}.n)+'{suffix}'}}}},{r2(t)});")

# ---------- isometric drawing ----------
C30 = math.cos(math.pi / 6)
def P(x, y, z, u, ox, oy): return (ox + (x - y) * C30 * u, oy + (x + y) * 0.5 * u - z * u)
def pts(L): return ' '.join(f'{a:.1f},{b:.1f}' for a, b in L)
CARD = ('#E3B47A', '#C9925A', '#A9743F')
WOOD = ('#D8B48A', '#B98E62', '#9A7049')
STEEL = ('#9FB3C4', '#7C93A7', '#61788C')
def cube(x, y, z, w, d, h, u, ox, oy, cols, stroke='rgba(50,25,0,.35)'):
    f = lambda a, b, c: P(a, b, c, u, ox, oy)
    top = [f(x, y, z + h), f(x + w, y, z + h), f(x + w, y + d, z + h), f(x, y + d, z + h)]
    right = [f(x + w, y, z), f(x + w, y + d, z), f(x + w, y + d, z + h), f(x + w, y, z + h)]
    left = [f(x, y + d, z), f(x + w, y + d, z), f(x + w, y + d, z + h), f(x, y + d, z + h)]
    s = f'stroke="{stroke}" stroke-width="1.2" stroke-linejoin="round"'
    return (f'<polygon points="{pts(left)}" fill="{cols[1]}" {s}/><polygon points="{pts(right)}" fill="{cols[2]}" {s}/>'
            f'<polygon points="{pts(top)}" fill="{cols[0]}" {s}/>')

def case_box(x, y, z, w, d, h, u, ox, oy, tape=True):
    s = cube(x, y, z, w, d, h, u, ox, oy, CARD)
    if tape:
        a, b = P(x, y + d / 2, z + h, u, ox, oy), P(x + w, y + d / 2, z + h, u, ox, oy)
        s += f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#F3D7A8" stroke-width="{max(1.5, u * 0.12):.1f}"/>'
    return s

def can_iso(x, y, r, h, u, ox, oy):
    cx, ct = P(x, y, h, u, ox, oy); _, cb = P(x, y, 0, u, ox, oy)
    rx, ry = r * u * 1.2247, r * u * 0.7071
    return (f'<path d="M {cx-rx:.1f} {ct:.1f} L {cx-rx:.1f} {cb:.1f} A {rx:.1f} {ry:.1f} 0 0 0 {cx+rx:.1f} {cb:.1f} L {cx+rx:.1f} {ct:.1f} Z" fill="url(#canG)"/>'
            f'<ellipse cx="{cx:.1f}" cy="{ct:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="url(#lidG)" stroke="#8C98A4" stroke-width="1"/>'
            f'<ellipse cx="{cx:.1f}" cy="{ct:.1f}" rx="{rx*0.62:.1f}" ry="{ry*0.62:.1f}" fill="none" stroke="#A9B4BF" stroke-width="1"/>')

def hero_can(w=150, h=250):
    rx, ry = w / 2, w * 0.17
    return (f'<svg viewBox="-10 -10 {w+20} {h+ry*2+20}" width="{w+20}" height="{h+ry*2+20}" style="overflow:visible">'
            f'<ellipse cx="{rx}" cy="{h+ry+6}" rx="{rx*1.05}" ry="{ry*0.9}" fill="rgba(0,0,0,.35)"/>'
            f'<path d="M 0 {ry} L 0 {h} A {rx} {ry} 0 0 0 {w} {h} L {w} {ry} Z" fill="url(#canH)"/>'
            f'<path d="M 0 {h*0.55} C {w*0.3} {h*0.42}, {w*0.6} {h*0.7}, {w} {h*0.5} L {w} {h*0.58} C {w*0.6} {h*0.78}, {w*0.3} {h*0.5}, 0 {h*0.63} Z" fill="#fff" opacity=".92"/>'
            f'<ellipse cx="{rx}" cy="{ry}" rx="{rx}" ry="{ry}" fill="url(#lidG)" stroke="#7E8A96" stroke-width="2"/>'
            f'<ellipse cx="{rx}" cy="{ry}" rx="{rx*0.78}" ry="{ry*0.7}" fill="none" stroke="#9AA6B2" stroke-width="2"/>'
            f'<rect x="{rx-14}" y="{ry-6}" width="28" height="10" rx="5" fill="#B8C2CC" stroke="#7E8A96"/>'
            f'<rect x="{w*0.12}" y="{ry+8}" width="{w*0.1}" height="{h*0.8}" rx="{w*0.05}" fill="#fff" opacity=".18"/></svg>')

def bottle(w=110, h=290):
    neck, sh = w * 0.3, h * 0.28
    return (f'<svg viewBox="-10 -10 {w+20} {h+30}" width="{w+20}" height="{h+30}" style="overflow:visible">'
            f'<ellipse cx="{w/2}" cy="{h+4}" rx="{w*0.5}" ry="8" fill="rgba(0,0,0,.35)"/>'
            f'<path d="M {w/2-neck/2} 18 L {w/2-neck/2} {sh*0.55} C {w/2-neck/2} {sh}, 0 {sh*0.9}, 0 {sh*1.45} L 0 {h-12} Q 0 {h} 12 {h} L {w-12} {h} Q {w} {h} {w} {h-12} '
            f'L {w} {sh*1.45} C {w} {sh*0.9}, {w/2+neck/2} {sh}, {w/2+neck/2} {sh*0.55} L {w/2+neck/2} 18 Z" fill="url(#colaG)" stroke="rgba(255,255,255,.35)" stroke-width="2"/>'
            f'<rect x="{w/2-neck/2-3}" y="0" width="{neck+6}" height="20" rx="4" fill="#C8102E"/>'
            f'<rect x="0" y="{h*0.48}" width="{w}" height="{h*0.22}" fill="#D7192A"/>'
            f'<path d="M 4 {h*0.6} C {w*0.35} {h*0.52}, {w*0.6} {h*0.68}, {w-4} {h*0.56}" stroke="#fff" stroke-width="5" fill="none"/>'
            f'<rect x="{w*0.14}" y="{sh*1.3}" width="{w*0.1}" height="{h*0.55}" rx="5" fill="#fff" opacity=".16"/></svg>')

def _bbox(body):
    """Bounds of what an isometric drawing really paints, so the svg box fits it exactly."""
    xs, ys = [], []
    for p in re.findall(r'points="([^"]+)"', body):
        for a, b in re.findall(r'(-?[\d.]+),(-?[\d.]+)', p): xs.append(float(a)); ys.append(float(b))
    for x1, y1, x2, y2 in re.findall(r'x1="(-?[\d.]+)" y1="(-?[\d.]+)" x2="(-?[\d.]+)" y2="(-?[\d.]+)"', body):
        xs += [float(x1), float(x2)]; ys += [float(y1), float(y2)]
    for cx, cy, rx, ry in re.findall(r'<ellipse cx="(-?[\d.]+)" cy="(-?[\d.]+)" rx="(-?[\d.]+)" ry="(-?[\d.]+)"', body):
        xs += [float(cx) - float(rx), float(cx) + float(rx)]; ys += [float(cy) - float(ry), float(cy) + float(ry)]
    for d in re.findall(r' d="([^"]+)"', body):
        tok = re.findall(r'[A-Za-z]|-?[\d.]+', d); i = 0; cmd = 'M'
        while i < len(tok):
            if tok[i].isalpha(): cmd = tok[i]; i += 1; continue
            n = 7 if cmd in 'Aa' else 2
            seg = tok[i:i + n]; i += n
            if len(seg) == n: xs.append(float(seg[-2])); ys.append(float(seg[-1]))
    return min(xs), min(ys), max(xs), max(ys)

def svg_wrap(body, w=None, h=None, extra='', pad=3):
    """Svg cropped to its drawing (w, h are ignored: kept so old calls still read the same)."""
    x0, y0, x1, y1 = _bbox(body)
    x0 -= pad; y0 -= pad; W = x1 - x0 + pad; H = y1 - y0 + pad
    return f'<svg viewBox="{x0:.1f} {y0:.1f} {W:.1f} {H:.1f}" width="{W:.0f}" height="{H:.0f}" style="overflow:visible;display:block" {extra}>{body}</svg>'

def pallet_svg(u, ox, oy, W=4.5, D=3.0):
    s = ''
    for by in (0, D / 2 - 0.25, D - 0.5):
        for bx in (0, W / 2 - 0.3, W - 0.6):
            s += cube(bx, by, 0, 0.6, 0.5, 0.22, u, ox, oy, WOOD)
    for i in range(5):
        s += cube(0, i * (D - 0.5) / 4, 0.22, W, 0.5, 0.12, u, ox, oy, WOOD)
    return s

# ---------- phone (real app screens) ----------
SW, SH = 390, 844
HAND = ('<svg viewBox="0 0 24 24" width="64" height="64"><g fill="#fff" stroke="#0B1620" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M18 11a2 2 0 1 1 4 0v3a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>'
        '<path d="M10 9.5V4a2 2 0 0 0-2-2 2 2 0 0 0-2 2v10"/><path d="M14 10V9a2 2 0 0 0-2-2 2 2 0 0 0-2 2v1"/>'
        '<path d="M18 11v-1a2 2 0 0 0-2-2 2 2 0 0 0-2 2"/><path d="M22 14a8 8 0 0 1-8 8" fill="none"/></g></svg>')
HOT = (8 / 24 * 64, 2 / 24 * 64)           # fingertip in the hand image (lucide "pointer", ISC licence)

MARKS = []                                 # every ring, tap and typed field, to check them over the real shot (marks.json)
class Phone:
    def __init__(self, x, y, t0, t1, first):
        self.id = nid('ph'); self.x, self.y, self.t0, self.t1 = x, y, t0, t1
        self.shots = [(first, t0)]; self.scr = []; self.cam = []; self.marks = []
        self.hand_on = False
        self.K, self.BZ, self.aside = K, BZ, 830
        T(f"tl.set('#{self.id}c',{{transformOrigin:'0 0',transformPerspective:1800,rotationY:-9}},0);")
        T(f"tl.fromTo('#{self.id}',{{opacity:0,x:320}},{{opacity:1,x:0,duration:1.0,ease:'power3.out'}},{r2(t0)});")
        T(f"tl.fromTo('#{self.id}c',{{rotationY:-24}},{{rotationY:-7,duration:1.2,ease:'power3.out'}},{r2(t0)});")
        n = int((t1 - t0) / 2.8) + 1
        T(f"tl.fromTo('#{self.id}',{{y:-7}},{{y:7,duration:2.8,ease:'sine.inOut',repeat:{n},yoyo:true}},{r2(t0)});")
        T(f"tl.to('#{self.id}',{{opacity:0,x:160,duration:0.45,ease:'power2.in'}},{r2(t1 - 0.5)});")

    def shot(self, name, t): self.shots.append((name, t))
    def loc(self, key_or_box, shot=None):
        x, y, w, h = BOX[shot][key_or_box] if isinstance(key_or_box, str) else key_or_box
        return x, y, w, h
    def center(self, b): x, y, w, h = b; return x + w / 2, y + h / 2

    def zoom(self, t, s, sx, sy, ax, ay, d=0.9):
        """Camera: put shot point (sx, sy) at frame point (ax, ay), at scale s."""
        x = ax - self.x - s * (self.BZ + sx * self.K); y = ay - self.y - s * (self.BZ + sy * self.K)
        T(f"tl.to('#{self.id}c',{{scale:{s},x:{x:.1f},y:{y:.1f},rotationY:0,duration:{d},ease:'power3.inOut'}},{r2(t)});")
    def zoom_out(self, t, d=0.9):
        T(f"tl.to('#{self.id}c',{{scale:1,x:0,y:0,rotationY:-7,duration:{d},ease:'power3.inOut'}},{r2(t)});")

    def ring(self, b, t, d, color=AMBER, pad=6, r=12):
        x, y, w, h = b; self.marks.append(('ring', list(b), t + 0.2))
        rid = clip('', t, d, f'left:{x*self.K-pad:.1f}px;top:{y*self.K-pad:.1f}px;width:{w*self.K+2*pad:.1f}px;height:{h*self.K+2*pad:.1f}px;border-color:{color};border-radius:{r}px;--c:{color}', 'ring', to=self.scr)
        T(f"tl.fromTo('#{rid}',{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.45,ease:'back.out(2)'}},{r2(t)});")
        T(f"tl.to('#{rid}',{{opacity:0,duration:0.3}},{r2(t + d - 0.3)});")
        return rid

    def type_in(self, b, text, t, end, per=0.16, cls='fld'):
        x, y, w, h = b; self.marks.append(('type ' + text, list(b), t + 0.2))
        spans = ''.join(f'<i>{html.escape(c)}</i>' for c in text)
        fid = clip(f'<span>{spans}</span>', t, end - t, f'left:{x*self.K:.1f}px;top:{y*self.K:.1f}px;width:{w*self.K:.1f}px;height:{h*self.K:.1f}px', cls, to=self.scr)
        T(f"tl.fromTo('#{fid}',{{opacity:0}},{{opacity:1,duration:0.12}},{r2(t)});")
        for i in range(len(text)):
            T(f"tl.fromTo('#{fid} i:nth-child({i+1})',{{opacity:0,scale:1.8}},{{opacity:1,scale:1,duration:0.18,ease:'back.out(3)'}},{r2(t + 0.12 + i * per)});")
        return fid

    def progress(self, b, t, d):
        x, y, w, h = b; self.marks.append(('progress', list(b), t + 0.2))
        pid = clip('<b></b>', t, d + 0.4, f'left:{x*self.K:.1f}px;top:{y*self.K:.1f}px;width:{w*self.K:.1f}px;height:{h*self.K:.1f}px', 'prog', to=self.scr)
        T(f"tl.fromTo('#{pid} b',{{width:'0%'}},{{width:'100%',duration:{d},ease:'none'}},{r2(t)});")

    # hand: lives in the camera, so it zooms with the screen
    def _xy(self, sx, sy): return self.BZ + sx * self.K - HOT[0], self.BZ + sy * self.K - HOT[1]
    def hand_to(self, t, sx, sy, d=0.6):
        x, y = self._xy(sx, sy)
        if not self.hand_on:
            self.hand_on = True
            T(f"tl.fromTo('#{self.id}h',{{opacity:0,x:{x+160:.1f},y:{y+260:.1f}}},{{opacity:1,x:{x:.1f},y:{y:.1f},duration:{d+0.2},ease:'power3.out'}},{r2(t - 0.2)});")
        else:
            T(f"tl.to('#{self.id}h',{{x:{x:.1f},y:{y:.1f},duration:{d},ease:'power2.inOut'}},{r2(t)});")
    def press(self, t, sx, sy, hold=0.0):
        T(f"tl.to('#{self.id}h',{{scale:0.84,duration:0.12,ease:'power2.out'}},{r2(t)});")
        T(f"tl.to('#{self.id}h',{{scale:1,duration:0.18,ease:'power2.out'}},{r2(t + 0.12 + hold)});")
        rid = clip('', t, 0.8 + hold, f'left:{self.BZ+sx*self.K-30:.1f}px;top:{self.BZ+sy*self.K-30:.1f}px', 'ripple', to=self.cam)
        T(f"tl.fromTo('#{rid}',{{scale:0.2,opacity:0.95}},{{scale:{2.2 if not hold else 1.4},opacity:0,duration:{0.7 + hold},ease:'power2.out'}},{r2(t)});")
    def tap(self, t, b, hold=0.0, lead=0.6):
        cx, cy = self.center(b); self.marks.append(('tap', list(b), t))
        self.hand_to(t - lead, cx, cy, lead - 0.05)
        self.press(t, cx, cy, hold)
        # step back after the tap, so the finger never hides what was typed
        x, y = self._xy(self.aside, cy)
        T(f"tl.to('#{self.id}h',{{x:{x:.1f},y:{y:.1f},duration:0.35,ease:'power2.out'}},{r2(t + 0.3 + hold)});")
    def hand_out(self, t):
        T(f"tl.to('#{self.id}h',{{opacity:0,y:'+=220',x:'+=120',duration:0.6,ease:'power2.in'}},{r2(t)});")
        self.hand_on = False

    def build(self):
        sh = sorted(self.shots, key=lambda p: p[1]); imgs = ''
        for kind, b, t in self.marks:          # the shot on screen when the mark shows
            f = [n for n, ts in sh if ts <= t + 0.05][-1]
            MARKS.append({'t': round(t, 2), 'kind': kind, 'box': b, 'shot': f, 'oy': getattr(self, 'oy', {}).get(f, 0), 'laptop': isinstance(self, Laptop)})
        for i, (f, t) in enumerate(sh):
            iid = f'{self.id}i{i}'
            imgs += f'<img id="{iid}" src="assets/shots/{f}.png" alt="" style="opacity:{1 if i == 0 else 0}">'
            if i: T(f"tl.fromTo('#{iid}',{{opacity:0}},{{opacity:1,duration:0.3}},{r2(t)});")
            if i + 1 < len(sh): T(f"tl.set('#{iid}',{{opacity:0}},{r2(sh[i+1][1] + 0.32)});")
        els.append(f'<div id="{self.id}" class="clip phone" data-start="{r2(self.t0)}" data-duration="{r2(self.t1 - self.t0)}" style="left:{self.x}px;top:{self.y}px">'
                   f'<div class="cam" id="{self.id}c"><div class="bez"><i class="btn1"></i><i class="btn2"></i></div>'
                   f'<div class="scr">{imgs}{"".join(self.scr)}<div class="glare"></div></div>'
                   f'{"".join(self.cam)}<div class="hand" id="{self.id}h">{HAND}</div></div></div>')


class Laptop(Phone):
    """Admin screens (1920 px wide shots) on a laptop; same camera, rings and hand as the phone."""
    def __init__(self, x, y, t0, t1, first, w=960):
        self.id = nid('lp'); self.x, self.y, self.t0, self.t1 = x, y, t0, t1
        self.shots = [(first, t0)]; self.scr = []; self.cam = []; self.hand_on = False; self.marks = []
        self.K, self.BZ, self.aside = w / 1920, 16, 1840
        self.w, self.h = w, round(w * 1200 / 1920); self.oy = {}
        T(f"tl.set('#{self.id}c',{{transformOrigin:'0 0',transformPerspective:2200}},0);")
        T(f"tl.fromTo('#{self.id}',{{opacity:0,y:90}},{{opacity:1,y:0,duration:1.0,ease:'power3.out'}},{r2(t0)});")
        T(f"tl.fromTo('#{self.id}c',{{rotationX:18}},{{rotationX:0,duration:1.2,ease:'power3.out'}},{r2(t0)});")
        n = int((t1 - t0) / 3.2) + 1
        T(f"tl.fromTo('#{self.id}',{{y:-5}},{{y:5,duration:3.2,ease:'sine.inOut',repeat:{n},yoyo:true}},{r2(t0 + 1.0)});")
        T(f"tl.to('#{self.id}',{{opacity:0,y:60,duration:0.45,ease:'power2.in'}},{r2(t1 - 0.5)});")
    def shot(self, name, t, oy=0):
        self.shots.append((name, t)); self.oy[name] = oy
    def build(self):
        sh = sorted(self.shots, key=lambda p: p[1]); imgs = ''
        for kind, b, t in self.marks:          # the shot on screen when the mark shows
            f = [n for n, ts in sh if ts <= t + 0.05][-1]
            MARKS.append({'t': round(t, 2), 'kind': kind, 'box': b, 'shot': f, 'oy': getattr(self, 'oy', {}).get(f, 0), 'laptop': isinstance(self, Laptop)})
        W, H, B = self.w, self.h, self.BZ
        for i, (f, t) in enumerate(sh):
            iid = f'{self.id}i{i}'
            imgs += f'<img id="{iid}" src="assets/shots/{f}.png" alt="" style="top:{-self.oy.get(f, 0) * self.K:.1f}px;opacity:{1 if i == 0 else 0}">'
            if i: T(f"tl.fromTo('#{iid}',{{opacity:0}},{{opacity:1,duration:0.3}},{r2(t)});")
            if i + 1 < len(sh): T(f"tl.set('#{iid}',{{opacity:0}},{r2(sh[i+1][1] + 0.32)});")
        LW, LH = W + 2 * B, H + 2 * B
        els.append(f'<div id="{self.id}" class="clip phone laptop" data-start="{r2(self.t0)}" data-duration="{r2(self.t1 - self.t0)}" style="left:{self.x}px;top:{self.y}px;width:{LW}px;height:{LH + 26}px">'
                   f'<div class="cam" id="{self.id}c" style="width:{LW}px;height:{LH + 26}px"><div class="bez" style="width:{LW}px;height:{LH}px"></div>'
                   f'<div class="base" style="left:-50px;top:{LH}px;width:{LW + 100}px"></div>'
                   f'<div class="scr" style="left:{B}px;top:{B}px;width:{W}px;height:{H}px">{imgs}{"".join(self.scr)}<div class="glare"></div></div>'
                   f'{"".join(self.cam)}<div class="hand" id="{self.id}h">{HAND}</div></div></div>')

# ---------- small UI pieces ----------
def chip(text, icon='', cls=''):
    m = re.match(r'(<svg.*?</svg>)(.*)$', text, re.S)   # icon passed in front of the text: keep it apart, so the gap shows
    if m and not icon: icon, text = m.groups()
    return f'<div class="chip {cls}">{icon}<span>{text}</span></div>'
def tick(text, color=GREEN):
    return f'<div class="tick"><i style="background:{color}"></i><span>{text}</span></div>'

WIPES = []
def wipe(t):
    wid = nid('wp')
    WIPES.append(f'<div id="{wid}" class="clip wipe" data-start="{r2(t - 0.45)}" data-duration="0.9"><i></i></div>')
    T(f"tl.fromTo('#{wid}',{{xPercent:-110}},{{xPercent:0,duration:0.45,ease:'power3.in'}},{r2(t - 0.45)});")
    T(f"tl.to('#{wid}',{{xPercent:110,duration:0.45,ease:'power3.out'}},{r2(t)});")

# close screen without the login table: crop, and blur the PIN column that stays in view
_c = 'assets/shots/24-close-admin-1-closed'
if not os.path.exists(_c + '-crop.png') or os.path.getmtime(_c + '-crop.png') < os.path.getmtime(_c + '.png'):
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', _c + '.png', '-filter_complex',
                    '[0]crop=1920:1200:0:435,split[a][b];[b]crop=200:200:1540:0,boxblur=18:3[bl];[a][bl]overlay=1540:0', _c + '-crop.png'], check=True)
exec(open('scenes5.py').read())

# ---------- write ----------
total = TL[0]
n_orb = int(total / 9) + 2
T(f"tl.fromTo('#o1',{{x:-120,y:-60}},{{x:260,y:120,duration:9,ease:'sine.inOut',repeat:{n_orb},yoyo:true}},0);")
T(f"tl.fromTo('#o2',{{x:140,y:80}},{{x:-240,y:-100,duration:11,ease:'sine.inOut',repeat:{n_orb},yoyo:true}},0);")
T(f"tl.fromTo('#o3',{{x:0,y:0,scale:1}},{{x:-180,y:60,scale:1.25,duration:7,ease:'sine.inOut',repeat:{n_orb*2},yoyo:true}},0);")
T(f"tl.fromTo('#grid',{{x:0,y:0}},{{x:-64,y:-64,duration:8,ease:'none',repeat:{int(total/8)+1}}},0);")
T(f"tl.to('#fadeout',{{opacity:1,duration:0.8}},{r2(total - 0.8)});")

defs = ('<svg width="0" height="0" style="position:absolute"><defs>'
        '<linearGradient id="canG" x1="0" x2="1"><stop offset="0" stop-color="#8E0D14"/><stop offset=".35" stop-color="#E52630"/><stop offset=".6" stop-color="#C8141E"/><stop offset="1" stop-color="#7A0A10"/></linearGradient>'
        '<linearGradient id="canH" x1="0" x2="1"><stop offset="0" stop-color="#7E0B12"/><stop offset=".3" stop-color="#E8303A"/><stop offset=".55" stop-color="#C8141E"/><stop offset="1" stop-color="#6E0910"/></linearGradient>'
        '<linearGradient id="lidG" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#F4F6F8"/><stop offset=".5" stop-color="#C9D1D9"/><stop offset="1" stop-color="#9AA6B2"/></linearGradient>'
        '<linearGradient id="colaG" x1="0" x2="1"><stop offset="0" stop-color="#2A0E06"/><stop offset=".35" stop-color="#5A2512"/><stop offset="1" stop-color="#1E0904"/></linearGradient>'
        '</defs></svg>')
css = open('v5.css').read()
doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="assets/lib/gsap.min.js"></script>
<style>{css}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{r2(total)}" data-width="1920" data-height="1080">
{defs}
<div id="bg"><div id="o1" class="orb"></div><div id="o2" class="orb"></div><div id="o3" class="orb"></div><div id="grid"></div></div>
<div id="stage">
{chr(10).join(els)}
</div>
<div id="band">{''.join(caps)}</div>
{''.join(WIPES)}
<div id="fadeout"></div>
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(tw)}
window.__timelines['main'] = tl;
tl.seek(0);
</script>
</body>
</html>'''
open(OUT, 'w').write(doc)
json.dump(sorted(MARKS, key=lambda m: m['t']), open('marks.json', 'w'), indent=0)
print(OUT, 'duration', round(total, 1), 's', len(els), 'elements', len(tw), 'tweens')
