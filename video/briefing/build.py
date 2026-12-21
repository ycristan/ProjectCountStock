# Builds index.html for the Count Stock briefing video from narration, voice durations and app shots.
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
        if out and len(out[-1]) + len(p) < 72: out[-1] += ' ' + p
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

# ---------- scenes ----------
T = [0.0]
def scene(sid, extra=0.0):
    start = T[0]; v = VO[sid]; dur = LEAD + v + TAIL + extra
    T[0] += dur
    return start, start + LEAD, v, dur

# 01 opening
s, v0, v, d = scene('01-opening')
neon_svg([ln('rect', x=860, y=250, width=200, height=200, rx=36)], s, d, s + 0.1, 1.2)
cs = clip('<div class="logo">CS</div>', s, d, 'left:860px;top:250px;width:200px;height:200px')
fade_in(f'#{cs}', s + 1.0, 0.5, 0)
t1 = clip('<div class="big">Count Stock</div><div class="sub">Stock Take briefing · Counters and Independents</div>', s, d, 'left:0;top:500px;width:1920px;text-align:center')
fade_in(f'#{t1} .big', s + 1.3); fade_in(f'#{t1} .sub', s + 1.7)
neon_svg([ln('path', d='M 660 700 L 1260 700')], s, d, s + 1.6, 0.9)
voice('01-opening', v0); captions(NAR['01-opening'], v0, v, 'center')

# 02 why
s, v0, v, d = scene('02-why')
heading('Accounting control', 'Why we count', s, d)
shelf = [ln('rect', x=1080, y=230, width=300, height=380, rx=8), ln('path', d='M 1080 357 L 1380 357'), ln('path', d='M 1080 484 L 1380 484'),
         ln('rect', x=1105, y=285, width=70, height=72), ln('rect', x=1190, y=300, width=70, height=57), ln('rect', x=1110, y=412, width=90, height=72),
         ln('rect', x=1215, y=425, width=60, height=59), ln('rect', x=1290, y=540, width=70, height=70)]
neon_svg(shelf, s, d, s + 0.4, 0.8, 0.08)
neon_svg([ln('path', d='M 1430 400 L 1500 400'), ln('path', d='M 1430 440 L 1500 440')], s, d, v0 + v * 0.18, 0.5)
ledger = [ln('rect', x=1550, y=230, width=260, height=380, rx=8)] + [ln('path', d=f'M 1580 {290+i*55} L {1780 - (i%2)*60} {290+i*55}') for i in range(6)]
neon_svg(ledger, s, d, v0 + v * 0.2, 0.7, 0.06)
label('Shelf', 1230, 630, v0 + v * 0.1, s, d); label('System', 1680, 630, v0 + v * 0.25, s, d)
icons_t = v0 + v * 0.38
icons = [ln('rect', x=1110, y=740, width=90, height=150, rx=10), ln('path', d='M 1110 800 L 1200 800'), ln('path', d='M 1185 760 L 1185 785'),
         ln('circle', cx=1430, cy=815, r=55), ln('circle', cx=1430, cy=815, r=20),
         ln('rect', x=1620, y=760, width=120, height=110, rx=6), ln('path', d='M 1620 790 L 1740 790'), ln('path', d='M 1680 760 L 1680 790')]
neon_svg(icons, s, d, icons_t, 0.6, 0.07)
label('Fridge', 1155, 905, icons_t + 0.4, s, d, 28); label('Spare parts', 1430, 905, icons_t + 0.6, s, d, 28); label('Everything', 1680, 905, icons_t + 0.8, s, d, 28)
bullets([('Accurate stock = accurate accounts', v0 + v * 0.05), ('Everything is counted', v0 + v * 0.38), ('An Independent verifies', v0 + v * 0.62)], s, d)
voice('02-why', v0); captions(NAR['02-why'], v0, v)

# 03 blind count
s, v0, v, d = scene('03-blind')
heading('Blind count', 'Count separately', s, d)
ph = [ln('rect', x=1040, y=250, width=230, height=430, rx=30), ln('rect', x=1500, y=250, width=230, height=430, rx=30)]
neon_svg(ph, s, d, s + 0.3, 0.9, 0.2)
wall = neon_svg([ln('path', d='M 1385 180 L 1385 760')], s, d, s + 0.9, 0.6, 0, 6)
reveal = v0 + v * 0.36
fade_out(f'#{wall}', reveal, 0.4)
h1 = clip('<div class="hidden">• •</div>', s, reveal - s, 'left:1040px;top:410px;width:230px')
h2 = clip('<div class="hidden">• •</div>', s, reveal - s, 'left:1500px;top:410px;width:230px')
fade_in(f'#{h1}', s + 1.2); fade_in(f'#{h2}', s + 1.2)
label('Counter 1', 1155, 700, s + 0.8, s, d, 28); label('Counter 2', 1615, 700, s + 1.0, s, d, 28)
same_end = v0 + v * 0.62
for x in (1080, 1540):
    pill('40', OK, x + 45, 400, reveal, reveal, same_end - reveal, 64)
pill('40', DIFF, 1125, 400, same_end, s, d, 64); pill('38', DIFF, 1585, 400, same_end, s, d, 64)
label('Same number: confirmed', 1385, 800, reveal + 0.3, reveal, same_end - reveal, 34, 700)
label('Different: check it physically', 1385, 860, same_end + 0.3, s, d, 34, 700)
bullets([('The majority never wins', v0 + v * 0.82)], s, d)
voice('03-blind', v0); captions(NAR['03-blind'], v0, v)

# 04 team
s, v0, v, d = scene('04-team')
heading('The team', 'Counters and one Independent', s, d)
ppl = person(1120, 420) + person(1400, 420) + person(1680, 420, 1.15)
neon_svg(ppl, s, d, s + 0.4, 0.8, 0.12)
neon_svg([ln('path', d='M 1600 520 Q 1400 640 1190 520'), ln('path', d='M 1610 470 L 1475 470')], s, d, v0 + v * 0.35, 0.8, 0.2)
label('Counter 1', 1120, 540, s + 0.8, s, d, 28); label('Counter 2', 1400, 540, s + 1.0, s, d, 28); label('Independent', 1680, 560, s + 1.2, s, d, 30)
q = clip('<div class="quote">“Don\'t just sit back and watch.”</div>', v0 + v * 0.4, d - (v0 + v * 0.4 - s), 'left:1000px;top:760px;width:800px;text-align:center')
fade_in(f'#{q}', v0 + v * 0.4)
bullets([('Counters enter the counts', v0 + v * 0.22), ('The Independent checks every difference', v0 + v * 0.55)], s, d)
voice('04-team', v0); captions(NAR['04-team'], v0, v)

# 05 sign in
s, v0, v, d = scene('05-signin')
heading('Everyone', 'Sign in', s, d)
card = clip('<img src="assets/shots/card-counter.png" alt="">', s, v0 + v * 0.42 - s, 'left:150px;top:520px;width:760px', 'card')
fade_in(f'#{card}', s + 0.6)
fade_out(f'#{card}', v0 + v * 0.40)
P = '05-signin-counter-1-'
pid = phone(s, d, [(P + '1-login-empty', s, None), (P + '2-login-filled', v0 + v * 0.30, None), (P + '3-waiting', v0 + v * 0.72, None)])
mark(pid, P + '1-login-empty', 'teamPin', v0 + v * 0.08, 1.6); mark(pid, P + '1-login-empty', 'userPin', v0 + v * 0.18, 1.8)
tap(pid, P + '2-login-filled', 'login', v0 + v * 0.66)
bullets([('Team PIN + personal PIN', v0 + v * 0.45), ('Your personal PIN is your signature', v0 + v * 0.5)], s, d, 560)
voice('05-signin', v0); captions(NAR['05-signin'], v0, v)

# 06 count
s, v0, v, d = scene('06-count', 1.0)
heading('Counters', 'Count', s, d)
P = '06-count-counter-1-'
f = lambda k: v0 + v * k
pid = phone(s, d, [(P + '1-counting', s, None), (P + '2-search', f(.10), None), (P + '3-form', f(.17), None), (P + '4-filled', f(.24), None),
                   (P + '5-saved', f(.30), None), (P + '6-add-or-edit', f(.40), None), (P + '7-add-more', f(.47), None), (P + '8-weight', f(.58), None)])
mark(pid, P + '1-counting', 'blind', s + 1.0, f(.10) - s - 1.0 + 0.1)
tap(pid, P + '2-search', 'result', f(.155)); tap(pid, P + '4-filled', 'confirm', f(.28))
tap(pid, P + '6-add-or-edit', 'add', f(.45)); tap(pid, P + '7-add-more', 'confirm', f(.55)); mark(pid, P + '8-weight', 'weight', f(.6), 3.0)
b6 = bullets([('Search: code, name or BIN', f(0)), ('You only see your own numbers', f(.24)), ('Same product elsewhere? It adds up', f(.40)),
         ('Weighed: boxes + weight', f(.58))], s, d, 480)
cor_t = f(.76)
for b in b6: fade_out(f'#{b}', cor_t - 0.4)
aisle = [ln('rect', x=150, y=500, width=700, height=150, rx=8)] + [ln('rect', x=170 + i*115, y=520, width=95, height=40) for i in range(6)] + \
        [ln('rect', x=170 + i*115, y=590, width=95, height=40) for i in range(6)]
neon_svg(aisle, cor_t, s + d - cor_t, cor_t, 0.5, 0.03, 2)
route = neon_svg([ln('path', d='M 170 575 L 830 575')], cor_t, s + d - cor_t, cor_t + 0.8, 2.2, 0, 5)
lbl6 = label('Left to right. No jumping.', 150, 670, cor_t + 1.0, s, d, 32, 760, 'left')
z = clip('<div class="bullet strong">Zero is a count. A blank is not.</div>', f(.9), s + d - f(.9), 'left:150px;top:760px;width:900px')
fade_in(f'#{z}', f(.9))
voice('06-count', v0); captions(NAR['06-count'], v0, v, 'right')

# 07 hold to finish
s, v0, v, d = scene('07-hold', 2.0)
heading('Counters', 'Hold to finish', s, d)
P = '07-hold-counter-1-'
f = lambda k: v0 + v * k
hold_t = f(.10)
pid = phone(s, d, [(P + '1-before', s, None), (P + '2-holding', hold_t + 0.2, None), (P + '3-confirm', hold_t + 4.1, None),
                   (P + '4-waiting', hold_t + 5.0, None), (P + '5-rejected', f(.84), None)])
tw.append(f"tl.set('#{pid}',{{transformOrigin:'214px 796px'}},{r2(s)});")
tw.append(f"tl.to('#{pid}',{{scale:1.35,y:-230,duration:1.0,ease:'power2.inOut'}},{r2(s + 1.4)});")
tw.append(f"tl.to('#{pid}',{{scale:1,y:0,duration:0.9,ease:'power2.inOut'}},{r2(hold_t + 4.0)});")
mark(pid, P + '1-before', 'hold', hold_t, 4.1, 4.0, 10)
countdown(hold_t, 520)
tap(pid, P + '3-confirm', 'confirm', hold_t + 4.6)
wire = neon_svg([ln('path', d='M 1640 560 C 1700 560 1720 540 1770 540'), ln('rect', x=1770, y=440, width=90, height=170, rx=14)], hold_t + 5.2, s + d - hold_t - 5.2, hold_t + 5.2, 0.6, 0.3)
pulse = clip('<div class="dot"></div>', hold_t + 6.0, 0.8, 'left:1636px;top:552px')
tw.append(f"tl.fromTo('#{pulse}',{{x:0,y:0}},{{x:140,y:-14,duration:0.7,ease:'power1.in'}},{r2(hold_t + 6.0)});")
label('Independent', 1815, 625, hold_t + 5.6, s, d, 28, 240)
bullets([('Hold for four seconds', f(.0)), ('Locked until the Independent answers', f(.45)), ('Rejected? Fix it and ask again', f(.84))], s, d, 760)
voice('07-hold', v0); captions(NAR['07-hold'], v0, v)

# 08 Independent live
s, v0, v, d = scene('08-independent-live')
heading('Independent', 'Watch live', s, d)
P = '08-independent-live-independent-'
f = lambda k: v0 + v * k
pid = phone(s, d, [(P + '2-live-full', s, (0, 700, s + 1.5, f(.55))), (P + '3-request', f(.62), None)])
mark(pid, P + '3-request', 'request', f(.68), 3.0)
bullets([('Every column, in real time', f(0)), ('A difference now is only an alert', f(.25)), ('Accept or reject each finish', f(.62))], s, d, 520)
voice('08-independent-live', v0); captions(NAR['08-independent-live'], v0, v)

# 09 reconcile
s, v0, v, d = scene('09-reconcile', 3.5)
heading('Independent', 'Check the differences', s, d)
P = '09-reconcile-independent-'
f = lambda k: v0 + v * k
sub_t = f(.86)
pid = phone(s, d, [(P + '1-comparison', s, None), (P + '4-reconcile-form', f(.25), None), (P + '5-reconciled', f(.37), None),
                   (P + '3-tolerance', f(.50), None), (P + '6-all-done', f(.70), (0, 600, f(.70), f(.84))), (P + '6b-submit', sub_t, None),
                   (P + '7-holding', sub_t + 0.5, None)])
mark(pid, P + '1-comparison', 'enter', f(.12), 1.8)
mark(pid, P + '3-tolerance', 'reconcile', f(.53), 2.4); mark(pid, P + '3-tolerance', 'use', f(.58), 2.0)
mark(pid, P + '6b-submit', 'hold', sub_t + 0.3, 4.1, 4.0, 10)
countdown(sub_t + 0.3, 760)
bullets([('Orange means different', f(.05)), ('Count together, enter what you checked', f(.22)), ('Small weight difference: use a count, or check', f(.50)),
         ('Originals are never erased', f(.70))], s, d, 480)
voice('09-reconcile', v0); captions(NAR['09-reconcile'], v0, v, 'right')

# 10 review and sign
s, v0, v, d = scene('10-review-sign')
heading('Everyone', 'Sign with your PIN', s, d)
P = '10-review-sign-'
f = lambda k: v0 + v * k
pid = phone(s, d, [(P + 'independent-1-sealed', s, None), (P + 'counter-1-3-counter-sign', f(.34), None), (P + 'counter-1-3-counter-pin', f(.44), None),
                   (P + 'counter-1-3-counter-signed', f(.52), None), (P + 'independent-4-independent-sign', f(.60), None),
                   (P + 'independent-4-independent-signed', f(.70), None)])
tap(pid, P + 'counter-1-3-counter-sign', 'sign', f(.40))
steps = [('Admin reviews', f(0)), ('Counters sign', f(.40)), ('Independent signs last', f(.62)), ('Admin closes the team', f(.78))]
y = 520
for i, (txt, t) in enumerate(steps):
    neon_svg([ln('circle', cx=180, cy=y + 22, r=22)], t, s + d - t, t, 0.5)
    sid_ = clip(f'<div class="bullet nodot">{txt}</div>', t, s + d - t, f'left:230px;top:{y}px;width:700px')
    fade_in(f'#{sid_}', t + 0.2); y += 80
voice('10-review-sign', v0); captions(NAR['10-review-sign'], v0, v)

# 11 auditor
s, v0, v, d = scene('11-auditor', 0.5)
laptop(s, d, '11-auditor-auditor-live', 384, 90, 1152)
pill('Read only', BRAND2, 1560, 60, s + 1.4, s, d, 30)
voice('11-auditor', v0); captions(NAR['11-auditor'], v0, v, 'center')

# 12 audit count
s, v0, v, d = scene('12-audit', 1.5)
f = lambda k: v0 + v * k
rows = [('12:46:30', 'Sam Carter', 'Counted 1001', '5+3'), ('12:46:33', 'Sam Carter', 'Added to 1001 (v2)', '6+3'),
        ('12:46:35', 'Sam Carter', 'Weighed 2001', '10,640 g'), ('12:46:52', 'Sam Carter', 'Finish requested', ''),
        ('12:46:53', 'Taylor Reed', 'Finish rejected', 'Sam Carter'), ('12:47:09', 'Taylor Reed', 'Reconciled 1003', '7+3'),
        ('12:47:20', 'Admin', 'Result accepted', ''), ('12:47:23', 'Sam Carter', 'Signed by PIN', ''), ('12:47:30', 'Admin', 'Team closed', '')]
hd = heading('Audit Count', 'Every step is recorded', s, d, 90)
neon_svg([ln('path', d='M 200 300 L 200 1000')], s, d, s + 0.6, f(.75) - s - 0.6 + 0.6, 0, 3)
y = 290
for i, (tm, who, what, val) in enumerate(rows):
    t = s + 0.8 + i * (f(.72) - s - 0.8) / len(rows)
    neon_svg([ln('circle', cx=200, cy=y + 22, r=9)], t, s + d - t, t, 0.3)
    rid = clip(f'<div class="ev"><span class="tm">{tm}</span><span class="who">{who}</span><span class="what">{what}</span><span class="val">{val}</span></div>', t, s + d - t, f'left:240px;top:{y}px;width:1400px')
    fade_in(f'#{rid}', t, 0.3, 0); y += 76
src = clip('<div class="src">From the real Audit Count export of this demo session</div>', f(.6), s + d - f(.6), 'left:240px;top:990px;width:1200px')
fade_in(f'#{src}', f(.6))
voice('12-audit', v0); captions(NAR['12-audit'], v0, v, 'right')

# 13 consolidated
s, v0, v, d = scene('13-consolidated', 1.5)
heading('Admin', 'One final count', s, d)
teams = [ln('rect', x=1000, y=y0, width=220, height=110, rx=14) for y0 in (220, 470, 720)]
neon_svg(teams, s, d, s + 0.3, 0.6, 0.15)
for i, y0 in enumerate((220, 470, 720)): label(f'Team {"ABC"[i]}', 1110, y0 + 36, s + 0.6 + i * 0.15, s, d, 30, 220)
neon_svg([ln('path', d=f'M 1220 {y0+55} C 1350 {y0+55} 1380 525 1480 525') for y0 in (220, 470, 720)] + [ln('rect', x=1480, y=430, width=300, height=190, rx=18)], s, d, v0 + v * 0.3, 0.9, 0.15, 4)
label('Final count', 1630, 495, v0 + v * 0.55, s, d, 40, 300)
bullets([('Closed teams are summed', v0 + v * 0.2), ('Never the counters of one team', v0 + v * 0.5)], s, d, 520)
voice('13-consolidated', v0); captions(NAR['13-consolidated'], v0, v)

# 14 golden rules + close
s, v0, v, d = scene('14-close', 8.0)
rules = ['Count separately. Never share your number.', 'Your personal PIN is yours only.', 'Count in order. Zero is a count.', 'Independent: take part, don\'t just watch.']
for i, r_ in enumerate(rules):
    t = s + 0.3 + i * 1.3
    rid = clip(f'<div class="rule-line">{r_}</div>', t, 6.4 - i * 1.3, f'left:0;top:{300 + i*110}px;width:1920px;text-align:center')
    fade_in(f'#{rid}', t)
vv = s + 7.0
neon_svg([ln('rect', x=860, y=260, width=200, height=200, rx=36)], vv, s + d - vv, vv, 1.0)
cs = clip('<div class="logo">CS</div>', vv, s + d - vv, 'left:860px;top:260px;width:200px;height:200px'); fade_in(f'#{cs}', vv + 0.8, 0.5, 0)
fl = clip('<div class="big" style="font-size:64px">Count separately. Check together.<br>Sign with your PIN.</div>', vv, s + d - vv, 'left:0;top:520px;width:1920px;text-align:center')
fade_in(f'#{fl}', vv + 0.6)
voice('14-close', vv + 0.8)
total = T[0]
tw.append(f"tl.fromTo('#grid',{{backgroundPosition:'0px 0px'}},{{backgroundPosition:'0px 1280px',duration:{r2(total)},ease:'none'}},0);")
tw.append(f"tl.to('#fadeout',{{opacity:1,duration:1.0}},{r2(total - 1.0)});")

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
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600&display=block" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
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
