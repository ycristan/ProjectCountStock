# Builds index.html for the Count Stock briefing video from narration, voice durations and app shots.
# v4 (Yuri, 21/12): 24 scenes in scenes.py, voice at 1.3, music mixed afterwards (mix.sh).
# Run: python3 -I build.py  (from this folder)
import json, re, html

VO = json.load(open('vo-durations.json'))
NAR = {s['id']: s['text'] for s in json.load(open('narration.json'))}
BOX = json.load(open('assets/shots/boxes.json'))

BRAND, BRAND2, OK, DIFF, ALERT = '#284B63', '#1B3547', '#0B6E4F', '#C2410C', '#B42318'
LEAD, TAIL = 0.5, 1.2

els, tw = [], []          # html elements, gsap tween lines
uid = [0]
def nid(p='e'):
    uid[0] += 1
    return f'{p}{uid[0]}'
def r2(x): return round(x, 3)

# ---------- primitives ----------
def clip(inner, start, dur, style='', cls='', id_=None):
    id_ = id_ or nid()
    els.append(f'<div id="{id_}" class="clip abs {cls}" data-start="{r2(start)}" data-duration="{r2(dur)}" style="{style}">{inner}</div>')
    return id_

def fade_in(sel, t, d=0.4, y=14):
    tw.append(f"tl.fromTo('{sel}',{{opacity:0,y:{y}}},{{opacity:1,y:0,duration:{d},ease:'power2.out'}},{r2(t)});")
def fade_out(sel, t, d=0.3):
    tw.append(f"tl.to('{sel}',{{opacity:0,duration:{d}}},{r2(t)});")

def neon_svg(paths, start, dur, draw_at, draw_d=1.0, stagger=0.15, width=3):
    """paths: list of svg element strings with class ln (pathLength=1). Draws each in turn."""
    id_ = nid('svg')
    body = ''.join(paths)
    els.append(f'<svg id="{id_}" class="clip neon" data-start="{r2(start)}" data-duration="{r2(dur)}" viewBox="0 0 1920 1080" style="--w:{width}">{body}</svg>')
    tw.append(f"tl.to('#{id_} .ln',{{attr:{{'stroke-dashoffset':0}},duration:{draw_d},ease:'power2.inOut',stagger:{stagger}}},{r2(draw_at)});")
    return id_

def ln(tag, **a):
    attrs = ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in a.items())
    return f'<{tag} class="ln" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1" {attrs}/>'

# ---------- captions ----------
def sentences(text):
    parts = re.split(r'(?<=[.?!:])\s+', text.strip())
    out = []
    for p in parts:
        if out and len(out[-1]) + len(p) < 100: out[-1] += ' ' + p
        else: out.append(p)
    return out

def captions(text, t0, dur, align='left'):
    ss = sentences(text); total = sum(len(s) for s in ss); t = t0
    times = []
    for s in ss:
        d = dur * len(s) / total
        cid = clip(f'<span>{html.escape(s)}</span>', t, d, cls='cap cap-' + align)
        times.append(t); t += d
    return times

def voice(scene, t0):
    els.append(f'<audio id="{nid("vo")}" src="assets/vo/{scene}.wav" data-start="{r2(t0)}" data-duration="{VO[scene]}" data-volume="1"></audio>')

def heading(kicker, title, start, dur, top=250):
    clip(f'<div class="kicker">{kicker}</div><div class="title">{title}</div><div class="rule"></div>', start, dur, f'left:150px;top:{top}px;width:760px', 'head', hid := nid('h'))
    fade_in(f'#{hid} .kicker', start + 0.2); fade_in(f'#{hid} .title', start + 0.35)
    tw.append(f"tl.fromTo('#{hid} .rule',{{width:0}},{{width:220,duration:0.7,ease:'power2.out'}},{r2(start + 0.6)});")
    return hid

def bullets(items, start, dur, top=560):
    """items: list of (text, t)."""
    ids = []
    for text, t in items:
        bid = clip(f'<div class="bullet">{text}</div>', t, start + dur - t, f'left:150px;top:{top}px;width:760px')
        fade_in(f'#{bid}', t); top += 74; ids.append(bid)
    return ids

# ---------- phone ----------
K = 0.55                      # shot px (780 wide) -> screen px (429 wide)
SW, SH = 429, 928
def phone(start, dur, shots, x=1180, y=76, draw=True):
    """shots: list of (file, t, pan) ; pan = (from_y, to_y, t0, t1) in shot px or None."""
    pid = nid('ph')
    imgs = ''
    for i, (f, t, pan) in enumerate(shots):
        imgs += f'<img id="{pid}i{i}" src="assets/shots/{f}.png" alt="" style="opacity:{1 if i == 0 else 0}">'
    outline = f'<svg class="neon" viewBox="0 0 {SW+40} {SH+40}" style="left:-20px;top:-20px;width:{SW+40}px;height:{SH+40}px">' + \
        ln('rect', x=6, y=6, width=SW + 28, height=SH + 28, rx=46, id=pid + 'o') + '</svg>'
    els.append(f'<div id="{pid}" class="clip abs phone" data-start="{r2(start)}" data-duration="{r2(dur)}" style="left:{x}px;top:{y}px;width:{SW}px;height:{SH}px">'
               f'<div class="screen">{imgs}</div>{outline}<div class="ov" id="{pid}ov"></div></div>')
    if draw:
        tw.append(f"tl.to('#{pid}o',{{attr:{{'stroke-dashoffset':0}},duration:1.1,ease:'power2.inOut'}},{r2(start)});")
        tw.append(f"tl.fromTo('#{pid} .screen',{{opacity:0}},{{opacity:1,duration:0.4}},{r2(start + 0.8)});")
    else:
        tw.append(f"tl.set('#{pid}o',{{attr:{{'stroke-dashoffset':0}}}},{r2(start)});")
    for i, (f, t, pan) in enumerate(shots):
        if i: tw.append(f"tl.to('#{pid}i{i}',{{opacity:1,duration:0.3}},{r2(t)});")
        if i and i + 1 <= len(shots): pass
        if pan:
            a, b, t0, t1 = pan
            tw.append(f"tl.fromTo('#{pid}i{i}',{{y:{-a*K}}},{{y:{-b*K},duration:{r2(t1-t0)},ease:'power1.inOut'}},{r2(t0)});")
    # hide earlier shots once the next is fully in, so tall pans never show through
    for i in range(len(shots) - 1):
        tw.append(f"tl.set('#{pid}i{i}',{{opacity:0}},{r2(shots[i+1][1] + 0.31)});")
    return pid

def box(shot, key):
    x, y, w, h = BOX[shot][key]
    return x * K, y * K, w * K, h * K

def tap(pid, shot, key, t):
    x, y, w, h = box(shot, key)
    rid = nid('tap')
    els.append(f'<div id="{rid}" class="clip tap" data-start="{r2(t)}" data-duration="0.9" style="left:{x+w/2-30:.0f}px;top:{y+h/2-30:.0f}px" data-parent="{pid}"></div>')
    tw.append(f"tl.fromTo('#{rid}',{{scale:0.3,opacity:1}},{{scale:1.8,opacity:0,duration:0.8,ease:'power2.out'}},{r2(t)});")

def mark(pid, shot, key, t, d=2.0, draw=0.6, pad=8):
    x, y, w, h = box(shot, key)
    mid = nid('mk')
    els.append(f'<svg id="{mid}" class="clip neon mark" data-start="{r2(t)}" data-duration="{r2(d)}" data-parent="{pid}" '
               f'style="left:{x-pad-6:.0f}px;top:{y-pad-6:.0f}px;width:{w+2*pad+12:.0f}px;height:{h+2*pad+12:.0f}px" viewBox="0 0 {w+2*pad+12:.0f} {h+2*pad+12:.0f}">'
               + ln('rect', x=6, y=6, width=f'{w+2*pad:.0f}', height=f'{h+2*pad:.0f}', rx=14) + '</svg>')
    tw.append(f"tl.to('#{mid} .ln',{{attr:{{'stroke-dashoffset':0}},duration:{draw},ease:'{'none' if draw > 2 else 'power2.inOut'}'}},{r2(t)});")
    return mid

def countdown(t, top=560):
    for i, n in enumerate([4, 3, 2, 1]):
        did = clip(f'<div class="digit">{n}</div>', t + i, 1.0, f'left:150px;top:{top}px')
        tw.append(f"tl.fromTo('#{did}',{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.25,ease:'power2.out'}},{r2(t + i)});")

def laptop(start, dur, shot, x=384, y=110, w=1152, pan=None, draw=True):
    h = round(w * 1200 / 1920)
    lid = nid('lp')
    outline = f'<svg class="neon" viewBox="0 0 {w+60} {h+90}" style="left:-30px;top:-30px;width:{w+60}px;height:{h+90}px">' + \
        ln('rect', x=12, y=12, width=w + 36, height=h + 36, rx=22) + ln('path', d=f'M -10 {h+66} L {w+70} {h+66}') + '</svg>'
    els.append(f'<div id="{lid}" class="clip abs laptop" data-start="{r2(start)}" data-duration="{r2(dur)}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
               f'<div class="screen"><img id="{lid}i" src="assets/shots/{shot}.png" alt=""></div>{outline}</div>')
    tw.append(f"tl.to('#{lid} .ln',{{attr:{{'stroke-dashoffset':0}},duration:{1.1 if draw else 0.01},ease:'power2.inOut',stagger:0.2}},{r2(start)});")
    tw.append(f"tl.fromTo('#{lid} .screen',{{opacity:0}},{{opacity:1,duration:0.4}},{r2(start + (0.8 if draw else 0))});")
    if pan:
        a, b, t0, t1 = pan
        s = w / 1920
        tw.append(f"tl.fromTo('#{lid}i',{{y:{-a*s}}},{{y:{-b*s},duration:{r2(t1-t0)},ease:'power1.inOut'}},{r2(t0)});")
    return lid

def person(cx, cy, s=1.0):
    return [ln('circle', cx=cx, cy=cy - 60 * s, r=34 * s),
            ln('path', d=f'M {cx-70*s} {cy+60*s} Q {cx-70*s} {cy-10*s} {cx} {cy-10*s} Q {cx+70*s} {cy-10*s} {cx+70*s} {cy+60*s} Z')]

def label(text, x, y, t, start, dur, size=30, w=300, anchor='center'):
    lid = clip(f'<div class="lbl" style="font-size:{size}px;text-align:{anchor}">{text}</div>', t, start + dur - t, f'left:{x - (w/2 if anchor=="center" else 0)}px;top:{y}px;width:{w}px')
    fade_in(f'#{lid}', t, y=8)
    return lid

def pill(text, color, x, y, t, start, dur, size=44):
    pid = clip(f'<div class="pill" style="background:{color};font-size:{size}px">{text}</div>', t, start + dur - t, f'left:{x}px;top:{y}px')
    tw.append(f"tl.fromTo('#{pid}',{{opacity:0,scale:0.8}},{{opacity:1,scale:1,duration:0.35,ease:'back.out(2)'}},{r2(t)});")
    return pid

exec(open('scenes.py').read())

# ---------- write ----------
# children that belong to a phone overlay: move inside the phone (local coordinates)
out = []
phones = {}
for e in els:
    m = re.search(r'data-parent="(ph\d+)"', e)
    if m: phones.setdefault(m.group(1), []).append(e)
    else: out.append(e)
final = []
for e in out:
    m = re.match(r'<div id="(ph\d+)"', e)
    if m and m.group(1) in phones:
        e = e.replace(f'<div class="ov" id="{m.group(1)}ov"></div>', f'<div class="ov" id="{m.group(1)}ov">' + ''.join(phones[m.group(1)]) + '</div>')
    final.append(e)

css = open('style.css').read()
doc = f'''<!doctype html>
<html lang="en" data-resolution="landscape">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<script src="assets/lib/gsap.min.js"></script>
<style>{css}</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{r2(total)}" data-width="1920" data-height="1080">
<div id="grid"></div>
{chr(10).join(final)}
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
open('index.html', 'w').write(doc)
print('duration', round(total, 1), 's', len(final), 'elements', len(tw), 'tweens')
