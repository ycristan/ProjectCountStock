# Scenes of the v4 briefing (Yuri, 21/12): 24 scenes, run by build.py (exec), which supplies the primitives.
# Every visual cue is timed to a phrase of the narration (at), so lists and marks follow the voice.

T = [0.0]
def scene(sid, extra=0.0):
    start = T[0]; v = VO[sid]; dur = LEAD + v + TAIL + extra
    T[0] += dur
    return start, start + LEAD, v, dur

def at(sid, phrase, v0, v, k=0.0):
    text = NAR[sid]
    i = text.find(phrase)
    assert i >= 0, (sid, phrase)
    return v0 + v * (i / len(text)) + k

def checklist(items, start, dur, top=470, left=150, width=760, gap=74, size=36):
    for text, t in items:
        cid = clip(f'<div class="chk" style="font-size:{size}px"><i></i><span>{text}</span></div>', t, start + dur - t, f'left:{left}px;top:{top}px;width:{width}px')
        tw.append(f"tl.fromTo('#{cid}',{{opacity:0,x:-30}},{{opacity:1,x:0,duration:0.45,ease:'power3.out'}},{r2(t)});")
        tw.append(f"tl.fromTo('#{cid} i',{{scale:0.4}},{{scale:1,duration:0.4,ease:'back.out(3)'}},{r2(t + 0.1)});")
        top += gap

def zoom(pid, t, scale, oy, d=0.8):
    """Camera move on a phone: scale around a point oy (screen px from the top)."""
    tw.append(f"tl.set('#{pid}',{{transformOrigin:'214px {oy}px'}},{r2(t)});")
    tw.append(f"tl.to('#{pid}',{{scale:{scale},duration:{d},ease:'power2.inOut'}},{r2(t)});")

def pop(sel, t, d=0.45):
    tw.append(f"tl.fromTo('{sel}',{{opacity:0,scale:0.6}},{{opacity:1,scale:1,duration:{d},ease:'back.out(2.2)'}},{r2(t)});")

def hx(inner, t, start, dur, style, anim='fade'):
    hid = clip(inner, t, start + dur - t, style)
    if anim == 'pop': pop(f'#{hid}', t)
    elif anim: fade_in(f'#{hid}', t)
    return hid

def counter_num(hid, t, frm, to, d=1.2, fmt=''):
    tw.append(f"(function(){{const o={{n:{frm}}};tl.to(o,{{n:{to},duration:{d},ease:'power1.out',onUpdate:()=>{{document.querySelector('#{hid} .n').textContent=Math.round(o.n)+'{fmt}'}}}},{r2(t)});}})();")

def arrow(x1, y1, x2, y2):
    import math
    a = math.atan2(y2 - y1, x2 - x1); L = 18
    p1 = (x2 - L * math.cos(a - 0.5), y2 - L * math.sin(a - 0.5)); p2 = (x2 - L * math.cos(a + 0.5), y2 - L * math.sin(a + 0.5))
    return [ln('path', d=f'M {x1} {y1} L {x2} {y2}'), ln('path', d=f'M {p1[0]:.0f} {p1[1]:.0f} L {x2} {y2} L {p2[0]:.0f} {p2[1]:.0f}')]

def box_icon(x, y, w=90, h=70):
    return [ln('rect', x=x, y=y, width=w, height=h, rx=6), ln('path', d=f'M {x} {y+h*0.3} L {x+w} {y+h*0.3}'), ln('path', d=f'M {x+w/2} {y} L {x+w/2} {y+h*0.3}')]

def warehouse_icon(x, y, s=1.0):
    return [ln('path', d=f'M {x} {y+90*s} L {x+130*s} {y} L {x+260*s} {y+90*s} L {x+260*s} {y+260*s} L {x} {y+260*s} Z'),
            ln('rect', x=x+70*s, y=y+150*s, width=120*s, height=110*s), ln('path', d=f'M {x+70*s} {y+187*s} L {x+190*s} {y+187*s}'),
            ln('path', d=f'M {x+70*s} {y+224*s} L {x+190*s} {y+224*s}')]

def phone_icon(x, y, s=1.0):
    return [ln('rect', x=x, y=y, width=110*s, height=200*s, rx=18*s), ln('path', d=f'M {x+40*s} {y+180*s} L {x+70*s} {y+180*s}')]

def scale_icon(x, y):
    return [ln('rect', x=x, y=y+150, width=260, height=60, rx=10), ln('rect', x=x+20, y=y+130, width=220, height=20, rx=4),
            ln('rect', x=x+95, y=y+165, width=70, height=30, rx=4)] + box_icon(x+30, y+60, 90, 70) + box_icon(x+140, y+60, 90, 70) + box_icon(x+85, y-10, 90, 70)

def S(sid, extra=0.0):
    s_, v0, v, d = scene(sid, extra)
    voice(sid, v0)
    return s_, v0, v, d, (lambda phrase, k=0.0: at(sid, phrase, v0, v, k))

GREEN, ORANGE = OK, DIFF

# 01 welcome
s, v0, v, d, A = S('01-welcome', 0.5)
neon_svg(warehouse_icon(330, 170, 0.9), s, d, s + 0.2, 1.0, 0.1)
neon_svg(box_icon(640, 330, 110, 85) + box_icon(660, 245, 80, 70), s, d, s + 0.5, 0.8, 0.1)
neon_svg(person(1270, 330, 0.8) + person(1380, 310, 0.9) + person(1490, 330, 0.8), s, d, s + 0.8, 0.8, 0.08)
neon_svg(phone_icon(1600, 180, 1.0), s, d, s + 1.1, 0.8)
t1 = clip('<div class="big">Annual Stock Count 2026</div><div class="sub">CCH Main Warehouse | BDS</div>', s, d, 'left:0;top:470px;width:1920px;text-align:center')
pop(f'#{t1} .big', s + 0.9, 0.6); fade_in(f'#{t1} .sub', s + 1.4)
neon_svg([ln('path', d='M 560 680 L 1360 680')], s, d, s + 1.5, 0.9)
for i, (txt, ph) in enumerate([('Why we count', 'why the stock count matters'), ('Roles and responsibilities', 'what each team member'), ('How to use Count Stock', 'how to use the Count Stock app')]):
    hx(f'<div class="agenda"><b>{i+1}</b>{txt}</div>', A(ph), s, d, f'left:{180 + i*560}px;top:720px;width:560px', 'pop')
h = hx('<div class="tag" style="background:#1b3547;border:3px solid #fff">New features in the app</div>', A('as the app includes'), s, d, 'left:0;top:830px;width:1920px;text-align:center', 'pop')
captions(NAR['01-welcome'], v0, v, 'center')

# 02 why
s, v0, v, d, A = S('02-why')
heading('Why do we count?', 'Shelf = System', s, d, 150)
neon_svg(warehouse_icon(1010, 200, 0.95) + box_icon(1090, 400, 60, 45) + box_icon(1160, 400, 60, 45), s, d, s + 0.3, 0.9, 0.06)
sysi = [ln('rect', x=1500, y=200, width=300, height=210, rx=12), ln('path', d='M 1600 410 L 1580 460 L 1720 460 L 1700 410')]
neon_svg(sysi, s, d, s + 0.7, 0.8)
hx('<div class="formula" style="font-size:36px">6323 · 120+3</div>', s + 1.2, s, d, 'left:1540px;top:250px;width:260px')
hx('<div class="formula" style="font-size:36px">7001 · 64</div>', s + 1.5, s, d, 'left:1540px;top:310px;width:260px')
eq = hx('<div class="big" style="font-size:120px">=</div>', A('reflects the stock'), s, d, 'left:1335px;top:230px;width:120px;text-align:center', 'pop')
label('Warehouse', 1140, 480, s + 0.8, s, d, 30, 300); label('System', 1650, 480, s + 1.0, s, d, 30, 300)
hx('<div class="lbl" style="font-size:40px">Count all stock, including:</div>', A('All stock must be counted'), s, d, 'left:150px;top:520px;width:800px')
checklist([('Warehouse stock', A('products on warehouse')), ('Fresh stock in fridges', A('fresh stock')), ('Spare parts', A('spare parts'))], s, d, 600)
ic = A('fresh stock')
neon_svg([ln('rect', x=1080, y=620, width=130, height=220, rx=12), ln('path', d='M 1080 700 L 1210 700'), ln('path', d='M 1190 650 L 1190 680'), ln('path', d='M 1190 720 L 1190 760')], ic, s + d - ic, ic, 0.6, 0.08)
sp = A('spare parts')
neon_svg([ln('circle', cx=1460, cy=730, r=80), ln('circle', cx=1460, cy=730, r=30)] + [ln('path', d=f'M {1460+int(80*c)} {730+int(80*sn)} L {1460+int(105*c)} {730+int(105*sn)}') for c, sn in [(1,0),(0,1),(-1,0),(0,-1),(.7,.7),(-.7,.7),(.7,-.7),(-.7,-.7)]], sp, s + d - sp, sp, 0.6, 0.04)
label('Fridges', 1145, 860, ic + 0.4, s, d, 28); label('Spare parts', 1460, 860, sp + 0.4, s, d, 28)
captions(NAR['02-why'], v0, v)

# 03 method
s, v0, v, d, A = S('03-method', 1.0)
heading('The counting method', 'Blind count', s, d, 120)
neon_svg(person(1050, 260, 0.8) + person(1300, 260, 0.8) + person(1600, 250, 0.95), s, d, s + 0.4, 0.8, 0.1)
label('Counter 1', 1050, 330, s + 0.7, s, d, 28); label('Counter 2', 1300, 330, s + 0.8, s, d, 28); label('Independent Counter', 1600, 340, s + 0.9, s, d, 28, 360)
hid_t = A('without seeing')
for x in (1050, 1300):
    hx('<div class="pill" style="background:#1b3547;border:2px solid #fff;font-size:34px;letter-spacing:.2em">• • •</div>', hid_t, s, A('Once both counters') - s, f'left:{x-70}px;top:120px', 'pop')
ct = A('opposite directions')
neon_svg([ln('rect', x=980, y=430, width=760, height=230, rx=10)] + [ln('rect', x=1000 + i*122, y=450, width=100, height=60) for i in range(6)] + [ln('rect', x=1000 + i*122, y=580, width=100, height=60) for i in range(6)], ct, s + d - ct, ct - 0.6, 0.6, 0.02, 2)
label('A', 945, 520, ct, s, d, 44, 60); label('B', 1775, 520, ct, s, d, 44, 60)
for (y, x0, x1, tag) in [(536, 1000, 1700, 'C1'), (556, 1700, 1000, 'C2')]:
    did = hx(f'<div class="dot" style="width:22px;height:22px"></div>', ct + 0.3, s, d, f'left:{x0}px;top:{y}px', 'pop')
    tw.append(f"tl.to('#{did}',{{x:{x1-x0},duration:{r2(max(3, A('The Independent Counter monitors') - ct))},ease:'none'}},{r2(ct + 0.5)});")
neon_svg(arrow(1000, 690, 1700, 690) + arrow(1700, 730, 1000, 730), ct, s + d - ct, ct + 0.2, 1.2, 0.3)
label('Counter 1: A → B', 1350, 700, ct + 1.0, s, d, 26, 400); label('Counter 2: B → A', 1350, 740, ct + 1.4, s, d, 26, 400)
ft = A('Once both counters')
hx(f'<div class="tag" style="background:{GREEN}">Match → Accepted</div>', ft, s, d, 'left:150px;top:560px;width:800px', 'pop')
hx(f'<div class="tag" style="background:{ORANGE}">Difference → Recount together</div>', A('The team then recounts'), s, d, 'left:150px;top:660px;width:800px', 'pop')
bullets([('Counter 1 and 2 count separately', A('Counters 1 and 2 count')), ('Opposite directions', ct)], s, ft - s, 470)
captions(NAR['03-method'], v0, v)

# 04 counters
s, v0, v, d, A = S('04-counters', 1.0)
heading('Counters 1 and 2', 'Your responsibilities', s, d, 120)
neon_svg(person(1450, 330, 1.3), s, d, s + 0.3, 0.9)
neon_svg([ln('rect', x=1560, y=330, width=170, height=230, rx=12)] + [ln('path', d=f'M 1590 {380+i*45} L 1700 {380+i*45}') for i in range(4)], s, d, s + 0.6, 0.8, 0.1)
checklist([('Count independently', A('independently and enter')), ('Stay within your assigned area', A('assigned area independently', 0.8)),
           ('Follow a clear counting route', A('Follow a clear')), ('Record every item found', A('Count every item')),
           ('Use the correct units', A('pallets, cases and individual units')), ('Unsure? Ask the Independent or an Admin', A('If you are unsure'))], s, d, 400)
dt = A('Please avoid discussing')
hx('<div class="tag" style="background:#B42318">Don\'t discuss your count</div>', dt, s, d, 'left:1180px;top:640px;width:700px;text-align:center', 'pop')
cal = A('A small handheld calculator')
neon_svg([ln('rect', x=1380, y=760, width=150, height=220, rx=16), ln('rect', x=1400, y=780, width=110, height=50, rx=6)] + [ln('rect', x=1400 + (i % 3) * 38, y=850 + (i // 3) * 38, width=28, height=28, rx=5) for i in range(9)], cal, s + d - cal, cal, 0.8, 0.03)
label('Cases per layer × layers', 1640, 840, cal + 0.6, s, d, 28, 380)
captions(NAR['04-counters'], v0, v)

# 05 independent
s, v0, v, d, A = S('05-independent', 1.0)
heading('Independent Counter', 'An active role', s, d, 120)
P = '05-independent-independent-'
pid = phone(s, d, [(P + '1-live', s, None)])
checklist([('Monitor the count', A('overseeing')), ('Answer questions', A('answer questions')), ('Carry out independent checks', A('perform your own checks')),
           ('Review completion requests', A('review their completion')), ('Lead reconciliation', A('You also lead')), ('Submit the team\'s count', A('submit the team'))], s, d, 400)
zoom(pid, A('perform your own checks'), 1.15, 500)
captions(NAR['05-independent'], v0, v)

# 06 admins
s, v0, v, d, A = S('06-admins', 1.0)
heading('Administrators', 'Manage the count', s, d, 120)
laptop(s, d, '06-admins-admin-live-count', 1000, 230, 820)
checklist([('Authorise the start', A('authorise the start')), ('Support teams', A('support teams')), ('Review submitted counts', A('review each team')),
           ('Manage technical issues', A('system or stock-related', -0.6)), ('Analyse and consolidate results', A('analyse the results')), ('Prepare system updates', A('prepare the final stock'))], s, d, 400, gap=72, size=34)
captions(NAR['06-admins'], v0, v)

# 07 what you need
s, v0, v, d, A = S('07-need', 1.0)
heading('What you need', 'Phone, internet and your card', s, d, 120)
neon_svg(phone_icon(250, 520, 1.2) + [ln('path', d='M 290 480 Q 316 465 342 480'), ln('path', d='M 260 445 Q 316 415 372 445'), ln('path', d='M 230 410 Q 316 365 402 410')], s, d, s + 0.4, 0.8, 0.1)
hx('<div class="lbl">Internet access</div>', A('internet access'), s, d, 'left:150px;top:800px;width:330px;text-align:center')
hx('<div class="lbl" style="font-size:28px;color:rgba(255,255,255,.8)">No connection? BDS provides one.</div>', A('If you do not have'), s, d, 'left:520px;top:620px;width:420px')
ct = A('Before the count')
card = hx('<div class="zcard"><div class="l"><h3>Main Warehouse<br>Team A</h3><div class="who"><b>Counter 1</b>Sam Carter</div><div class="pins">'
            '<div class="pin" id="cTP"><small>TEAM PIN</small><span>7542</span></div><div class="pin" id="cPP"><small>PERSONAL PIN</small><span>••••</span></div></div></div>'
            '<div class="r"><img src="assets/qr-demo.svg" alt=""><small>SCAN TO LOG IN</small></div></div>', ct, s, d, 'left:1000px;top:300px', 'pop')
tw.append(f"tl.fromTo('#{card}',{{rotation:-4}},{{rotation:0,duration:0.8,ease:'power2.out'}},{r2(ct)});")
for sel, ph in [('#' + card + ' .r', 'a QR code'), ('#cTP', 'a Team PIN'), ('#cPP', 'and a Personal PIN')]:
    tw.append(f"tl.fromTo('{sel}',{{boxShadow:'0 0 0 0 rgba(255,180,0,0)'}},{{boxShadow:'0 0 0 8px rgba(255,180,0,.9)',duration:0.3,yoyo:true,repeat:3}},{r2(A(ph))});")
hx('<div class="tag" style="background:#B42318">Personal PIN: keep it private</div>', A('Keep your Personal PIN'), s, d, 'left:1000px;top:740px;width:780px;text-align:center', 'pop')
checklist([('Exclude a count', A('excluding a count')), ('Sign at the end', A('signing at the end'))], s, d, 860, 1000, 780, 64, 32)
captions(NAR['07-need'], v0, v, 'left')

# 08 login
s, v0, v, d, A = S('08-login', 1.0)
heading('Logging in', 'Team PIN, then Personal PIN', s, d, 120)
P = '08-login-counter-1-'
hx('<img src="assets/qr-demo.svg" style="width:180px;background:#fff;padding:12px;border-radius:10px" alt="">', s + 0.4, s, A('Enter your Team PIN') - s, 'left:160px;top:430px', 'pop')
neon_svg(phone_icon(420, 420, 1.0) + arrow(360, 520, 410, 520), s, A('Enter your Team PIN') - s, s + 0.6, 0.6)
pid = phone(s, d, [(P + '1-login-empty', s, None), (P + '2-login-filled', A('followed by your Personal', 0.5), None), (P + '3-waiting', A('Once you have logged in'), None), (P + '4-counting', A('the screen for your role'), None)])
mark(pid, P + '1-login-empty', 'teamPin', A('Enter your Team PIN'), 1.8); mark(pid, P + '1-login-empty', 'userPin', A('followed by your Personal'), 1.6)
tap(pid, P + '2-login-filled', 'login', A('and press Log In'))
hx('<div class="agenda"><b>1</b>Team PIN</div>', A('Enter your Team PIN'), s, d, 'left:160px;top:640px;width:700px', 'pop')
hx('<div class="agenda"><b>2</b>Personal PIN</div>', A('followed by your Personal'), s, d, 'left:160px;top:730px;width:700px', 'pop')
hx('<div class="lbl" style="font-size:28px;color:rgba(255,255,255,.8)">Team PIN = your team · Personal PIN = you</div>', A('The Team PIN connects'), s, d, 'left:160px;top:830px;width:900px')
captions(NAR['08-login'], v0, v, 'left')

# 09 BPU
s, v0, v, d, A = S('09-bpu', 2.0)
heading('Product labels', 'Understanding BPU', s, d, 100)
lc = A('Let\'s use brand code 6323')
card = hx('<div class="label-card"><div class="row"><span class="k">Brand code</span><span class="v">6323</span></div>'
            '<div class="row"><span class="k">Product</span><span class="v">Coca-Cola Can Tall 330ml</span></div>'
            '<div class="row"><span class="k">BPU</span><span class="v">24 units per case</span></div>'
            '<div class="row"><span class="k">Pallet</span><span class="v">117 cases</span></div></div>', A('Most warehouse products'), s, d, 'left:150px;top:300px', 'pop')
for i, ph in enumerate(['Let\'s use brand code 6323', 'Let\'s use brand code 6323', 'Its BPU is 24', 'A full pallet contains']):
    tw.append(f"tl.fromTo('#{card} .row:nth-child({i+1})',{{backgroundColor:'rgba(255,200,0,0)'}},{{backgroundColor:'rgba(255,200,0,.35)',duration:0.3,yoyo:true,repeat:1}},{r2(A(ph) + i*0.3)});")
c1_ = hx('<div class="formula">1 case <span class="op">=</span> <span class="n">0</span> units</div>', A('Its BPU is 24'), s, d, 'left:150px;top:640px;width:800px')
counter_num(c1_, A('Its BPU is 24') + 0.2, 0, 24, 1.0)
c2_ = hx('<div class="formula">1 pallet <span class="op">=</span> <span class="n">0</span> cases</div>', A('A full pallet contains'), s, d, 'left:150px;top:710px;width:800px')
counter_num(c2_, A('A full pallet contains') + 0.2, 0, 117, 1.4)
P = '09-bpu-counter-1-'
pid = phone(s, d, [(P + '1-form', s, None), (P + '2-one-pallet', A('Instead of entering 117'), None)])
mark(pid, P + '1-form', 'info', A('Its BPU is 24'), 2.6)
mark(pid, P + '2-one-pallet', 'pallets', A('you can enter one pallet'), 3.2)
hx('<div class="tag" style="background:#0B6E4F">1 pallet → 117 cases</div>', A('The app knows'), s, d, 'left:150px;top:800px;width:800px', 'pop')
captions(NAR['09-bpu'], v0, v, 'left')

# 10 search
s, v0, v, d, A = S('10-search', 1.5)
heading('Searching', 'Find the product', s, d, 120)
P = '10-search-counter-1-'
pid = phone(s, d, [(P + '1-code', s, None), (P + '2-name', A('by all or part'), None), (P + '3-bin', A('or by location'), None), (P + '2-name', A('both active and inactive'), None)])
mark(pid, P + '1-code', 'search', A('use the search bar'), 2.5)
mark(pid, P + '2-name', 'inactive', A('both active and inactive', 0.4), 2.5)
checklist([('Brand code: 6323', A('by brand code')), ('Name: "coca"', A('by all or part')), ('Location: A-01', A('or by location'))], s, d, 420)
hx('<div class="tag" style="background:#C2410C">Check the product before entering the quantity</div>', A('Before selecting'), s, d, 'left:150px;top:720px;width:900px', 'pop')
captions(NAR['10-search'], v0, v, 'left')

# 11 enter
s, v0, v, d, A = S('11-enter', 1.5)
heading('Entering a count', 'Pallets · Cases · Units', s, d, 120)
P = '11-enter-counter-1-'
pid = phone(s, d, [('09-bpu-counter-1-1-form', s, None), (P + '1-filled', A('one full pallet'), None), (P + '2-saved', A('The count is now recorded'), None), (P + '3-already', A('If you search for the product again'), None)])
for key, ph in [('pallets', 'one full pallet'), ('cases', 'two additional cases'), ('units', 'three loose units')]:
    mark(pid, P + '1-filled', key, A(ph), 1.6)
tap(pid, P + '1-filled', 'confirm', A('press Confirm Count', 0.6)); mark(pid, P + '1-filled', 'confirm', A('Check your entry'), 2.0)
mark(pid, P + '3-already', 'tag', A('already been counted', -0.4), 2.4)
x = 150
for txt, ph in [('1 pallet', 'one full pallet'), ('+ 2 cases', 'two additional cases'), ('+ 3 units', 'three loose units')]:
    hx(f'<div class="formula">{txt}</div>', A(ph), s, d, f'left:{x}px;top:560px;width:300px', 'pop'); x += 260
hx('<div class="tag" style="background:#0B6E4F">Confirm Count</div>', A('press Confirm Count'), s, d, 'left:150px;top:680px;width:600px', 'pop')
hx('<div class="tag" style="background:#1b3547;border:3px solid #fff">✓ Already counted</div>', A('If you search'), s, d, 'left:150px;top:790px;width:600px', 'pop')
captions(NAR['11-enter'], v0, v, 'left')

# 12 unexpected location
s, v0, v, d, A = S('12-unexpected', 1.0)
heading('Unexpected location', 'Found in your area? Count it.', s, d, 120)
aisle = [ln('rect', x=760, y=330, width=1000, height=300, rx=10), ln('path', d='M 760 480 L 1760 480')]
for i in range(8):
    aisle += box_icon(790 + i*120, 360, 90, 90) if i != 5 else []
    aisle += box_icon(790 + i*120, 510, 90, 90)
neon_svg(aisle, s, d, s + 0.3, 0.8, 0.02, 2)
label('Snacks aisle', 1260, 650, s + 0.8, s, d, 30, 400)
coke = hx('<div style="width:90px;height:90px;border-radius:8px;background:#E41E2B;color:#fff;font-weight:700;font-size:20px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 20px rgba(255,80,80,.9)">COLA</div>', A('there might be a case'), s, d, 'left:1390px;top:360px', '')
tw.append(f"tl.fromTo('#{coke}',{{y:-400,opacity:0}},{{y:0,opacity:1,duration:0.8,ease:'bounce.out'}},{r2(A('there might be a case'))});")
neon_svg(person(1080, 790, 0.7) + [ln('path', d='M 1140 740 C 1250 700 1360 560 1420 460')], A('If it is physically'), s + d - A('If it is physically'), A('If it is physically'), 0.9, 0.2)
label('Your area: count it', 1080, 850, A('If it is physically', 0.5), s, d, 28, 360)
nt = A('Do not enter another')
neon_svg([ln('path', d='M 1820 300 L 1820 980')], nt, s + d - nt, nt, 0.8, 0, 6)
hx('<div class="tag" style="background:#B42318">Another team\'s area: don\'t count</div>', nt, s, d, 'left:1360px;top:700px;width:540px;text-align:right', 'pop')
bt = A('At the end of the process')
hx('<div class="formula" style="font-size:36px">Area 1 + Area 2 + Area 3 <span class="op">→</span> one total</div>', bt, s, d, 'left:150px;top:500px;width:600px', 'pop')
captions(NAR['12-unexpected'], v0, v, 'left')

# 13 add to count
s, v0, v, d, A = S('13-add', 1.5)
heading('Same product, another place', 'Add to Count', s, d, 120)
P = '13-add-counter-1-'
pid = phone(s, d, [('11-enter-counter-1-3-already', s, None), (P + '1-choice', A('Search for the product and select', 1.0), None), (P + '2-add', A('enter the additional'), None)])
mark(pid, '11-enter-counter-1-3-already', 'tag', A('marked as already counted'), 2.0)
tap(pid, P + '1-choice', 'add', A('Choose Add to Count'))
mark(pid, P + '2-add', 'cases', A('enter the additional', 0.4), 2.2); tap(pid, P + '2-add', 'confirm', A('press Confirm Addition', 0.5))
r0 = A('The new quantity is added')
hx('<div class="formula">Previous count <span class="op">·</span> 1p 2c 3u</div>', A('existing count'), s, d, 'left:150px;top:480px;width:900px', 'pop')
hx('<div class="formula">Additional count <span class="op">·</span> + 1 case</div>', A('enter the additional'), s, d, 'left:150px;top:570px;width:900px', 'pop')
tot = hx('<div class="formula" style="color:#7ee2a8">New total <span class="op">·</span> <span class="n">119</span> cases + 3 units</div>', r0, s, d, 'left:150px;top:670px;width:900px', 'pop')
counter_num(tot, r0 + 0.3, 119, 120, 0.8)
hx('<div class="lbl" style="font-size:28px;color:rgba(255,255,255,.8)">1 pallet = 117 cases, so 1p 2c = 119 cases</div>', r0 + 0.5, s, d, 'left:150px;top:760px;width:900px')
captions(NAR['13-add'], v0, v, 'left')

# 14 edit
s, v0, v, d, A = S('14-edit', 1.5)
heading('Fixing a mistake', 'Edit Count', s, d, 120)
P = '14-edit-counter-1-'
pid = phone(s, d, [(P + '1-which', s, None), (P + '2-fixed', A('Enter the correct quantity'), None)])
mark(pid, P + '1-which', 'list', A('the app asks which'), 2.2); mark(pid, P + '1-which', 'second', A('Check the quantity and time'), 2.6)
tap(pid, P + '1-which', 'second', A('Check the quantity and time', 2.4))
mark(pid, P + '2-fixed', 'cases', A('Enter the correct quantity', 0.3), 2.0); tap(pid, P + '2-fixed', 'save', A('press Save Edit', 0.4))
b4 = hx('<div class="formula">Before: <span class="strike">1 unit</span></div>', A('accidentally entered'), s, d, 'left:150px;top:480px;width:700px', 'pop')
tw.append(f"tl.to('#{b4} .strike',{{'--s':1,duration:0.4}},{r2(A('Enter the correct quantity'))});")
hx('<div class="formula" style="color:#7ee2a8">After: 1 case</div>', A('Enter the correct quantity', 0.3), s, d, 'left:150px;top:570px;width:700px', 'pop')
hx('<div class="tag" style="background:#1b3547;border:3px solid #fff">Edit changes an entry. It does not add.</div>', A('Remember: editing'), s, d, 'left:150px;top:690px;width:900px', 'pop')
captions(NAR['14-edit'], v0, v, 'left')

# 15 exclude
s, v0, v, d, A = S('15-exclude', 2.0)
heading('Wrong product', 'Exclude a count', s, d, 120)
P = '15-exclude-counter-1-'
ht = A('Press and hold Hold to exclude')
pid = phone(s, d, [('11-enter-counter-1-3-already', s, None), (P + '1-edit', A('Search for the product you selected'), None), (P + '2-holding', ht + 0.4, None),
                   (P + '3-warning', ht + 4.2, None), (P + '4-pin', A('enter your Personal PIN', 0.6), None), (P + '5-done', A('The entry is excluded'), None)])
mark(pid, P + '1-edit', 'hold', ht, 4.4, 4.0, 10)
countdown(ht, 720)
mark(pid, P + '3-warning', 'pin', A('enter your Personal PIN'), 1.4)
tap(pid, P + '4-pin', 'exclude', A('and press Exclude count', 0.4))
hx('<div class="formula" style="font-size:36px">Counted: Coca-Cola <b>Cans</b></div>', A('you may have counted'), s, d, 'left:150px;top:470px;width:900px', 'pop')
w = hx('<div class="formula" style="font-size:36px">Recorded: Coca-Cola <span class="strike">Bottles</span></div>', A('accidentally recorded'), s, d, 'left:150px;top:540px;width:900px', 'pop')
tw.append(f"tl.to('#{w} .strike',{{'--s':1,duration:0.4}},{r2(A('The entry is excluded'))});")
hx('<div class="tag" style="background:#1b3547;border:3px solid #fff">Actions are recorded for audit</div>', A('remains recorded'), s, d, 'left:150px;top:640px;width:800px', 'pop')
captions(NAR['15-exclude'], v0, v, 'left')

# 16 weight
s, v0, v, d, A = S('16-weight', 2.0)
heading('Picking line', 'Counting by weight', s, d, 100)
P = '16-weight-counter-1-'
pid = phone(s, d, [('10-search-counter-1-1-code', s, None), (P + '1-mode', A('choose Count by Weight'), None), (P + '2-first', A('Enter the number of grey'), None), (P + '3-second', A('If you also have full cases'), None)])
mark(pid, P + '1-mode', 'mode', A('choose Count by Weight', 0.3), 2.4)
mark(pid, P + '2-first', 'boxes', A('Enter the number of grey', 0.4), 2.2); mark(pid, P + '2-first', 'gross', A('Then enter the gross'), 2.4)
mark(pid, P + '3-second', 'full', A('If you also have full cases', 0.5), 2.6); mark(pid, P + '3-second', 'add', A('select Add another weighing'), 2.6)
neon_svg(scale_icon(560, 280), s, d, s + 0.5, 0.9, 0.05)
f1 = A('The app deducts')
hx('<div class="formula" style="font-size:38px">6,870 g <span class="op">−</span> 3 × 640 g boxes</div>', f1, s, d, 'left:150px;top:620px;width:900px', 'pop')
hx('<div class="formula" style="font-size:38px"><span class="op">=</span> 4,950 g <span class="op">÷</span> 165 g <span class="op">=</span> 30 units</div>', f1 + 1.6, s, d, 'left:150px;top:690px;width:900px', 'pop')
hx('<div class="formula" style="font-size:38px">+ 2 full cases <span class="op">·</span> + weighing 2</div>', A('If you also have full cases'), s, d, 'left:150px;top:770px;width:900px', 'pop')
hx('<div class="tag" style="background:#0B6E4F">Final count in cases and units</div>', A('The quantities are converted'), s, d, 'left:150px;top:870px;width:800px', 'pop')
captions(NAR['16-weight'], v0, v, 'left')

# 17 tolerance
s, v0, v, d, A = S('17-tolerance', 1.5)
heading('Weight counting', '2% tolerance', s, d, 100)
neon_svg(scale_icon(160, 430) + scale_icon(540, 430), s, d, s + 0.3, 0.8, 0.03)
hx('<div class="tag" style="background:#1b3547;border:3px solid #fff">C1: 64 units</div>', s + 0.9, s, d, 'left:170px;top:690px', 'pop')
hx('<div class="tag" style="background:#1b3547;border:3px solid #fff">C2: 63 units</div>', s + 1.2, s, d, 'left:560px;top:690px', 'pop')
hx('<div class="tag" style="background:#0B6E4F">Within 2%</div>', A('accepted tolerance'), s, d, 'left:400px;top:800px', 'pop')
P = '17-tolerance-independent-'
pid = phone(s, d, [(P + '1-tolerance', s, None)])
mark(pid, P + '1-tolerance', 'row', A('the app shows it'), 3.0); mark(pid, P + '1-tolerance', 'reconcile', A('can use one of the counts'), 3.0)
hx('<div class="lbl" style="font-size:30px;color:rgba(255,255,255,.85)">Independent: use a count or reconcile</div>', A('can use one of the counts'), s, d, 'left:150px;top:900px;width:900px')
captions(NAR['17-tolerance'], v0, v, 'left')

# 18 finish
s, v0, v, d, A = S('18-finish', 2.5)
heading('Counters', 'Hold to finish', s, d, 100)
ht = A('press and hold Hold to finish')
P = '18-finish-counter-1-'
pid = phone(s, d, [(P + '1-before', s, None), (P + '2-holding', ht + 0.3, None), (P + '3-confirm', ht + 4.1, None), (P + '4-waiting', A('let your Independent'), None), (P + '5-rejected', A('If the request is rejected'), None)], x=880)
mark(pid, P + '1-before', 'hold', ht, 4.2, 4.0, 10)
countdown(ht, 500)
tap(pid, P + '3-confirm', 'confirm', A('Confirm that you want', 0.8))
ip = A('Your Independent Counter receives')
pid2 = phone(ip, s + d - ip, [('19-review-independent-1-request', ip, None)], x=1400)
mark(pid2, '19-review-independent-1-request', 'request', ip + 0.6, 3.0)
neon_svg(arrow(1320, 500, 1390, 500), ip, s + d - ip, ip, 0.5, 0, 4)
hx(f'<div class="tag" style="background:{GREEN};font-size:32px">Accepted → next stage</div>', A('Once both counters'), s, d, 'left:150px;top:760px;width:700px', 'pop')
hx(f'<div class="tag" style="background:{ORANGE};font-size:32px">Rejected → back to counting</div>', A('If the request is rejected'), s, d, 'left:150px;top:850px;width:700px', 'pop')
captions(NAR['18-finish'], v0, v, 'left')

# 19 review
s, v0, v, d, A = S('19-review', 1.5)
heading('Independent Counter', 'Review requests', s, d, 120)
P = '19-review-independent-'
pid = phone(s, d, [(P + '1-request', s, None), ('18-finish-counter-1-5-rejected', A('reject the request and ask', 1.0), None)])
mark(pid, P + '1-request', 'request', A('review each completion'), 2.5)
mark(pid, P + '1-request', 'reject', A('reject the request'), 1.2)
checklist([('Area fully counted?', A('Consider whether')), ('Any issues left?', A('whether any issues'))], s, d, 460)
mi = A('if you notice that a product')
neon_svg(box_icon(200, 680, 110, 85) + [ln('circle', cx=255, cy=722, r=80)], mi, s + d - mi, mi, 0.7)
hx('<div class="lbl" style="font-size:32px">Missed item → Reject</div>', mi + 0.5, s, d, 'left:360px;top:700px;width:600px')
hx(f'<div class="tag" style="background:{GREEN}">Satisfied → Accept</div>', A('Once you are satisfied'), s, d, 'left:150px;top:860px;width:700px', 'pop')
captions(NAR['19-review'], v0, v, 'left')

# 20 reconciliation
s, v0, v, d, A = S('20-reconcile', 1.5)
heading('Independent Counter', 'Reconciliation', s, d, 100)
P = '20-reconcile-independent-'
pid = phone(s, d, [(P + '1-comparison', s, None), (P + '2-form', A('the Independent Counter enters it'), None), (P + '3-reconciled', A('This reconciled quantity'), None)])
mark(pid, P + '1-comparison', 'row', A('These are items'), 3.0)
mark(pid, P + '2-form', 'cases', A('the Independent Counter enters it', 0.4), 1.8); tap(pid, P + '2-form', 'confirm', A('the Independent Counter enters it', 2.0))
mark(pid, P + '3-reconciled', 'row', A('This reconciled quantity', 0.3), 3.0)
hx('<div class="tag" style="background:#1b3547;border:3px solid #fff">Counter 1: 5 cases</div>', A('These are items'), s, d, 'left:150px;top:420px', 'pop')
hx(f'<div class="tag" style="background:{ORANGE}">Counter 2: 6 cases</div>', A('These are items', 0.5), s, d, 'left:150px;top:510px', 'pop')
tt = A('Bring the team together')
neon_svg(person(260, 720, 0.7) + person(400, 720, 0.7) + person(540, 720, 0.8) + box_icon(650, 690, 100, 80), tt, s + d - tt, tt, 0.8, 0.08)
hx(f'<div class="tag" style="background:{GREEN}">Agreed: 6 cases → final</div>', A('This reconciled quantity'), s, d, 'left:150px;top:860px', 'pop')
captions(NAR['20-reconcile'], v0, v, 'left')

# 21 submit
s, v0, v, d, A = S('21-submit', 2.0)
heading('Independent Counter', 'Submit to the Administrator', s, d, 100)
P = '21-submit-independent-'
ht = A('presses and holds')
pid = phone(s, d, [(P + '1-submit', s, None), (P + '2-sealed', ht + 4.4, None)], x=1400)
mark(pid, P + '1-submit', 'hold', ht, 4.4, 4.0, 10)
rv = A('The Administrator reviews')
laptop(rv, s + d - rv, '21-submit-admin-admin-review', 770, 300, 540)
xs = 150
for i, (txt, ph) in enumerate([('Independent', 'After reconciliation'), ('Administrator', 'The Administrator reviews')]):
    hx(f'<div class="flowbox">{txt}</div>', A(ph), s, d, f'left:{xs + i*300}px;top:600px;width:250px', 'pop')
neon_svg(arrow(405, 640, 445, 640), rv, s + d - rv, rv, 0.4)
hx(f'<div class="tag" style="background:{GREEN};font-size:32px">Accepted → Signatures</div>', A('Once the Administrator accepts'), s, d, 'left:150px;top:740px;width:700px', 'pop')
hx(f'<div class="tag" style="background:{ORANGE};font-size:32px">Returned → recount those items</div>', A('If items are returned'), s, d, 'left:150px;top:830px;width:700px', 'pop')
captions(NAR['21-submit'], v0, v, 'left')

# 22 sign
s, v0, v, d, A = S('22-sign', 1.5)
heading('Signatures', 'Sign with your Personal PIN', s, d, 120)
P = '22-sign-'
pid = phone(s, d, [(P + 'counter-1-1-counter-popup', s, None), (P + 'counter-1-1-counter-pin', A('Counters 1 and 2 sign first'), None), (P + 'counter-1-1-counter-signed', A('The Independent Counter signs'), None),
                   (P + 'independent-2-independent-pin', A('The Independent Counter signs', 1.5), None), (P + 'independent-3-all-signed', A('Once all signatures'), None)])
mark(pid, P + 'counter-1-1-counter-popup', 'pin', A('using their Personal PIN'), 2.0)
tap(pid, P + 'counter-1-1-counter-pin', 'confirm', A('Counters 1 and 2 sign first', 1.2))
y = 470
for i, (txt, ph) in enumerate([('Counter 1', 'Counters 1 and 2 sign first'), ('Counter 2', 'Counters 1 and 2 sign first'), ('Independent Counter', 'The Independent Counter signs'), ('Admin closes the team', 'the Administrator closes')]):
    t = A(ph, 0.5 * (i == 1))
    hx(f'<div class="agenda"><b>{i+1 if i < 3 else "✓"}</b>{txt}</div>', t, s, d, f'left:150px;top:{y}px;width:800px', 'pop'); y += 100
hx('<div class="lbl" style="font-size:28px;color:rgba(255,255,255,.8)">PINs always masked: ••••</div>', s + 1.0, s, d, 'left:150px;top:880px;width:800px')
captions(NAR['22-sign'], v0, v, 'left')

# 23 absent
s, v0, v, d, A = S('23-absent', 1.5)
heading('Exceptional circumstances', 'Someone has to leave', s, d, 100)
P = '23-absent-independent-'
pid = phone(s, d, [(P + '1-panel', s, None), (P + '2-form', A('records the reason'), None)])
mark(pid, P + '1-panel', 'absent', A('marks that counter as absent'), 2.0)
mark(pid, P + '2-form', 'record', A('confirms with their own'), 2.4)
leave = neon_svg(person(300, 520, 0.7), s, d, s + 0.3, 0.6)
tw.append(f"tl.to('#{leave}',{{x:-260,opacity:0.2,duration:1.6,ease:'power1.in'}},{r2(A('a counter has to leave'))});")
hx('<div class="flowbox" style="text-align:left;font-size:30px">Counter leaves → Independent marks <b>Absent</b>, reason + own PIN</div>', A('the Independent Counter marks'), s, d, 'left:150px;top:640px;width:900px', 'pop')
hx('<div class="flowbox" style="text-align:left;font-size:30px">Independent leaves → Admin marks Absent, a counter <b>witnesses</b> with PIN</div>', A('If the Independent Counter has to leave'), s, d, 'left:150px;top:780px;width:900px', 'pop')
captions(NAR['23-absent'], v0, v, 'left')

# 24 consolidation and close
s, v0, v, d, A = S('24-close', 7.0)
heading('Consolidation', 'One final result', s, d, 100)
steps = [('Team counts', 'Once all teams'), ('Signatures', 'obtained the required'), ('Consolidated results', 'the overall results'), ('Count and audit files', 'The count and audit files')]
x = 150
for i, (txt, ph) in enumerate(steps):
    hx(f'<div class="flowbox" style="font-size:30px">{txt}</div>', A(ph), s, d, f'left:{x}px;top:440px;width:360px', 'pop')
    if i: neon_svg(arrow(x - 70, 482, x - 12, 482), A(ph), s + d - A(ph), A(ph), 0.4, 0, 4)
    x += 440
lp = A('The count and audit files')
laptop(lp, A('Thank you for') - lp, '24-close-admin-1-closed', 560, 560, 800)
end = A('Thank you for')
hx('<div class="big" style="font-size:80px">Thank you for your participation.</div><div class="sub" style="font-size:48px">Have a good stock count.</div>', end, s, d, 'left:0;top:620px;width:1920px;text-align:center', 'pop')
captions(NAR['24-close'], v0, v, 'center')

total = T[0]
tw.append(f"tl.fromTo('#grid',{{backgroundPosition:'0px 0px'}},{{backgroundPosition:'0px 1280px',duration:{r2(total)},ease:'none'}},0);")
tw.append(f"tl.to('#fadeout',{{opacity:1,duration:1.5}},{r2(total - 1.5)});")
