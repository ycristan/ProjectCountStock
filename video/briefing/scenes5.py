# v5 scenes (run by v5.py): all 24 scenes of the briefing, in narration order.
# Left: what the narration explains, drawn and animated. Right: the real app in a phone, driven by a hand.
# Every cue is tied to a phrase of the narration (A), so each point appears when the voice says it.

PH_X, PH_Y = 1350, 30

def mini_pallet():
    u, ox, oy = 15, 52, 70
    s = pallet_svg(u, ox, oy, 4.5, 3)
    for L in range(2):
        for i in range(3):
            for j in range(3):
                s += case_box(i * 1.5, j, 0.34 + L * 0.6, 1.5, 1, 0.6, u, ox, oy, tape=False)
    return svg_wrap(s, 130, 100)
def mini_case():
    return svg_wrap(case_box(0, 0, 0, 1.6, 1.1, 0.9, 34, 42, 56), 130, 100)
def mini_can():
    return f'<div style="width:130px;height:100px;display:flex;align-items:center;justify-content:center">{hero_can(40, 58)}</div>'

# ---------- shared pieces for all scenes ----------
L0 = 140                                    # left margin of the content area

_IC = {  # lucide icons (ISC licence), stroke only
    'phone': '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/>',
    'wifi': '<path d="M5 13a10 10 0 0 1 14 0"/><path d="M8.5 16.5a5 5 0 0 1 7 0"/><path d="M2 8.82a15 15 0 0 1 20 0"/><path d="M12 20h.01"/>',
    'lock': '<rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/>',
    'eyeoff': '<path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"/><path d="M10.73 5.08A10.43 10.43 0 0 1 12 5c7 0 10 7 10 7a13.16 13.16 0 0 1-1.67 2.68"/><path d="M6.61 6.61A13.526 13.526 0 0 0 2 12s3 7 10 7a9.74 9.74 0 0 0 5.39-1.61"/><path d="m2 2 20 20"/>',
    'eye': '<path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"/><circle cx="12" cy="12" r="3"/>',
    'chat': '<path d="M7.9 20A9 9 0 1 0 4 16.1L2 22Z"/>',
    'help': '<circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/>',
    'repeat': '<path d="m17 2 4 4-4 4"/><path d="M3 11v-1a4 4 0 0 1 4-4h14"/><path d="m7 22-4-4 4-4"/><path d="M21 13v1a4 4 0 0 1-4 4H3"/>',
    'download': '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
    'upload': '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
    'users': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
    'wrench': '<path d="M14.7 6.3a1 1 0 0 0 0 1.4l1.6 1.6a1 1 0 0 0 1.4 0l3.77-3.77a6 6 0 0 1-7.94 7.94l-6.91 6.91a2.12 2.12 0 0 1-3-3l6.91-6.91a6 6 0 0 1 7.94-7.94l-3.76 3.76z"/>',
    'snow': '<path d="M2 12h20"/><path d="M12 2v20"/><path d="m20 16-4-4 4-4"/><path d="m4 8 4 4-4 4"/><path d="m16 4-4 4-4-4"/><path d="m8 20 4-4 4 4"/>',
    'chart': '<path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/>',
    'play': '<path d="M6 3l14 9-14 9V3z"/>',
    'pen': '<path d="M12 20h9"/><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    'flag': '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><path d="M4 22v-7"/>',
    'check': '<path d="M20 6 9 17l-5-5"/>',
    'x': '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    'pin': '<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
    'ban': '<circle cx="12" cy="12" r="10"/><path d="m4.9 4.9 14.2 14.2"/>',
    'sum': '<path d="M18 7V4H6l6 8-6 8h12v-3"/>',
    'search': '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>',
    'leave': '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/>',
    'shield': '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10"/>',
    'plus': '<path d="M5 12h14"/><path d="M12 5v14"/>',
    'clock': '<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
    'scale': '<path d="m16 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="m2 16 3-8 3 8c-.87.65-1.92 1-3 1s-2.13-.35-3-1Z"/><path d="M7 21h10"/><path d="M12 3v18"/><path d="M3 7h2c2 0 5-1 7-2 2 1 5 2 7 2h2"/>',
    'arrow': '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
}
def ico(name, size=44, color='#fff', sw=2):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="{color}" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" style="flex:none">{_IC[name]}</svg>')

def step(no, text, w=None, cls='', fs=None):
    st = (f'width:{w}px;' if w else '') + (f'font-size:{fs}px;' if fs else '')
    return f'<div class="step {cls}" style="{st}"><span class="no">{no}</span><span>{text}</span></div>'

def lit(sel, t):
    """Turn a step amber when the voice reaches it."""
    T(f"tl.to('{sel} .step',{{borderColor:'#FFB547',backgroundColor:'rgba(255,181,71,.10)',duration:0.3}},{r2(t)});")
def unlit(sel, t):
    T(f"tl.to('{sel} .step',{{borderColor:'rgba(255,255,255,.14)',backgroundColor:'rgba(255,255,255,.06)',duration:0.3}},{r2(t)});")

def outs(ids, t):
    for i in ids: out(f'#{i}', t)

def role(letter, name, size=150, color='rgba(255,255,255,.25)'):
    return (f'<div class="role"><div class="av" style="width:{size}px;height:{size}px;font-size:{int(size*0.34)}px;border-color:{color}">{letter}</div>'
            f'<div class="nm">{name}</div></div>')

def warehouse_svg(u=50):
    """Long rack, three bays, three levels; cases drop in (class .cs)."""
    ox, oy = 2.2 * u + 10, 6.4 * u
    s = ''
    for bay in range(3):
        x0 = bay * 3.6
        for z_ in (0.3, 2.3, 4.3):
            s += cube(x0, 0, z_, 3.6, 2.4, 0.15, u, ox, oy, ('#E06C3B', '#B9542C', '#9C4523'))
            n = 2 if (bay + int(z_)) % 3 else 1
            for k in range(n):
                s += f'<g class="cs">{case_box(x0 + 0.3 + k * 1.6, 0.4, z_ + 0.15, 1.4, 1.5, 1.2, u, ox, oy)}</g>'
    for x_ in (0, 3.6, 7.2, 10.8):
        s += cube(x_ - 0.1, 2.3, 0, 0.2, 0.2, 6.2, u, ox, oy, STEEL)
    return svg_wrap(s, int(ox + 11.0 * C30 * u + 20), int(oy + 6.7 * 0.5 * u * 2 + 20))

def vcard(title, art, value, vcol='#fff', w=520, h=380, cls=''):
    """Value card: title on top, drawing centred in its own area, number below (starts at 0, rolled by roll())."""
    return (f'<div class="pcard {cls}" style="width:{w}px;height:{h}px;justify-content:flex-start">'
            f'<div style="font-size:30px;font-weight:600;color:rgba(255,255,255,.8)">{title}</div><div class="art">{art}</div>'
            f'<div class="big mono vn" style="font-size:72px;color:{vcol}">0</div></div>')
def roll(cid, t, n, d=1.4):
    counter(f'#{cid} .vn', t + 0.2, 0, n, d)

# ================= 01  WELCOME =================
s, v0, e, A = scene('01-welcome', pre=1.2)
heading('01', 'CCH Main Warehouse &middot; BDS', 'Annual stock count 2026', s, e)
tp = A('Please pay close attention')
wh = hx(warehouse_svg(46), s + 0.3, tp, 'left:1170px;top:250px', 'fade')
T(f"tl.fromTo('#{wh} .cs',{{opacity:0,y:-70}},{{opacity:1,y:0,duration:0.35,ease:'bounce.out',stagger:0.22}},{r2(s + 0.8)});")
T(f"tl.fromTo('#{wh}',{{x:40}},{{x:-30,duration:{r2(tp - s)},ease:'none'}},{r2(s + 0.3)});")
out(f'#{wh}', tp - 0.5)
ag = []
for n, (txt, icn, ph_) in enumerate([('Why the count matters', 'chart', 'why the stock count matters'),
                                      ('Who does what', 'users', 'what each team member'),
                                      ('How to use the Count Stock app', 'phone', 'how to use the Count Stock app')]):
    i = hx(f'<div class="step" style="width:860px"><span class="no">{n+1}</span>{ico(icn, 40, "#FFB547")}<span>{txt}</span></div>', A(ph_), tp, f'left:{L0}px;top:{320 + n * 130}px', 'left')
    ag.append(i)
    T(f"tl.to('#{i} .step',{{borderColor:'#FFB547',duration:0.3,yoyo:true,repeat:1}},{r2(A(ph_) + 0.3)});")
outs(ag, tp - 0.4)
ph = Phone(PH_X, PH_Y, tp, e, '08-login-counter-1-4-counting')
ph.zoom(A('the app includes') - 0.3, 1.35, 390, 1000, 1560, 450)
c1 = hx(chip(ico('help', 40, '#FFB547') + 'Even if you have counted before', cls='hot'), A('even if you have taken part'), e, f'left:{L0}px;top:320px', 'pop')
hx(tick('Easier'), A('make the process easier'), e, f'left:{L0}px;top:470px', 'left')
hx(tick('More accurate'), A('more accurate'), e, f'left:{L0}px;top:560px', 'left')
ph.build()

# ================= 02  WHY =================
s, v0, e, A = scene('02-why')
wipe(s)
heading('02', 'Why we count', 'System stock = physical stock', s, e)
ta = A('All stock must be counted')
sysc = hx(vcard('In the system', ico('chart', 120, '#7FD3FF', 1.6), '120'), A('recorded in our systems'), ta, 'left:200px;top:300px', 'left')
roll(sysc, A('recorded in our systems'), 120)
def stack(u):
    g = pallet_svg(u, 0, 0)
    for L in range(4):
        for i_, j_ in ((0, 0), (1.5, 0), (3, 0), (0, 1), (1.5, 1), (3, 1), (0, 2), (1.5, 2), (3, 2)):
            g += case_box(i_, j_, 0.34 + L * 0.6, 1.5, 1, 0.6, u, 0, 0, tape=False)
    return g
stk = stack(26)
phy = hx(vcard('On the shelf', svg_wrap(stk, 200, 170), '120'), A('physically held'), ta, 'left:1000px;top:300px', 'left')
roll(phy, A('physically held'), 120)
eq = hx('<div class="big" style="color:#2BD17E">=</div>', A('physically held') + 0.6, ta, 'left:810px;top:400px', 'pop')
outs([sysc, phy, eq], ta - 0.4)
st = hx('<div class="kin" style="font-size:96px"><span class="l">ALL</span> stock is counted</div>', ta, A('An accurate count'), f'left:{L0}px;top:270px', 'left')
cats = []
fr = svg_wrap(cube(0, 0, 0, 1.6, 1.4, 2.6, 56, 70, 175, ('#EEF3F7', '#C9D4DD', '#A9B8C5')) +
              f'<line x1="{P(1.6,0.3,0.2,56,70,175)[0]:.0f}" y1="{P(1.6,0.3,0.2,56,70,175)[1]:.0f}" x2="{P(1.6,0.3,2.4,56,70,175)[0]:.0f}" y2="{P(1.6,0.3,2.4,56,70,175)[1]:.0f}" stroke="#7C93A7" stroke-width="5"/>', 170, 190)
for n, (txt, art, ph_) in enumerate([('Shelves and pallets', svg_wrap(stack(34)), 'warehouse shelves and pallets'),
                                     ('Fresh stock in fridges', f'{fr}{ico("snow", 80, "#7FD3FF")}', 'fresh stock in fridges'),
                                     ('Spare parts', ico('wrench', 200, '#FFB547', 1.3), 'spare parts')]):
    i = hx(f'<div class="pcard" style="width:500px;height:400px"><div class="art">{art}</div><div class="nm">{txt}</div></div>', A(ph_), A('An accurate count'), f'left:{L0 + n * 560}px;top:420px', 'pop')
    cats.append(i)
outs(cats + [st], A('An accurate count') - 0.4)
td = A('identify discrepancies')
s2 = hx(vcard('In the system', ico('chart', 120, '#7FD3FF', 1.6), '120'), A('An accurate count'), e, 'left:200px;top:300px', 'left')
p2 = hx(vcard('On the shelf', svg_wrap(stk, 200, 170), '118', '#FF8A3D'), A('An accurate count') + 0.3, e, 'left:1000px;top:300px', 'left')
roll(s2, A('An accurate count'), 120)
roll(p2, A('An accurate count') + 0.3, 118)
ne = hx('<div class="big" style="color:#FF5A5F">&ne;</div>', td, e, 'left:810px;top:400px', 'pop')
d1 = hx(chip(ico('search', 40, '#FFB547') + 'Discrepancy found', cls='hot'), td + 0.3, A('as reliable as possible') - 0.2, 'left:700px;top:720px', 'pop')
out(f'#{d1}', A('as reliable as possible') - 0.4)
hx(chip(ico('shield', 40, '#2BD17E') + 'Reliable records', cls='good'), A('as reliable as possible'), e, 'left:720px;top:720px', 'pop')

# ================= 03  METHOD =================
s, v0, e, A = scene('03-method')
wipe(s)
heading('03', 'How we count', 'Blind count, three roles', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '08-login-counter-1-4-counting')
tr_ = A('To reduce contact')
rs = []
for n, (l, nm, ph_) in enumerate([('C1', 'Counter 1', 'Counter 1,'), ('C2', 'Counter 2', 'Counter 2 and'), ('I', 'Independent<br>Counter', 'an Independent Counter')]):
    i = hx(role(l, nm, 150, '#FFB547' if l == 'I' else 'rgba(255,255,255,.25)'), A(ph_), tr_, f'left:{L0 + 40 + n * 340}px;top:290px', 'pop')
    rs.append(i)
tb = A('without seeing each other')
bl = hx(chip(ico('eyeoff', 42, '#FFB547') + 'Blind: each counter sees only their own count', cls='hot'), tb, tr_, f'left:{L0}px;top:620px', 'pop')
ph.zoom(A('count their assigned area separately'), 1.45, 390, 880, 1560, 470)
ph.ring(BOX['08-login-counter-1-4-counting']['blind'], tb, 3.0)
outs(rs + [bl], tr_ - 0.4)
# aisle: C1 walks A->B, C2 walks B->A
aisle = ('<svg viewBox="0 0 1100 330" width="1040" height="312">'
         '<rect x="60" y="10" width="980" height="70" rx="10" fill="rgba(255,255,255,.12)" stroke="rgba(255,255,255,.3)" stroke-width="2"/>'
         '<rect x="60" y="250" width="980" height="70" rx="10" fill="rgba(255,255,255,.12)" stroke="rgba(255,255,255,.3)" stroke-width="2"/>'
         + ''.join(f'<rect x="{80 + k * 96}" y="22" width="80" height="46" rx="6" fill="#C9925A"/><rect x="{80 + k * 96}" y="262" width="80" height="46" rx="6" fill="#C9925A"/>' for k in range(10)) +
         '<text x="20" y="178" fill="#FFB547" font-size="54" font-weight="600" font-family="IBM Plex Sans">A</text>'
         '<text x="1050" y="178" fill="#FFB547" font-size="54" font-weight="600" font-family="IBM Plex Sans">B</text>'
         '<line class="p1" x1="90" y1="130" x2="1010" y2="130" stroke="#7FD3FF" stroke-width="6" stroke-dasharray="920" stroke-linecap="round"/>'
         '<line class="p2" x1="1010" y1="200" x2="90" y2="200" stroke="#FF8A3D" stroke-width="6" stroke-dasharray="920" stroke-linecap="round"/>'
         '<g class="t1"><circle cx="90" cy="130" r="30" fill="#7FD3FF"/><text x="90" y="141" text-anchor="middle" font-size="28" font-weight="600" fill="#0B1B29" font-family="IBM Plex Sans">C1</text></g>'
         '<g class="t2"><circle cx="1010" cy="200" r="30" fill="#FF8A3D"/><text x="1010" y="211" text-anchor="middle" font-size="28" font-weight="600" fill="#0B1B29" font-family="IBM Plex Sans">C2</text></g></svg>')
ti = A('The Independent Counter monitors')
ai = hx(aisle, tr_, A('Once both counters'), f'left:{L0}px;top:520px', 'fade')
t1_ = A('Counter 1 starts at point A')
T(f"tl.fromTo('#{ai} .p1',{{strokeDashoffset:920}},{{strokeDashoffset:0,duration:3.6,ease:'none'}},{r2(t1_)});")
T(f"tl.fromTo('#{ai} .t1',{{x:0}},{{x:920,duration:3.6,ease:'none'}},{r2(t1_)});")
t2_ = A('while Counter 2 starts at point B')
T(f"tl.fromTo('#{ai} .p2',{{strokeDashoffset:920}},{{strokeDashoffset:0,duration:3.6,ease:'none'}},{r2(t2_)});")
T(f"tl.fromTo('#{ai} .t2',{{x:0}},{{x:-920,duration:3.6,ease:'none'}},{r2(t2_)});")
oc = hx(chip(ico('arrow', 40, '#7FD3FF') + 'Opposite directions'), A('they work in opposite directions'), ti, f'left:{L0}px;top:300px', 'left')
out(f'#{oc}', ti - 0.4)
ir = hx(role('I', '', 120, '#FFB547'), ti, A('Once both counters'), f'left:{L0}px;top:280px', 'pop')
k1 = hx(tick('Monitors the process'), ti + 0.4, A('Once both counters'), f'left:{L0 + 170}px;top:290px', 'left')
k2 = hx(tick('Carries out checks'), A('carries out checks'), A('Once both counters'), f'left:{L0 + 170}px;top:370px', 'left')
outs([ai, ir, k1, k2], A('Once both counters') - 0.4)
to_ = A('Once both counters')
rows = [('6323', 'Can 330ml', '120+3', '120+3', False), ('6500', 'Tonic 200ml', '5+0', '6+0', True), ('6410', 'Sprite 330ml', '3+0', '3+0', False)]
hx('<div class="trow hd"><span class="p">Product</span><span class="c">C1</span><span class="c">C2</span><span class="c">Status</span></div>', to_, e, f'left:{L0}px;top:290px', 'fade')
tid = []
for n, (code, nm, a1, a2, diff) in enumerate(rows):
    i = hx(f'<div class="trow{" df" if diff else ""}"><span class="p"><b>{code}</b> {nm}</span><span class="c">{a1}</span><span class="c">{a2}</span><span class="c st"><i class="d">{"" if diff else "Equal"}</i><i class="dd">Different</i><i class="ff">6+0</i></span></div>', to_ + 0.2 + n * 0.2, e, f'left:{L0}px;top:{370 + n * 110}px', 'left')
    tid.append(i)
tdf = A('any items with different results')
T(f"tl.to('#{tid[1]} .trow',{{borderColor:'#FF8A3D',backgroundColor:'rgba(255,138,61,.16)',duration:0.3}},{r2(tdf)});")
T(f"tl.fromTo('#{tid[1]} .dd',{{opacity:0}},{{opacity:1,duration:0.3}},{r2(tdf)});")
trc = A('recounts those items together')
rc = hx(role('C1', '', 90) + '', trc, e, f'left:{L0}px;top:720px', 'pop')
rc2 = hx(role('C2', '', 90), trc + 0.15, e, f'left:{L0 + 110}px;top:720px', 'pop')
rc3 = hx(role('I', '', 90, '#FFB547'), trc + 0.3, e, f'left:{L0 + 220}px;top:720px', 'pop')
ta_ = A('agrees on the final quantity')
T(f"tl.to('#{tid[1]} .trow',{{borderColor:'#2BD17E',backgroundColor:'rgba(43,209,126,.14)',duration:0.3}},{r2(ta_)});")
T(f"tl.to('#{tid[1]} .dd',{{opacity:0,duration:0.2}},{r2(ta_)});")
T(f"tl.fromTo('#{tid[1]} .ff',{{opacity:0,scale:1.4}},{{opacity:1,scale:1,duration:0.4,ease:'back.out(2)'}},{r2(ta_)});")
ph.shot('05-independent-independent-1-live', to_)
ph.zoom(to_, 1.5, 390, 420, 1560, 330)
ph.ring([32, 493, 716, 132], tdf, 2.6, AMBER)
ph.zoom_out(ta_)
ph.build()

# ================= 04  COUNTERS =================
s, v0, e, A = scene('04-counters')
wipe(s)
heading('04', 'Counters 1 and 2', 'Count your area, on your own', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '08-login-counter-1-4-counting')
tf = A('Follow a clear')
b1 = [hx(role('C1', 'Counter 1', 140), v0 + 0.2, tf, f'left:{L0}px;top:290px', 'pop'),
      hx(role('C2', 'Counter 2', 140), v0 + 0.4, tf, f'left:{L0 + 220}px;top:290px', 'pop'),
      hx(tick('Count independently'), A('count the stock in your assigned area'), tf, f'left:{L0}px;top:560px', 'left'),
      hx(tick('Enter your results in the app'), A('enter your results'), tf, f'left:{L0}px;top:650px', 'left')]
ph.zoom(A('enter your results') - 0.3, 1.5, 390, 1100, 1560, 450)
ph.ring(BOX['08-login-counter-1-4-counting']['search'], A('enter your results'), 2.4)
outs(b1, tf - 0.4)
route = ('<svg viewBox="0 0 1000 420" width="1000" height="420">'
         + ''.join(f'<rect x="60" y="{20 + r * 140}" width="880" height="70" rx="10" fill="rgba(255,255,255,.12)" stroke="rgba(255,255,255,.3)" stroke-width="2"/>'
                   + ''.join(f'<rect x="{78 + k * 86}" y="{32 + r * 140}" width="70" height="46" rx="6" fill="#C9925A"/>' for k in range(10)) for r in range(3)) +
         '<path class="rt" d="M 40 110 L 960 110 Q 990 110 990 140 L 990 220 Q 990 250 960 250 L 40 250 Q 10 250 10 280 L 10 360 Q 10 390 40 390 L 960 390" fill="none" stroke="#FFB547" stroke-width="7" stroke-linecap="round" stroke-dasharray="3200" stroke-dashoffset="3200"/>'
         '<circle class="dot" cx="40" cy="110" r="16" fill="#FFB547"/></svg>')
tc_ = A('Count every item')
ro = hx(route, tf, tc_, f'left:{L0}px;top:280px', 'fade')
T(f"tl.to('#{ro} .rt',{{strokeDashoffset:0,duration:{r2(tc_ - tf - 1.0)},ease:'none'}},{r2(tf + 0.3)});")
rl = hx(chip(ico('arrow', 40, '#FFB547') + 'One route, left to right: nothing missed', cls='hot'), A('so that no items are missed') - 0.3, tc_, f'left:{L0}px;top:730px', 'pop')
outs([ro, rl], tc_ - 0.4)
td_ = A('Depending on the product')
ch = []
for n, (txt, ph_) in enumerate([('Has a brand code in the system', 'that has a brand code'), ('Active brand', 'whether that brand is active'),
                                ('Inactive brand', 'or inactive'), ('Any quantity', 'regardless of the quantity')]):
    ch.append(hx(tick(txt), A(ph_), td_, f'left:{L0}px;top:{300 + n * 95}px', 'left'))
ph.shot('10-search-counter-1-2-name', tc_)
ph.zoom(tc_, 1.4, 390, 1000, 1560, 460)
ph.ring(BOX['10-search-counter-1-2-name']['inactive'], A('or inactive'), 2.6, CYAN)
outs(ch, td_ - 0.4)
tu = A('If you are unsure')
ph.shot('09-bpu-counter-1-1-form', td_)
ph.zoom(td_, 1.6, 390, 1183, 1560, 460)
for n, k in enumerate(['pallets', 'cases', 'units']):
    ph.ring(BOX['11-enter-counter-1-1-filled'][k], A('pallets, cases') + n * 0.5, 2.6 - n * 0.5)
pcu = []
for n, (nm, art) in enumerate([('Pallets', mini_pallet()), ('Cases', mini_case()), ('Units', mini_can())]):
    pcu.append(hx(f'<div class="chip" style="width:360px;height:120px">{art}<span>{nm}</span></div>', A('pallets, cases') + n * 0.5, tu, f'left:{L0}px;top:{300 + n * 140}px', 'left'))
outs(pcu, tu - 0.4)
tk = A('No calculator will be provided')
ask = [hx(chip(ico('help', 44, '#FFB547') + 'Unsure? Ask', cls='hot'), tu, A('Please avoid'), f'left:{L0}px;top:300px', 'pop'),
       hx(role('I', 'Independent<br>Counter', 120, '#FFB547'), A('ask your Independent Counter'), A('Please avoid'), f'left:{L0 + 20}px;top:420px', 'pop'),
       hx(role('A', 'Administrator', 120, '#7FD3FF'), A('or an Administrator'), A('Please avoid'), f'left:{L0 + 300}px;top:420px', 'pop')]
outs(ask, A('Please avoid') - 0.4)
ta_ = A('Please avoid')
talk = [hx(f'<div class="chip">{ico("chat", 48, "#7FD3FF")}<span>C1</span></div>', ta_, tk, f'left:{L0}px;top:330px', 'pop'),
        hx(f'<div class="chip">{ico("chat", 48, "#FF8A3D")}<span>C2</span></div>', ta_ + 0.2, tk, f'left:{L0 + 420}px;top:330px', 'pop'),
        hx(ico('ban', 120, '#FF5A5F', 2.4), ta_ + 0.6, tk, f'left:{L0 + 250}px;top:310px', 'pop'),
        hx(chip("Don't discuss your count", cls='bad'), ta_ + 0.8, tk, f'left:{L0}px;top:500px', 'pop')]
outs(talk, tk - 0.4)
calc = hx('<div class="calc mob"><div class="disp"><span id="calcn">0</span></div><div class="keys">' + ''.join(f'<i class="{"o" if k % 4 == 3 else ""}"></i>' for k in range(16)) + '</div></div>',
          tk, e, f'left:{L0 + 20}px;top:290px', 'pop')
nc = hx(chip(ico('phone', 40, '#FFB547') + 'Use your own phone calculator', cls='hot'), tk + 0.4, e, f'left:{L0}px;top:770px', 'pop')
T(f"tl.fromTo('#{calc} .calc',{{rotation:-6}},{{rotation:0,duration:1,ease:'elastic.out(1,0.5)'}},{r2(tk)});")
tcl = A('cases per layer')
fl = [hx('<div class="formula">9 <span class="sub">cases per layer</span></div>', tcl, e, f'left:{L0 + 400}px;top:320px', 'left'),
      hx('<div class="formula"><span class="op">&times;</span>13 <span class="sub">layers</span></div>', tcl + 0.8, e, f'left:{L0 + 400}px;top:420px', 'left'),
      hx('<div class="formula" style="color:#FFB547"><span class="op">=</span>117 <span class="sub">cases per pallet</span></div>', A('cases per pallet'), e, f'left:{L0 + 400}px;top:520px', 'left')]
T(f"tl.call(()=>{{document.querySelector('#calcn').textContent='9'}},null,{r2(tcl)});")
T(f"tl.call(()=>{{document.querySelector('#calcn').textContent='13'}},null,{r2(tcl + 0.8)});")
counter('#calcn', A('cases per pallet'), 13, 117, 0.8)
ph.zoom(A('cases per pallet') - 0.2, 1.6, 390, 1000, 1560, 450)
ph.ring([60, 978, 250, 48], A('cases per pallet'), 2.4)
ph.build()

# ================= 05  INDEPENDENT =================
s, v0, e, A = scene('05-independent')
wipe(s)
heading('05', 'Independent Counter', 'Oversee and support the team', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '05-independent-independent-1-live')
tw_ = A('When Counters 1 and 2 finish')
b = [hx(role('I', 'Independent', 150, '#FFB547'), v0 + 0.2, tw_, f'left:{L0}px;top:290px', 'pop'),
     hx(chip('Active role', cls='hot'), A('This is an active role'), tw_, f'left:{L0}px;top:560px', 'pop')]
for n, (txt, ph_) in enumerate([('Observe the count', 'observe how the count'), ('Answer questions', 'answer questions'), ('Do your own checks', 'perform your own checks')]):
    b.append(hx(tick(txt), A(ph_), tw_, f'left:{L0 + 300}px;top:{300 + n * 95}px', 'left'))
ph.zoom(A('observe how the count'), 1.35, 390, 600, 1560, 400)
ph.ring([32, 730, 716, 310], A('perform your own checks'), 2.6)
outs(b, tw_ - 0.4)
sts = []
for n, (txt, ph_) in enumerate([('Review completion requests', 'you review their completion'), ('Lead the reconciliation', 'You also lead'),
                                ('Enter the agreed quantities', 'enter the agreed final'), ('Submit to an Administrator', "submit the team's")]):
    i = hx(step(n + 1, txt, 760), A(ph_), e, f'left:{L0}px;top:{290 + n * 125}px', 'left')
    sts.append((i, A(ph_)))
for k, (i, t) in enumerate(sts):
    lit(f'#{i}', t)
    if k + 1 < len(sts): unlit(f'#{i}', sts[k + 1][1])
ra = A('accept or reject them')
ph.shot('19-review-independent-1-request', A('you review their completion') - 0.2)
ph.zoom(A('you review their completion') - 0.2, 1.5, 390, 290, 1560, 330)
ph.ring(BOX['19-review-independent-1-request']['reject'], ra, 1.6, RED)
ph.ring(BOX['19-review-independent-1-request']['accept'], ra + 0.5, 1.6, GREEN)
ph.shot('20-reconcile-independent-1-comparison', A('You also lead'))
ph.zoom(A('You also lead'), 1.4, 390, 480, 1560, 380)
ph.ring(BOX['20-reconcile-independent-1-comparison']['row'], A('You also lead') + 0.3, 2.0)
ph.shot('20-reconcile-independent-2-form', A('enter the agreed final'))
ph.zoom(A('enter the agreed final'), 1.6, 390, 760, 1560, 400)
ph.ring(BOX['20-reconcile-independent-2-form']['cases'], A('enter the agreed final') + 0.3, 1.8)
ph.shot('21-submit-independent-1-submit', A("submit the team's"))
ph.zoom(A("submit the team's"), 1.5, 390, 1400, 1560, 500)
ph.ring(BOX['21-submit-independent-1-submit']['hold'], A("submit the team's") + 0.3, 2.2)
ph.build()

# ================= 06  ADMINS =================
s, v0, e, A = scene('06-admins')
wipe(s)
heading('06', 'Administrators', 'Run the whole stock count', s, e)
lp = Laptop(820, 250, v0 + 0.2, e, '06-admins-admin-live-count')
taf = A('After the count')
s1 = []
for n, (txt, ph_) in enumerate([('Authorise the start', 'authorise the start'), ('Support the teams', 'support teams'), ('Review submitted counts', "review each team's")]):
    s1.append((hx(step(n + 1, txt, 620), A(ph_), taf, f'left:{L0}px;top:{300 + n * 125}px', 'left'), A(ph_)))
for k, (i, t) in enumerate(s1):
    lit(f'#{i}', t)
    if k + 1 < len(s1): unlit(f'#{i}', s1[k + 1][1])
outs([i for i, _ in s1], taf - 0.4)
lp.zoom(A('support teams'), 1.25, 720, 330, 1330, 480)
lp.ring([376, 298, 690, 92], A('support teams') + 0.3, 2.2)
lp.shot('21-submit-admin-admin-review', A("review each team's") - 0.2)
lp.zoom(A("review each team's") - 0.2, 1.2, 400, 470, 1330, 560)
lp.ring([96, 400, 1728, 134], A("review each team's") + 0.2, 2.2)
lp.zoom_out(taf)
s2 = []
for n, (txt, icn, ph_) in enumerate([('Analyse the results', 'chart', 'analyse the results'), ('Notes and corrections', 'pen', 'make the necessary notes'),
                                     ('Final figures for upload', 'upload', 'prepare the final stock figures')]):
    s2.append((hx(f'<div class="step" style="width:620px"><span class="no">{n+1}</span>{ico(icn, 40, "#FFB547")}<span>{txt}</span></div>', A(ph_), e, f'left:{L0}px;top:{300 + n * 125}px', 'left'), A(ph_)))
for k, (i, t) in enumerate(s2):
    lit(f'#{i}', t)
    if k + 1 < len(s2): unlit(f'#{i}', s2[k + 1][1])
lp.shot('24-close-admin-2-audit', A('prepare the final stock figures') - 0.3)
lp.ring([1547, 303, 162, 66], A('prepare the final stock figures'), 2.4)
lp.ring([1722, 304, 152, 66], A('prepare the final stock figures') + 0.4, 2.2, GREEN)
lp.build()

# ================= 07  NEED =================
s, v0, e, A = scene('07-need')
wipe(s)
heading('07', 'Before the count', 'What you need', s, e)
tb = A('Before the count')
ph = Phone(PH_X, PH_Y, v0 + 0.2, tb - 0.1, '08-login-counter-1-1-login-empty')
def iso_phone(u=120):
    # standing phone: body slab, screen inset on its big face (the y = d face), a few app lines on it
    d = 0.1
    f = lambda a, b, c: P(a, b, c, u, 0, 0)
    face = lambda x0, z0, x1, z1: pts([f(x0, d, z0), f(x1, d, z0), f(x1, d, z1), f(x0, d, z1)])
    g = cube(0, 0, 0, 1.0, d, 2.0, u, 0, 0, ('#3A4B5C', '#22313F', '#16222D'), 'rgba(0,0,0,.5)')
    g += f'<polygon points="{face(0.07, 0.14, 0.93, 1.9)}" fill="#0E2233"/>'
    g += f'<polygon points="{face(0.07, 1.62, 0.93, 1.9)}" fill="#2D5A7B"/>'
    for k, (z, w_) in enumerate(((1.42, 0.8), (1.26, 0.6), (1.06, 0.8), (0.9, 0.5))):
        g += f'<polygon points="{face(0.14, z, 0.14 + w_ * 0.72, z + 0.09)}" fill="{"#FFB547" if k == 2 else "rgba(255,255,255,.55)"}"/>'
    g += f'<polygon points="{face(0.14, 0.32, 0.86, 0.5)}" fill="#2BD17E"/>'
    return svg_wrap(g)
w1 = hx(f'<div style="display:flex;align-items:flex-start;gap:0">{iso_phone(150)}<div class="wf" style="margin-top:-30px;margin-left:-10px">{ico("wifi", 110, "#2BD17E", 2.2)}</div></div>',
        v0 + 0.1, tb, f'left:{L0}px;top:300px', 'pop')
T(f"tl.fromTo('#{w1} .wf',{{opacity:0.25}},{{opacity:1,duration:0.6,repeat:5,yoyo:true}},{r2(v0 + 0.6)});")
w2 = hx(chip('Mobile phone + internet', cls='good'), A('a mobile phone with internet'), tb, f'left:{L0 + 300}px;top:340px', 'left')
w3 = hx(chip(ico('wifi', 40, '#FFB547') + 'No internet? BDS provides it', cls='hot'), A('If you do not have internet'), tb, f'left:{L0 + 300}px;top:460px', 'pop')
w4 = hx(chip(ico('phone', 40, '#FFB547') + 'or a suitable device', cls='hot'), A('or a suitable device'), tb, f'left:{L0 + 300}px;top:580px', 'pop')
outs([w1, w2, w3, w4], tb - 0.4)
CARD7 = ('<div class="card7"><div class="hd">COUNT STOCK &middot; LOGIN CARD</div>'
         '<div class="qr"><span class="hl"></span><img src="assets/qr-demo.svg" alt=""></div><div class="fs">'
         '<div class="f nmf"><small>Name</small><b style="font-family:IBM Plex Sans;font-weight:600">Sam Carter</b></div>'
         '<div class="f tp"><span class="hl"></span><small>Team PIN</small><b>8121</b></div>'
         '<div class="f pp"><span class="hl"></span><small>Personal PIN</small><b>&#8226;&#8226;&#8226;&#8226;</b></div></div></div>')
cd = hx(CARD7, tb, e, 'left:1100px;top:300px', 'left')
T(f"tl.fromTo('#{cd} .card7',{{rotation:5,y:40}},{{rotation:0,y:0,duration:1,ease:'power3.out'}},{r2(tb)});")
for k, (cl, ph_, nx) in enumerate([('.qr', 'a QR code', 'a Team PIN'), ('.tp', 'a Team PIN', 'a Personal PIN'), ('.pp', 'a Personal PIN', 'Keep your Personal PIN')]):
    T(f"tl.fromTo('#{cd} {cl} .hl',{{opacity:0}},{{opacity:1,duration:0.3}},{r2(A(ph_))});")
    T(f"tl.to('#{cd} {cl} .hl',{{opacity:0,duration:0.3}},{r2(A(nx) if k < 2 else A('You will need it'))});")
hx(chip(ico('lock', 42, '#2BD17E') + 'Keep your Personal PIN secure', cls='good'), A('Keep your Personal PIN'), e, f'left:{L0}px;top:300px', 'left')
hx(chip(ico('ban', 42, '#FF5A5F') + 'Never share it', cls='bad'), A('do not share it'), e, f'left:{L0}px;top:420px', 'pop')
hx(step(1, 'Exclude a count', 600, fs=32), A('including excluding a count'), e, f'left:{L0}px;top:580px', 'left')
hx(step(2, 'Sign at the end', 600, fs=32), A('signing at the end'), e, f'left:{L0}px;top:690px', 'left')
ph.zoom(v0 + 1.2, 1.3, 390, 450, 1560, 380)
ph.build()

# ================= 08  LOGIN =================
s, v0, e, A = scene('08-login')
wipe(s)
heading('08', 'Log in', 'Scan, Team PIN, Personal PIN', s, e)
LG = BOX['08-login-counter-1-1-login-empty']
ph = Phone(PH_X, PH_Y, v0 + 0.2, e, '08-login-counter-1-1-login-empty')
tr_ = A('Once you have logged in')
cd = hx(CARD7, v0, tr_, f'left:{L0}px;top:290px', 'left')
tq = A('scan the QR code')
T(f"tl.to('#{cd} .qr .hl',{{opacity:1,duration:0.3}},{r2(tq)});")
T(f"tl.to('#{cd} .qr .hl',{{opacity:0,duration:0.3}},{r2(A('Enter your Team PIN'))});")
sb = hx('<div style="width:240px;height:10px;border-radius:5px;background:#FFB547;box-shadow:0 0 22px #FFB547"></div>', tq, tq + 2.0, f'left:{L0 + 34}px;top:370px', None, cls='fx')
T(f"tl.fromTo('#{sb}',{{y:0,opacity:1}},{{y:210,duration:0.9,ease:'sine.inOut',repeat:1,yoyo:true}},{r2(tq)});")
tt = A('Enter your Team PIN')
T(f"tl.to('#{cd} .tp .hl',{{opacity:1,duration:0.3}},{r2(tt)});")
T(f"tl.to('#{cd} .tp .hl',{{opacity:0,duration:0.3}},{r2(A('followed by your Personal PIN'))});")
tpp = A('followed by your Personal PIN')
T(f"tl.to('#{cd} .pp .hl',{{opacity:1,duration:0.3}},{r2(tpp)});")
T(f"tl.to('#{cd} .pp .hl',{{opacity:0,duration:0.3}},{r2(A('press Log In'))});")
ph.zoom(tt - 0.4, 1.45, 390, 470, 1560, 380)
ph.tap(tt + 0.3, LG['teamPin'])
ph.type_in(LG['teamPin'], '8121', tt + 0.45, A('press Log In') + 0.6, per=0.14)
ph.tap(tpp + 0.3, LG['userPin'])
ph.type_in(LG['userPin'], '\u2022\u2022\u2022\u2022', tpp + 0.45, A('press Log In') + 0.6, per=0.14, cls='pinf')
tl_ = A('press Log In') + 0.3
ph.shot('08-login-counter-1-2-login-filled', tl_ - 0.2)
ph.tap(tl_, BOX['08-login-counter-1-2-login-filled']['login'])
ph.shot('08-login-counter-1-3-waiting', tl_ + 0.5)
ph.zoom_out(tl_ + 0.5)
ph.hand_out(tl_ + 0.7)
k1 = hx(chip(ico('users', 40, '#FFB547') + 'Team PIN = your team', cls='hot'), A('The Team PIN connects'), tr_, f'left:{L0 + 680}px;top:330px', 'left')
k2 = hx(chip(ico('shield', 40, '#2BD17E') + 'Personal PIN = you', cls='good'), A('Your Personal PIN identifies'), tr_, f'left:{L0 + 680}px;top:460px', 'left')
outs([cd, k1, k2], tr_ - 0.4)
ph.shot('08-login-counter-1-4-counting', A('you will see the screen'))
for n, (l, nm, c) in enumerate([('C1', 'Counter 1 or 2', 'rgba(255,255,255,.25)'), ('I', 'Independent', '#FFB547'), ('A', 'Administrator', '#7FD3FF')]):
    hx(role(l, nm, 140, c), A('you will see the screen') + n * 0.25, e, f'left:{L0 + 20 + n * 330}px;top:330px', 'pop')
ph.build()
# ================= 09  BPU =================
s, v0, e, A = scene('09-bpu')
wipe(s)
heading('09', 'Product information', 'Read the label: case units = BPU', s, e)

# the warehouse's own label (Yuri, 21/12): brand code, case units, BIN, product name; each field lit as it is named
ARROW = '<svg viewBox="0 0 60 64" width="70" height="74"><path d="M30 2 L58 32 L42 32 L42 62 L18 62 L18 32 L2 32 Z" fill="#000"/></svg>'
lab = hx('<div class="wl"><div class="top">'
         '<div class="f bc"><span class="hl"></span><small>BRAND CODE</small><b>6323</b></div>'
         '<div class="f cu"><span class="hl"></span><small>CASE UNITS</small><b>24</b></div>'
         f'<div class="arr">{ARROW}</div></div>'
         '<div class="f bin"><span class="hl"></span><b>46 A02</b></div>'
         '<div class="f nm"><span class="hl"></span><b>Coca-Cola Can Tall 330ml</b></div></div>',
         v0 + 0.1, A("Let's use") - 0.1, 'left:140px;top:270px', 'left')
T(f"tl.fromTo('#{lab} .wl',{{rotation:-4}},{{rotation:0,duration:0.9,ease:'power3.out'}},{r2(v0 + 0.1)});")
FIELDS = [('.bc', 'the brand code'), ('.cu', 'the case units'), ('.bin', 'the location'), ('.nm', 'the product name')]
for n, (cl, ph_) in enumerate(FIELDS):
    T(f"tl.fromTo('#{lab} {cl} .hl',{{opacity:0,scale:0.9}},{{opacity:1,scale:1,duration:0.3,ease:'back.out(2)'}},{r2(A(ph_))});")
    T(f"tl.to('#{lab} {cl} .hl',{{opacity:0,duration:0.3}},{r2(A(FIELDS[n + 1][1]) if n < 3 else A('Case units is the BPU'))});")
T(f"tl.to('#{lab}',{{x:1000,y:80,scale:0.86,duration:0.9,ease:'power3.inOut'}},{r2(A('Case units is the BPU'))});")
T(f"tl.to('#{lab} .cu .hl',{{opacity:1,duration:0.3}},{r2(A('Case units is the BPU') + 0.3)});")
T(f"tl.to('#{lab}',{{opacity:0,y:'-=40',scale:0.8,duration:0.5,ease:'power2.in'}},{r2(A("Let's use") - 1.1)});")

# B P U -> Brand Purchase Unit
tb = A('which stands for')
kin = hx('<div class="kin"><div><span class="l">B</span><span class="rest">rand</span></div><div><span class="l">P</span><span class="rest">urchase</span></div>'
         '<div><span class="l">U</span><span class="rest">nit</span></div></div><div class="sub" style="margin-top:22px">CASE UNITS on the label: units in one case</div>',
         tb, A("Let's use"), 'left:140px;top:280px', None)
T(f"tl.fromTo('#{kin} .l',{{opacity:0,y:60}},{{opacity:1,y:0,duration:0.45,ease:'back.out(2)',stagger:0.12}},{r2(tb)});")
T(f"tl.fromTo('#{kin} .rest',{{clipPath:'inset(0% 100% 0% 0%)'}},{{clipPath:'inset(0% 0% 0% 0%)',duration:0.55,ease:'power3.out',stagger:0.32}},{r2(A('Brand Purchase Unit'))});")
fade_in(f'#{kin} .sub', A('It tells you'))
out(f'#{kin}', A("Let's use") - 0.4)

# phone with the real form
ph = Phone(PH_X, PH_Y, A("Let's use") - 0.4, e, '09-bpu-counter-1-1-form')
INFO = [60, 978, 250, 48]

# one can, its code
tcan = A('Coca-Cola Can Tall')
can1 = hx(hero_can(150, 250), tcan - 0.6, A('which means there are 24 cans') - 0.2, 'left:190px;top:300px', 'pop')
T(f"tl.fromTo('#{can1}',{{rotation:-8}},{{rotation:0,duration:1.2,ease:'elastic.out(1,0.5)'}},{r2(tcan - 0.6)});")
c1 = hx(chip('<span class="mono" style="color:#FFB547">6323</span>&nbsp; Coca-Cola Can Tall 330ml'), tcan, A('which means there are 24 cans') - 0.2, 'left:440px;top:330px', 'left')
c2 = hx(chip('1 can <span class="op" style="opacity:.6">=</span> 1 unit', cls='hot'), A('Its case units'), A('which means there are 24 cans') - 0.2, 'left:440px;top:450px', 'left')
for i in (can1, c1, c2): out(f'#{i}', A('which means there are 24 cans') - 0.6)
ph.zoom(A('Its case units') - 0.5, 1.5, 390, 1000, 1560, 420)
ph.ring(INFO, A('Its case units'), 3.0)

# 24 cans fill a case, the case closes
tc = A('which means there are 24 cans')
u, ox, oy = 44, 200, 140
floor = cube(0, 0, 0, 6, 4, 0.08, u, ox, oy, ('#B9824A', '#9A6A3A', '#86592F'))
cans = ''.join(f'<g class="cn">{can_iso(i + 0.5, j + 0.5, 0.46, 2.2, u, ox, oy)}</g>' for i, j in sorted(((i, j) for i in range(6) for j in range(4)), key=lambda p: p[0] + p[1]))
f_ = lambda a, b, c: P(a, b, c, u, ox, oy)
walls = (f'<polygon points="{pts([f_(0,4,0),f_(6,4,0),f_(6,4,2.4),f_(0,4,2.4)])}" fill="{CARD[1]}" stroke="rgba(50,25,0,.35)"/>'
         f'<polygon points="{pts([f_(6,0,0),f_(6,4,0),f_(6,4,2.4),f_(6,0,2.4)])}" fill="{CARD[2]}" stroke="rgba(50,25,0,.35)"/>')
lid = (f'<polygon points="{pts([f_(0,0,2.4),f_(6,0,2.4),f_(6,4,2.4),f_(0,4,2.4)])}" fill="{CARD[0]}" stroke="rgba(50,25,0,.35)"/>'
       f'<line x1="{f_(0,2,2.4)[0]:.1f}" y1="{f_(0,2,2.4)[1]:.1f}" x2="{f_(6,2,2.4)[0]:.1f}" y2="{f_(6,2,2.4)[1]:.1f}" stroke="#F3D7A8" stroke-width="7"/>')
case_ = hx(svg_wrap(floor + cans + f'<g class="wl">{walls}</g><g class="lid">{lid}</g>', 470, 400), tc - 0.2, A('A full pallet') - 0.2, 'left:150px;top:300px', None)
T(f"tl.fromTo('#{case_} .cn',{{opacity:0,y:-90}},{{opacity:1,y:0,duration:0.3,ease:'power2.in',stagger:0.055}},{r2(tc - 0.2)});")
T(f"tl.fromTo('#{case_} .wl',{{opacity:0,y:70}},{{opacity:1,y:0,duration:0.45,ease:'power3.out'}},{r2(tc + 1.4)});")
T(f"tl.fromTo('#{case_} .lid',{{opacity:0,y:-70}},{{opacity:1,y:0,duration:0.4,ease:'bounce.out'}},{r2(tc + 1.8)});")
cc = hx(chip('<span class="n" id="n24">0</span> cans'), tc - 0.2, A('A full pallet') - 0.2, 'left:700px;top:360px', 'left')
counter('#n24', tc - 0.1, 0, 24, 1.4)
cc2 = hx(chip('= 1 case', cls='hot'), tc + 2.0, A('A full pallet') - 0.2, 'left:700px;top:480px', 'pop')
for i in (case_, cc, cc2): out(f'#{i}', A('A full pallet') - 0.55)

# 117 cases stack on a pallet
tp = A('A full pallet')
u, ox, oy = 50, 165, 375
stack = pallet_svg(u, ox, oy)
for L in range(13):
    for i, j in sorted(((i, j) for i in range(3) for j in range(3)), key=lambda p: p[0] + p[1]):
        stack += f'<g class="cs">{case_box(i * 1.5, j, 0.34 + L * 0.5, 1.5, 1, 0.5, u, ox, oy)}</g>'
pal = hx(svg_wrap(stack, 380, 560), tp, e, 'left:170px;top:300px', 'fade')
T(f"tl.fromTo('#{pal} .cs',{{opacity:0,y:-60}},{{opacity:1,y:0,duration:0.22,ease:'power2.in',stagger:0.026}},{r2(tp + 0.4)});")
cnt = hx('<div class="big mono"><span id="n117">0</span></div><div class="sub">cases on one pallet</div>', tp + 0.2, e, 'left:640px;top:330px', 'left')
counter('#n117', tp + 0.4, 0, 117, 117 * 0.026 + 0.2)

# 117 cases -> 1 pallet, on the phone too
ti = A('Instead of entering')
f1 = hx('<div class="formula"><span class="strike">117 cases</span> <span class="op">&#8594;</span> <span class="to" style="color:#FFB547">1 pallet</span></div>', ti, e, 'left:640px;top:610px', 'left')
T(f"tl.fromTo('#{f1} .to',{{opacity:0,x:-20}},{{opacity:1,x:0,duration:0.4}},{r2(A('you can enter one pallet'))});")
T(f"tl.fromTo('#{f1} .strike',{{'--s':0}},{{'--s':1,duration:0.4,ease:'power2.out'}},{r2(A('you can enter one pallet') - 0.2)});")
ph.zoom(ti, 1.65, 390, 1183, 1560, 500)
tt = A('you can enter one pallet') + 0.3
ph.tap(tt, BOX['09-bpu-counter-1-1-form']['pallets'])
ph.type_in(BOX['09-bpu-counter-1-1-form']['pallets'], '1', tt + 0.15, tt + 1.45)
ph.shot('09-bpu-counter-1-2-one-pallet', tt + 1.2)
ta = A('The app knows')
ph.zoom(ta, 1.65, 390, 1050, 1560, 430)
ph.ring(INFO, A('one pallet counts as'), 2.6)
f2 = hx('<div class="formula">1 pallet <span class="op">=</span> <span style="color:#FFB547">117 cases</span></div>', A('one pallet counts as'), e, 'left:640px;top:700px', 'pop')
tz = A('Always check')
ph.zoom_out(tz - 0.2)
ph.hand_out(tz - 0.2)
ph.ring(INFO, A('product information'), 1.8)
for n, k in enumerate(['pallets', 'cases', 'units']):
    ph.ring(BOX['11-enter-counter-1-1-filled'][k], A('counting fields') + n * 0.3, 2.2 - n * 0.3)
ph.build()

# ================= 10  SEARCH =================
s, v0, e, A = scene('10-search')
wipe(s)
heading('10', 'Search', 'Find the right product', s, e)
ph = Phone(PH_X, PH_Y, s + 0.4, e, '08-login-counter-1-4-counting')
S0 = BOX['08-login-counter-1-4-counting']['search']
tsb = A('use the search bar')
ph.zoom(tsb - 0.3, 1.5, 390, 1150, 1560, 420)
ph.tap(tsb + 0.2, S0)
tr_ = A('The results can include')
modes = [('123', 'Brand code', '6323', 'by brand code', S0, '10-search-counter-1-1-code'),
         ('Aa', 'Name, all or part', 'coca', 'by all or part', BOX['10-search-counter-1-1-code']['search'], '10-search-counter-1-2-name'),
         ('BIN', 'Location', '46A', 'or by location', BOX['10-search-counter-1-2-name']['search'], '10-search-counter-1-3-bin')]
ms = []
for n, (no, txt, q, ph_, sb_, shot_) in enumerate(modes):
    t = A(ph_)
    i = hx(f'<div class="step" style="width:900px"><span class="no" style="width:84px">{no}</span><span>{txt}</span>'
           f'<span class="mono" style="margin-left:auto;color:#FFB547">{q}</span></div>', t, tr_, f'left:{L0}px;top:{290 + n * 125}px', 'left')
    ms.append(i)
    lit(f'#{i}', t)
    nxt = A(modes[n + 1][3]) if n < 2 else tr_
    unlit(f'#{i}', nxt - 0.2)
    if n:
        ph.zoom(t - 0.35, 1.5, 390, sb_[1] + 48, 1560, 420, d=0.5)
        ph.tap(t, sb_, lead=0.4)
    ph.type_in(sb_, q, t + 0.15, nxt - 0.25, per=0.13, cls='srch')
    ph.shot(shot_, nxt - 0.4)
outs(ms, tr_ - 0.4)
tb = A('Before selecting')
ph.shot('10-search-counter-1-2-name', tr_)
ph.zoom(tr_, 1.35, 390, 960, 1560, 430)
ph.ring([32, 780, 716, 300], A('both active'), 2.0, GREEN)
ph.ring(BOX['10-search-counter-1-2-name']['inactive'], A('and inactive products'), 2.2, CYAN)
ph.hand_out(tr_)
ac = [hx(chip('&#10003;&nbsp; Active', cls='good'), A('both active'), tb, f'left:{L0}px;top:330px', 'pop'),
      hx(chip('Inactive'), A('and inactive products'), tb, f'left:{L0 + 330}px;top:330px', 'pop')]
outs(ac, tb - 0.4)
ph.shot('10-search-counter-1-1-code', tb)
ph.zoom(tb, 1.6, 390, 1245, 1560, 450)
ph.ring(BOX['10-search-counter-1-1-code']['result'], A('check the brand code'), 3.6, GREEN)
pc = hx(chip('<span class="mono" style="color:#FFB547">6323</span>&nbsp;&middot;&nbsp;<span class="mono">BIN 46A02</span>'), tb, e, f'left:{L0}px;top:300px', 'left')
for n, (txt, ph_) in enumerate([('Brand code', 'check the brand code'), ('Product name', 'product name and'), ('Other details shown', 'any other details')]):
    hx(tick(txt), A(ph_), e, f'left:{L0}px;top:{440 + n * 95}px', 'left')
hx(chip(ico('check', 40, '#2BD17E', 3) + 'The correct product', cls='good'), A('found the correct product'), e, f'left:{L0}px;top:740px', 'pop')
ph.build()

# (scene 11 follows)
# ================= 11  ENTER =================
s, v0, e, A = scene('11-enter')
wipe(s)
heading('11', 'Entering a count', 'Type exactly what you counted', s, e)
F = BOX['11-enter-counter-1-1-filled']
ph = Phone(PH_X, PH_Y, s + 0.4, e, '09-bpu-counter-1-1-form')
ph.ring([32, 838, 716, 215], A('selected the correct product'), 2.2)
sel = hx(f'<div style="display:flex;align-items:center;gap:34px">{hero_can(120, 200)}<div>' + chip('<span class="mono" style="color:#FFB547">6323</span>&nbsp; Coca-Cola Can Tall 330ml') +
         '<div style="margin-top:18px">' + tick('Correct product selected') + '</div></div></div>', v0 + 0.1, A('Depending on the product') + 0.1, 'left:150px;top:300px', 'left')
out(f'#{sel}', A('Depending on the product') - 0.3)
ph.hand_to(A('enter the quantity'), 720, 1330)
ph.zoom(A('Depending on the product') - 0.2, 1.65, 390, 1183, 1560, 470)
rows = [('Pallets', mini_pallet(), 'pallets', 'pallets, cases'), ('Cases', mini_case(), 'cases', 'cases and units'), ('Units', mini_can(), 'units', 'units fields')]
vals = [('1', 'one full pallet'), ('2', 'two additional cases'), ('3', 'three loose units')]
tz = A('If a product is not found')
for n, ((name, icon, key, ph_), (val, ph2)) in enumerate(zip(rows, vals)):
    top = 255 + n * 135
    t = A(ph_)
    ph.ring(F[key], t, 1.6)
    r = hx(f'<div class="chip" style="width:400px;height:120px">{icon}<span>{name}</span></div>', t, tz, f'left:140px;top:{top}px', 'left')
    T(f"tl.to('#{r} .chip',{{scale:1.05,borderColor:'#FFB547',duration:0.2,yoyo:true,repeat:1}},{r2(A('more than one field') + n * 0.18)});")
    tv = A(ph2)
    T(f"tl.to('#{r} .chip',{{borderColor:'#FFB547',backgroundColor:'rgba(255,181,71,.12)',duration:0.3}},{r2(tv)});")
    vid = hx(f'<div class="big mono" style="font-size:84px;color:#FFB547">{val}</div>', tv + 0.2, tz, f'left:580px;top:{top + 14}px', 'pop')
    out(f'#{vid}', tz - 0.3)
    ph.tap(tv + 0.2, F[key])
    ph.type_in(F[key], val, tv + 0.35, A('enter each quantity') + 0.6)
    for i in (r,): out(f'#{i}', tz - 0.3)
ph.shot('11-enter-counter-1-1-filled', A('enter each quantity') + 0.4)
tot = hx('<div class="formula"><span class="op">=</span> 119 cases <span class="op">+</span> 3 units</div><div class="sub">1 pallet = 117 cases, plus 2 cases</div>',
         A('enter each quantity'), tz, 'left:140px;top:675px', 'left')
out(f'#{tot}', tz - 0.3)

# zero: product not in its location
u, ox, oy = 40, 100, 330
rack = ''
for x_, y_ in ((0, 0), (5, 0), (0, 2.2), (5, 2.2)):
    if (x_, y_) == (5, 2.2): continue
    rack += cube(x_, y_, 0, 0.2, 0.2, 6.2, u, ox, oy, STEEL)
for z_ in (0.3, 2.3, 4.3):
    rack += cube(0, 0, z_, 5.2, 2.4, 0.15, u, ox, oy, ('#E06C3B', '#B9542C', '#9C4523'))
    if z_ != 2.3:
        rack += case_box(0.4, 0.3, z_ + 0.15, 2.0, 1.6, 1.3, u, ox, oy) + case_box(2.7, 0.3, z_ + 0.15, 2.0, 1.6, 1.3, u, ox, oy)
g = lambda a, b, c: P(a, b, c, u, ox, oy)
slot = pts([g(0.4, 0.3, 2.45), g(4.7, 0.3, 2.45), g(4.7, 1.9, 2.45), g(0.4, 1.9, 2.45)])
rack += f'<polygon class="slot" points="{slot}" fill="rgba(255,181,71,.18)" stroke="#FFB547" stroke-width="3" stroke-dasharray="10 8"/>'
rack += cube(5, 2.2, 0, 0.2, 0.2, 6.2, u, ox, oy, STEEL)
rk = hx(svg_wrap(rack, 440, 560), tz, A('Check your entry'), 'left:150px;top:240px', 'fade')
T(f"tl.fromTo('#{rk} .slot',{{opacity:0.2}},{{opacity:1,duration:0.5,repeat:5,yoyo:true}},{r2(tz + 0.3)});")
beam = hx('<div style="width:26px;height:470px;background:linear-gradient(90deg,transparent,rgba(255,181,71,.7),transparent);filter:blur(2px)"></div>', tz + 0.5, tz + 2.9, 'left:150px;top:260px', None, cls='fx')
T(f"tl.fromTo('#{beam}',{{x:0,opacity:0}},{{x:400,opacity:1,duration:1.2,ease:'sine.inOut',repeat:1,yoyo:true}},{r2(tz + 0.5)});")
bt = hx(chip('<span class="mono">BIN 47A02</span>'), tz + 0.3, A('Check your entry'), 'left:640px;top:270px', 'left')
ph.shot('09-bpu-counter-1-1-form', tz)
ph.zoom(tz, 1.5, 390, 1230, 1560, 470)
t0 = A('enter zero')
ph.tap(t0, F['units'])
ph.type_in(F['units'], '0', t0 + 0.15, A('Check your entry') + 0.3)
ph.ring([20, 1262, 724, 82], A('Zero is a valid count'), 3.2, GREEN)
z = hx('<div class="big mono" style="font-size:190px;color:#2BD17E">0</div>', A('enter zero'), A('Check your entry'), 'left:650px;top:360px', 'pop')
k1 = hx(tick('Valid count'), A('Zero is a valid count'), A('Check your entry'), 'left:800px;top:430px', 'left')
k2 = hx(tick('Location checked'), A('it confirms that you checked'), A('Check your entry'), 'left:650px;top:600px', 'left')
k3 = hx(tick('Product not there'), A('the product was not there'), A('Check your entry'), 'left:650px;top:680px', 'left')
for i in (rk, bt, z, k1, k2, k3): out(f'#{i}', A('Check your entry') - 0.3)

tc = A('Check your entry')
ph.shot('11-enter-counter-1-1-filled', tc)
ph.zoom(tc, 1.5, 390, 1300, 1560, 470)
tcf = A('press Confirm Count') + 0.4
ph.tap(tcf, F['confirm'])
ph.shot('11-enter-counter-1-2-saved', tcf + 0.35)
ph.zoom_out(tcf + 0.4)
ph.hand_out(tcf + 0.6)
b = hx('<div class="burst"></div>', A('The count is now recorded'), e, 'left:220px;top:300px', 'pop')
T(f"tl.fromTo('#{b} .burst',{{rotation:-90}},{{rotation:0,duration:0.7,ease:'back.out(2)'}},{r2(A('The count is now recorded'))});")
hx('<div class="formula">Count recorded</div><div class="sub">6323 &middot; 119 cases &middot; 3 units</div>', A('The count is now recorded') + 0.2, e, 'left:520px;top:340px', 'left')
ts = A('If you search for the product again')
ph.shot('11-enter-counter-1-3-already', ts)
ph.zoom(ts + 0.2, 1.6, 612, 1244, 1600, 460)
ph.ring(BOX['11-enter-counter-1-3-already']['tag'], A('already been counted'), 2.6, GREEN)
hx(chip('&#10003;&nbsp; Already counted', cls='good'), A('already been counted'), e, 'left:220px;top:640px', 'pop')
ph.build()

# ================= 12  UNEXPECTED LOCATION =================
s, v0, e, A = scene('12-unexpected')
wipe(s)
heading('12', 'Unexpected location', 'Count what is in your area', s, e)
tend = A('At the end of the process')
def zone(label, color, n_rows=3, stray=False):
    h = '<div class="zone" style="width:760px;height:420px"><div class="zl">' + label + '</div>'
    for r in range(n_rows):
        h += f'<div class="shelf" style="left:30px;top:{90 + r * 105}px;width:700px"></div>'
        for k in range(9):
            if stray and r == 1 and k == 4: continue
            h += f'<div class="box" style="left:{48 + k * 76}px;top:{60 + r * 105}px;background:{color}"></div>'
    if stray:
        h += f'<div class="box stray" style="left:{48 + 4 * 76}px;top:{60 + 105}px;background:#E52630;box-shadow:0 0 0 4px #FFB547"></div>'
    return h + '</div>'
za = hx(zone('Team A &middot; Snacks aisle', '#E0A64A', stray=True), v0 + 0.1, tend, f'left:{L0}px;top:290px', 'left')
zb = hx(zone('Team B &middot; Drinks aisle', '#C8141E'), v0 + 0.4, tend, 'left:1020px;top:290px', 'left')
tc = A('a case of Coca-Cola')
T(f"tl.fromTo('#{za} .stray',{{opacity:0,y:-80}},{{opacity:1,y:0,duration:0.5,ease:'bounce.out'}},{r2(tc)});")
T(f"tl.to('#{za} .stray',{{scale:1.25,duration:0.4,repeat:5,yoyo:true}},{r2(tc + 0.6)});")
q = hx(chip(ico('pin', 40, '#FFB547') + 'Coca-Cola in the snacks aisle', cls='hot'), tc, A('If it is physically'), f'left:{L0}px;top:750px', 'pop')
out(f'#{q}', A('If it is physically') - 0.3)
tp = A('If it is physically')
T(f"tl.to('#{za} .zone',{{borderColor:'#2BD17E',borderStyle:'solid',duration:0.3}},{r2(tp)});")
k1 = hx(chip('&#10003;&nbsp; In your area: count it', cls='good'), A('count it as normal'), A('Do not enter'), f'left:{L0}px;top:750px', 'pop')
out(f'#{k1}', A('Do not enter') - 0.3)
td = A('Do not enter')
T(f"tl.to('#{zb} .zone',{{borderColor:'#FF5A5F',borderStyle:'solid',backgroundColor:'rgba(255,90,95,.08)',duration:0.3}},{r2(td)});")
bn = hx(ico('ban', 110, '#FF5A5F', 2.4), td, A('Each team is responsible'), 'left:905px;top:450px', 'pop')
k2 = hx(chip("Don't enter another team's area", cls='bad'), td + 0.2, A('Each team is responsible'), 'left:1020px;top:750px', 'pop')
outs([bn, k2], A('Each team is responsible') - 0.3)
te = A('Each team is responsible')
T(f"tl.to('#{zb} .zone',{{borderColor:'#2BD17E',backgroundColor:'rgba(255,255,255,.04)',duration:0.3}},{r2(te)});")
k3 = hx(chip(ico('users', 40, '#2BD17E') + 'Each team: the stock in its own area', cls='good'), te + 0.2, tend, f'left:{L0 + 380}px;top:750px', 'pop')
outs([za, zb, k3], tend - 0.4)
mini = lambda c: f'<i style="display:inline-block;width:46px;height:46px;border-radius:8px;background:{c}"></i>'
r1 = hx(f'<div class="step" style="width:760px">{mini("#E52630")}<span>Team A area</span><span class="mono" style="margin-left:auto;color:#FFB547">1 case</span></div>', tend, e, f'left:{L0}px;top:300px', 'left')
r2_ = hx(f'<div class="step" style="width:760px">{mini("#E52630")}<span>Team B area</span><span class="mono" style="margin-left:auto;color:#FFB547">40 cases</span></div>', tend + 0.3, e, f'left:{L0}px;top:420px', 'left')
tb_ = A('are brought together')
sm = hx(f'<div class="formula" style="display:flex;align-items:center;gap:18px">{ico("sum", 64, "#FFB547")} 6323 Coca-Cola Can: <span style="color:#FFB547">41 cases</span></div>', tb_, e, f'left:{L0}px;top:580px', 'pop')
T(f"tl.fromTo('#{r1}',{{y:0}},{{y:12,duration:0.5,ease:'power2.inOut'}},{r2(tb_ - 0.2)});")
T(f"tl.fromTo('#{r2_}',{{y:0}},{{y:-12,duration:0.5,ease:'power2.inOut'}},{r2(tb_ - 0.2)});")
hx(chip(ico('sum', 40, '#FFB547') + 'All areas together', cls='hot'), tend + 0.6, e, 'left:1040px;top:360px', 'pop')

# ================= 13  ADD =================
s, v0, e, A = scene('13-add')
wipe(s)
heading('13', 'Found more of it?', 'Add to Count', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '11-enter-counter-1-3-already')
ts = A('Search for the product')
b1 = [hx(f'<div class="step" style="width:900px">{ico("pin", 44, "#2BD17E")}<span>First place</span><span class="mono" style="margin-left:auto;color:#2BD17E">119 cases + 3 units</span></div>', v0 + 0.2, ts, f'left:{L0}px;top:300px', 'left'),
      hx(f'<div class="step" style="width:900px">{ico("pin", 44, "#FFB547")}<span>Another place</span><span class="mono" style="margin-left:auto;color:#FFB547">1 case</span></div>', A('more than one place'), ts, f'left:{L0}px;top:420px', 'left'),
      hx(chip("No need to change the first entry", cls='good'), A('There is no need'), ts, f'left:{L0}px;top:580px', 'pop')]
outs(b1, ts - 0.4)
ph.zoom(ts - 0.2, 1.6, 600, 1244, 1600, 470)
sel13 = hx(chip('&#10003;&nbsp; Already counted? Select it anyway', cls='good'), ts, tch_ := A('Choose Add to Count'), f'left:{L0}px;top:300px', 'pop')
out(f'#{sel13}', tch_ - 0.4)
ph.ring(BOX['11-enter-counter-1-3-already']['tag'], A('even if it is marked'), 2.2, GREEN)
C1 = BOX['13-add-counter-1-1-choice']
tch = A('Choose Add to Count')
ph.shot('13-add-counter-1-1-choice', tch - 0.6)
ph.zoom(tch - 0.6, 1.4, 390, 1250, 1560, 470)
ph.tap(tch + 0.2, C1['add'])
C2 = BOX['13-add-counter-1-2-add']
tq = A('enter the additional quantity')
ph.shot('13-add-counter-1-2-add', tch + 0.6)
ph.zoom(tch + 0.6, 1.5, 390, 900, 1560, 400)
ph.tap(tq + 0.3, C2['cases'])
ph.type_in(C2['cases'], '1', tq + 0.45, A('press Confirm Addition') + 0.75)
ph.zoom(tq + 1.4, 1.45, 390, 1250, 1560, 500)
ph.ring([32, 1040, 716, 300], tq + 1.6, min(2.4, A('press Confirm Addition') + 0.7 - tq - 1.6), GREEN)
tcf = A('press Confirm Addition') + 0.4
ph.tap(tcf, C2['confirm'])
ph.shot('11-enter-counter-1-3-already', tcf + 0.4)
ph.zoom(tcf + 0.4, 1.6, 600, 1244, 1600, 470)
ph.hand_out(tcf + 0.6)
ph.ring(BOX['11-enter-counter-1-3-already']['tag'], A('You can repeat'), 2.4, GREEN)
f1 = hx('<div class="formula">Registered <span class="mono" style="color:#2BD17E">1p &middot; 2c &middot; 3u</span></div>', tch, e, f'left:{L0}px;top:300px', 'left')
f2 = hx('<div class="formula"><span class="op">+</span>Adding <span class="mono" style="color:#FFB547">0p &middot; 1c &middot; 0u</span></div>', tq, e, f'left:{L0}px;top:400px', 'left')
f3 = hx('<div class="formula"><span class="op">=</span>New total <span class="mono" style="color:#FFB547;font-size:64px">120+3</span></div><div class="sub">120 cases and 3 units</div>',
        A('The new quantity'), e, f'left:{L0}px;top:520px', 'pop')
hx(chip(ico('repeat', 44, '#FFB547') + 'Repeat whenever you find more', cls='hot'), A('You can repeat'), e, f'left:{L0}px;top:740px', 'pop')
ph.build()

# ================= 14  EDIT =================
s, v0, e, A = scene('14-edit')
wipe(s)
heading('14', 'Made a mistake?', 'Edit Count', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '08-login-counter-1-4-counting')
ts = A('Search for the product again')
pr = hx(chip('<span class="mono" style="color:#FFB547">6410</span>&nbsp; Sprite Can 330ml'), v0 + 0.2, ts, f'left:{L0}px;top:300px', 'left')
m1 = hx(f'<div class="chip good" style="width:440px;height:130px">{mini_case()}<span>Counted: 1 case</span></div>', A('counted one case'), ts, f'left:{L0}px;top:440px', 'left')
m2 = hx(f'<div class="chip bad" style="width:440px;height:130px">{mini_can()}<span class="strike" style="--s:0">Entered: 1 unit</span></div>', A('accidentally entered'), ts, f'left:{L0 + 480}px;top:440px', 'left')
T(f"tl.fromTo('#{m2} .strike',{{'--s':0}},{{'--s':1,duration:0.4}},{r2(A('accidentally entered') + 0.8)});")
outs([pr, m1, m2], ts - 0.4)
S0 = BOX['08-login-counter-1-4-counting']['search']
ph.zoom(ts - 0.3, 1.5, 390, 1150, 1560, 420)
ph.tap(ts + 0.2, S0)
ph.type_in(S0, '6410', ts + 0.35, A('select Edit Count') + 0.1, per=0.12, cls='srch')
W = BOX['14-edit-counter-1-1-which']
tw_ = A('If there is more than one')
ph.shot('14-edit-counter-1-1-which', A('select Edit Count'))
ph.zoom(A('select Edit Count'), 1.35, 390, 1300, 1560, 470)
ph.ring([64, 1090, 652, 95], A('select Edit Count') + 0.3, 1.8)
ph.ring(W['list'], A('asks which count'), 1.8)
tq = A('Check the quantity and time')
ph.ring([56, 1312, 668, 96], tq, 1.6)
ph.ring(W['second'], tq + 0.8, 1.6, RED)
ph.tap(tq + 1.7, W['second'])
F = BOX['14-edit-counter-1-2-fixed']
te = A('Enter the correct quantity')
ph.shot('14-edit-counter-1-2-fixed', te - 0.3)
ph.zoom(te - 0.3, 1.6, 390, 870, 1560, 420)
ph.tap(te + 0.3, F['cases'])
ph.type_in(F['cases'], '1', te + 0.45, A('press Save Edit') + 0.7)
tsv = A('press Save Edit') + 0.4
ph.zoom(tsv - 0.6, 1.5, 390, 1300, 1560, 480)
ph.tap(tsv, F['save'])
ph.zoom_out(tsv + 0.5)
ph.hand_out(tsv + 0.6)
trm = A('Remember')
sts = []
for n, (txt, ph_) in enumerate([('Search 6410', 'Search for the product again'), ('Edit Count', 'select Edit Count'),
                                ('Pick the entry: quantity and time', 'Check the quantity and time'), ('Correct quantity, Save Edit', 'Enter the correct quantity')]):
    i = hx(step(n + 1, txt, 900), A(ph_), trm, f'left:{L0}px;top:{290 + n * 120}px', 'left')
    sts.append((i, A(ph_)))
for k, (i, t) in enumerate(sts):
    lit(f'#{i}', t)
    if k + 1 < len(sts): unlit(f'#{i}', sts[k + 1][1])
outs([i for i, _ in sts], trm - 0.4)
hx(f'<div class="pcard" style="width:500px;height:330px;border-color:#2BD17E;justify-content:center">{ico("pen", 90, "#2BD17E")}<div class="nm">Edit<br><span class="sub">replaces an existing entry</span></div></div>', trm, e, f'left:{L0}px;top:300px', 'pop')
ad = hx(f'<div class="pcard" style="width:500px;height:330px;justify-content:center">{ico("plus", 90, "#FFB547")}<div class="nm">Add to Count<br><span class="sub">adds a new quantity</span></div></div>', trm + 0.3, e, f'left:{L0 + 560}px;top:300px', 'pop')
T(f"tl.to('#{ad} .pcard',{{opacity:0.4,duration:0.4}},{r2(A('It does not add'))});")
hx('<div class="formula"><span class="mono">0c &middot; 1u</span> <span class="op">&#8594;</span> <span class="mono" style="color:#2BD17E">1c &middot; 0u</span></div>', A('editing changes'), e, f'left:{L0}px;top:700px', 'left')
ph.build()
# ================= 15  EXCLUDE =================
SID = '15-exclude'
split_voice(SID, 'Read the warning', 0.0)
press_rel = wt(SID, 'Press and hold', 0.0) + 0.75
p_, _, cut_ = SPLITS[SID]
SPLITS[SID] = (p_, max(0.0, press_rel + 4.35 - cut_), cut_)
s, v0, e, A = scene(SID)
wipe(s)
heading('15', 'Wrong product?', 'Exclude the count, then recount', s, e)
ca = hx(f'<div class="pcard" style="height:366px">{hero_can(86, 140)}<div class="code">6323</div><div class="nm">Coca-Cola<br>Can Tall 330ml</div></div>', v0 + 0.2, e, 'left:140px;top:318px', 'left')
cb = hx(f'<div class="pcard" style="height:366px">{bottle(70, 180)}<div class="code">6324</div><div class="nm">Coca-Cola<br>Bottle 500ml</div></div>', v0 + 0.45, e, 'left:540px;top:318px', 'left')
tcn = A('you may have counted Coca-Cola cans')
T(f"tl.to('#{ca} .pcard',{{borderColor:'#2BD17E',duration:0.3}},{r2(tcn)});")
q = hx(chip('3 cases', cls='hot'), tcn + 0.2, A('The entry is excluded') + 0.3, 'left:235px;top:240px', 'pop')
tw_ = A('accidentally recorded')
T(f"tl.to('#{q}',{{x:400,duration:0.8,ease:'power3.inOut'}},{r2(tw_)});")
T(f"tl.to('#{ca} .pcard',{{borderColor:'rgba(255,255,255,.16)',duration:0.3}},{r2(tw_)});")
T(f"tl.to('#{cb} .pcard',{{borderColor:'#FF5A5F',duration:0.3}},{r2(tw_ + 0.7)});")
T(f"tl.fromTo('#{cb}',{{x:0}},{{x:12,duration:0.07,repeat:5,yoyo:true}},{r2(tw_ + 0.8)});")
wr = hx(chip('&#10007;&nbsp; Wrong product', cls='bad'), tw_ + 0.8, A('The entry is excluded') + 0.3, 'left:560px;top:700px', 'pop')
for i in (q, wr): out(f'#{i}', A('The entry is excluded'))

ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '15-exclude-counter-1-5-done')
SRCH = [32, 787, 716, 100]
tsr = A('Search for the product')
ph.zoom(tsr - 0.3, 1.5, 390, 840, 1560, 420)
ph.tap(tsr + 0.3, SRCH)
ph.type_in(SRCH, '6324', tsr + 0.45, A('select Edit Count') + 0.1, per=0.12, cls='srch')
ph.shot('15-exclude-counter-1-1-edit', A('select Edit Count') - 0.1)
ph.zoom(A('select Edit Count') - 0.1, 1.35, 390, 760, 1560, 420)
ph.ring([32, 590, 716, 216], A('select Edit Count'), 1.8)
ph.ring([32, 885, 716, 108], A('choose the relevant entry'), 1.8)
HOLD = BOX['15-exclude-counter-1-1-edit']['hold']
tp = A('Press and hold')
press = v0 + press_rel
ph.zoom(tp - 0.3, 1.6, 390, 1211, 1560, 480)
ph.tap(press, HOLD, hold=4.0)
ph.shot('15-exclude-counter-1-2-holding', press + 0.25)
ph.progress(HOLD, press, 4.0)
circ = 2 * math.pi * 96
tm = hx(f'<div class="timer"><svg viewBox="0 0 220 220"><circle cx="110" cy="110" r="96" stroke="rgba(255,255,255,.15)" stroke-width="14" fill="none"/>'
        f'<circle class="arc" cx="110" cy="110" r="96" stroke="#FF5A5F" stroke-width="14" fill="none" stroke-linecap="round" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}"/></svg>'
        '<div class="n" id="hold4">4</div><div class="u">keep holding</div></div>', press - 0.2, press + 4.4, 'left:960px;top:330px', 'pop')
T(f"tl.fromTo('#{tm} .arc',{{attr:{{'stroke-dashoffset':{circ:.1f}}}}},{{attr:{{'stroke-dashoffset':0}},duration:4,ease:'none'}},{r2(press)});")
T(f"const hz={{n:4}};tl.fromTo(hz,{{n:4}},{{n:0.001,duration:4,ease:'none',onUpdate:()=>{{document.querySelector('#hold4').textContent=Math.ceil(hz.n)}}}},{r2(press)});")
out(f'#{tm}', press + 4.0)
W = BOX['15-exclude-counter-1-3-warning']
tw2 = press + 4.0
ph.shot('15-exclude-counter-1-3-warning', tw2)
ph.zoom(tw2 + 0.1, 1.45, 390, 860, 1560, 440)
ph.ring([70, 590, 640, 225], A('Read the warning'), 1.8, RED)
tpin = A('enter your Personal PIN') + 0.3
ph.tap(tpin, W['pin'])
ph.type_in(W['pin'], '\u2022\u2022\u2022\u2022', tpin + 0.2, tpin + 1.55, per=0.22, cls='pinf')
ph.shot('15-exclude-counter-1-4-pin', tpin + 1.35)
hx('<div class="chip" style="font-size:28px;white-space:normal;width:250px;line-height:1.2">&#8226;&#8226;&#8226;&#8226;<br>PIN is always masked</div>', tpin + 0.5, A('press Exclude count') + 0.6, 'left:930px;top:560px', 'pop')
tex = A('press Exclude count') + 0.35
ph.tap(tex, W['exclude'])
ph.shot('15-exclude-counter-1-5-done', tex + 0.4)
ph.zoom_out(tex + 0.6)
ph.hand_out(tex + 0.8)
st = hx('<div class="stamp">EXCLUDED</div>', A('The entry is excluded') + 0.3, e, 'left:585px;top:712px', None)
T(f"tl.fromTo('#{st}',{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.35,ease:'power4.in'}},{r2(A('The entry is excluded') + 0.3)});")
T(f"tl.to('#{cb} .pcard',{{opacity:0.55,duration:0.4}},{r2(A('The entry is excluded') + 0.3)});")
ta = A('remains recorded for audit')
au = hx('<div class="audit"><div class="hd">Audit log</div><div class="ln">21/12 10:42 &nbsp;Sam Carter &nbsp;<b>Count excluded</b> &nbsp;6324 Bottle 500ml &nbsp;3 cases</div></div>',
        ta - 0.3, e, 'left:140px;top:797px', 'left')
T(f"tl.fromTo('#{au} .ln',{{clipPath:'inset(0% 100% 0% 0%)'}},{{clipPath:'inset(0% 0% 0% 0%)',duration:1.6,ease:'steps(40)'}},{r2(ta + 0.1)});")
tr = A('Then make sure')
q2 = hx(chip('3 cases &#10003;', cls='good'), A('correct product') - 0.3, e, 'left:215px;top:240px', 'pop')
T(f"tl.to('#{ca} .pcard',{{borderColor:'#2BD17E',duration:0.3}},{r2(A('correct product') - 0.3)});")
ph.build()
# ================= 16  WEIGHT =================
s, v0, e, A = scene('16-weight')
wipe(s)
heading('16', 'Picking line', 'Count by weight', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '08-login-counter-1-4-counting')
S0 = BOX['08-login-counter-1-4-counting']['search']
tg = A('Enter the number of grey boxes')
pk = hx(chip('<span class="mono" style="color:#FFB547">7001</span>&nbsp; Fruit Gums Bag 160g'), v0 + 0.2, tg, f'left:{L0}px;top:300px', 'left')
pk2 = hx(chip('Weight per unit 165 g &middot; grey box 640 g', cls='hot'), A('If counting by weight'), tg, f'left:{L0}px;top:420px', 'pop')
outs([pk, pk2], tg - 0.4)
ts = A('Search for and select')
ph.zoom(ts - 0.3, 1.5, 390, 1150, 1560, 420)
ph.tap(ts + 0.2, S0)
ph.type_in(S0, '7001', ts + 0.35, A('If counting by weight') + 0.1, per=0.12, cls='srch')
M = BOX['16-weight-counter-1-1-mode']
ph.shot('16-weight-counter-1-1-mode', A('If counting by weight'))
ph.zoom(A('If counting by weight'), 1.5, 390, 560, 1560, 420)
ph.tap(A('choose Count by Weight') + 0.3, M['mode'])
BX, GR = [58, 694, 324, 96], [398, 694, 324, 96]
ph.tap(tg + 0.3, BX)
ph.type_in(BX, '3', tg + 0.45, A('The app deducts') + 0.2)
tgw = A('Then enter the gross weight')
ph.tap(tgw + 0.3, GR)
ph.type_in(GR, '6,870', tgw + 0.45, A('The app deducts') + 0.2, per=0.12)
# scale with grey boxes, display counts up
u, ox, oy = 40, 70, 300
sc = cube(0, 0, 0, 5, 4, 0.5, u, ox, oy, STEEL) + cube(0.3, 0.3, 0.5, 4.4, 3.4, 0.15, u, ox, oy, ('#D9E2EA', '#B8C6D2', '#98A9B8'))
boxes = ''.join(f'<g class="gb">{cube(0.45 + k * 1.45, 0.8, 0.65, 1.3, 2.2, 1.1, u, ox, oy, ("#8A949E", "#6E7883", "#59626C"))}</g>' for k in range(3))
scale_ = hx('<div style="display:flex;flex-direction:column;align-items:center;gap:6px;width:420px">' + svg_wrap(sc + boxes) + '<div class="calc" style="width:290px;height:auto;padding:18px"><div class="disp" style="font-size:48px"><span id="wkg">0</span>&nbsp;g</div></div></div>',
            tg, A('If you also have'), f'left:{L0}px;top:300px', 'fade')
T(f"tl.fromTo('#{scale_} .gb',{{opacity:0,y:-80}},{{opacity:1,y:0,duration:0.4,ease:'bounce.out',stagger:0.45}},{r2(tg)});")
counter('#wkg', tgw, 0, 6870, 1.4)
gb = hx(chip('3 grey boxes'), tg + 1.2, A('If you also have'), f'left:{L0}px;top:770px', 'pop')
td = A('The app deducts')
ph.shot('16-weight-counter-1-2-first', td)
ph.zoom(td, 1.35, 390, 1150, 1560, 520)
ph.ring([32, 990, 716, 350], td + 0.3, 3.4, GREEN)
fm = [('6,870 g', 'gross weight', td),
      ('<span class="op">&minus;</span>3 &times; 640 g', 'grey boxes', td + 0.7),
      ('<span class="op">=</span>4,950 g', 'net', td + 1.4),
      ('<span class="op">&divide;</span>165 g', 'per unit', A('calculates the estimated')),
      ('<span class="op">=</span><span style="color:#FFB547">30 units</span>', '', A('calculates the estimated') + 0.7)]
fid = []
for n, (a, b, t) in enumerate(fm):
    fid.append(hx(f'<div class="formula" style="font-size:36px">{a} <span class="sub">{b}</span></div>', t, A('If you also have'), f'left:{L0 + 710}px;top:{290 + n * 80}px', 'left'))
outs(fid + [scale_, gb], A('If you also have') - 0.4)
tf = A('If you also have')
ph.zoom(tf, 1.5, 390, 890, 1560, 420)
FP = [626, 845, 96, 96]
ph.ring([32, 760, 716, 200], A('Full Cases field'), 1.8)
ph.tap(A('Full Cases field') + 0.4, FP)
ph.type_in([300, 852, 180, 84], '1', A('Full Cases field') + 0.5, A('Full Cases field') + 1.25, cls='val')
ph.tap(A('Full Cases field') + 1.2, FP, lead=0.35)
ph.type_in([300, 852, 180, 84], '2', A('Full Cases field') + 1.3, A('select Add another weighing') + 0.6, cls='val')
fc = hx(f'<div class="chip good" style="height:130px">{mini_case()}<span>+ 2 full cases</span></div>', A('full cases that you have'), A('The quantities are converted'), f'left:{L0}px;top:300px', 'left')
fc2 = hx('<div class="sub">visually confirmed: 2 &times; 12 = 24 units</div>', A('Full Cases field'), A('The quantities are converted'), f'left:{L0}px;top:460px', 'fade')
tw2 = A('select Add another weighing')
ph.zoom(tw2 - 0.4, 1.5, 390, 690, 1560, 420)
ph.tap(tw2 + 0.2, [32, 640, 716, 96])
ph.shot('16-weight-counter-1-3-second', tw2 + 0.55)
ph.ring([32, 692, 716, 283], A('enter the details'), 2.4)
w2 = hx(chip(ico('scale', 44, '#FFB547') + 'Weighing 2: 1 box, 2,290 g = 10 units', cls='hot'), A('enter the details'), A('The quantities are converted'), f'left:{L0}px;top:560px', 'pop')
outs([fc, fc2, w2], A('The quantities are converted') - 0.4)
tc = A('The quantities are converted')
ph.zoom_out(tc)
ph.hand_out(tc)
hx('<div class="formula">30 + 10 + 24 <span class="op">=</span> <span id="u64">0</span> units</div>', tc, e, f'left:{L0}px;top:300px', 'left')
counter('#u64', tc + 0.3, 0, 64, 1.0)
hx('<div class="big mono" style="color:#FFB547"><span id="c5">0</span> + <span id="u4">0</span></div><div class="sub">5 cases and 4 units</div>', tc + 0.8, e, f'left:{L0}px;top:420px', 'pop')
counter('#c5', tc + 1.0, 0, 5, 0.8)
counter('#u4', tc + 1.0, 0, 4, 0.8)
ph.build()

# ================= 17  TOLERANCE =================
s, v0, e, A = scene('17-tolerance')
wipe(s)
heading('17', 'Weight tolerance', 'Two per cent between counters', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '17-tolerance-independent-1-tolerance')
TO = BOX['17-tolerance-independent-1-tolerance']
tw_ = A('You should still weigh')
r1 = hx(f'<div class="step" style="width:900px"><span class="no">C1</span><span>Sam Carter</span><span class="mono" style="margin-left:auto">5+4 &middot; 64 units</span></div>', v0 + 0.2, tw_, f'left:{L0}px;top:280px', 'left')
r2_ = hx(f'<div class="step" style="width:900px"><span class="no">C2</span><span>Jordan Lee</span><span class="mono" style="margin-left:auto">5+3 &middot; 63 units</span></div>', v0 + 0.5, tw_, f'left:{L0}px;top:385px', 'left')
gg = hx('<div class="gauge"><div class="tr"></div><div class="ok"></div><div class="nd"></div>'
        '<div class="lb" style="left:0">0%</div><div class="lb" style="left:450px;color:#7FD3FF">2% tolerance</div><div class="lb" style="left:900px">4%</div></div>',
        A('accepted tolerance'), tw_, f'left:{L0}px;top:500px', 'fade')
T(f"tl.fromTo('#{gg} .ok',{{width:0}},{{width:450,duration:0.8,ease:'power3.out'}},{r2(A('two per cent'))});")
T(f"tl.fromTo('#{gg} .nd',{{x:0}},{{x:{900 * 1.6 / 4:.0f},duration:1.2,ease:'power3.out'}},{r2(A('When the difference falls'))});")
dv = hx('<div class="sub" style="color:#FFB547">difference 1 unit = 1.6%</div>', A('When the difference falls') + 0.8, tw_, f'left:{L0 + 500}px;top:662px', 'fade')
ph.zoom(v0 + 0.8, 1.35, 390, 900, 1560, 470)
ph.ring([32, 722, 716, 290], A('accepted tolerance'), 2.4)
wt_ = hx(chip('Within weight tolerance'), A('it as within weight tolerance'), tw_, f'left:{L0}px;top:650px', 'pop')
T(f"tl.to('#{wt_} .chip',{{borderColor:'#5B8FEF',backgroundColor:'rgba(47,111,228,.2)',duration:0.3}},{r2(A('it as within weight tolerance'))});")
ph.ring([32, 960, 716, 50], A('it as within weight tolerance'), 2.0, CYAN)
tu = A('can use one of the counts')
op = [hx(chip('Use 5+4'), tu, tw_, f'left:{L0}px;top:770px', 'pop'),
      hx(chip('Use 5+3'), tu + 0.3, tw_, f'left:{L0 + 230}px;top:770px', 'pop'),
      hx(chip('Reconcile', cls='hot'), A('or reconcile the item'), tw_, f'left:{L0 + 460}px;top:770px', 'pop')]
ph.ring([58, 1139, 290, 96], tu, 1.6)
ph.ring([398, 1139, 290, 96], tu + 0.3, 1.6)
ph.ring(TO['reconcile'], A('or reconcile the item'), 2.0)
outs([r1, r2_, gg, dv, wt_] + op, tw_ - 0.4)
ph.zoom_out(tw_)
for n, (txt, ph_) in enumerate([('Weigh carefully', 'weigh carefully'), ('Correct number of boxes', 'enter the correct number'), ('Check the weight on the scale', 'check the weight')]):
    hx(tick(txt), A(ph_), e, f'left:{L0}px;top:{310 + n * 110}px', 'left')
hx(ico('scale', 150, '#FFB547', 1.4), tw_, e, f'left:{L0 + 760}px;top:330px', 'pop')
ph.build()

# ================= 18  FINISH =================
SID = '18-finish'
split_voice(SID, 'Confirm that you want', 0.0)
press_rel = wt(SID, 'press and hold', 0.0) + 0.75
p_, _, cut_ = SPLITS[SID]
SPLITS[SID] = (p_, max(0.0, press_rel + 4.35 - cut_), cut_)
s, v0, e, A = scene(SID)
wipe(s)
heading('18', 'Finished your area?', 'Hold to finish', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '18-finish-counter-1-1-before')
press = v0 + press_rel
tcf = A('Confirm that you want')
k1 = hx(tick('Every item counted'), A('counted every item'), tcf, f'left:{L0}px;top:300px', 'left')
k2 = hx(tick('Work reviewed'), A('review your work'), tcf, f'left:{L0}px;top:390px', 'left')
HD = BOX['18-finish-counter-1-1-before']['hold']
ph.zoom(press - 0.9, 1.6, 390, 1430, 1560, 500)
ph.tap(press, HD, hold=4.0)
ph.shot('18-finish-counter-1-2-holding', press + 0.25)
ph.progress(HD, press, 4.0)
circ = 2 * math.pi * 96
tm = hx(f'<div class="timer"><svg viewBox="0 0 220 220"><circle cx="110" cy="110" r="96" stroke="rgba(255,255,255,.15)" stroke-width="14" fill="none"/>'
        f'<circle class="arc" cx="110" cy="110" r="96" stroke="#2BD17E" stroke-width="14" fill="none" stroke-linecap="round" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}"/></svg>'
        '<div class="n" id="hold18">4</div><div class="u">keep holding</div></div>', press - 0.2, press + 4.4, 'left:760px;top:300px', 'pop')
T(f"tl.fromTo('#{tm} .arc',{{attr:{{'stroke-dashoffset':{circ:.1f}}}}},{{attr:{{'stroke-dashoffset':0}},duration:4,ease:'none'}},{r2(press)});")
T(f"const h18={{n:4}};tl.fromTo(h18,{{n:4}},{{n:0.001,duration:4,ease:'none',onUpdate:()=>{{document.querySelector('#hold18').textContent=Math.ceil(h18.n)}}}},{r2(press)});")
out(f'#{tm}', press + 4.0)
outs([k1, k2], tcf - 0.4)
ph.shot('18-finish-counter-1-3-confirm', press + 4.0)
ph.zoom(press + 4.05, 1.45, 390, 800, 1560, 430)
ph.tap(tcf + 0.6, BOX['18-finish-counter-1-3-confirm']['confirm'])
ph.shot('18-finish-counter-1-4-waiting', tcf + 1.0)
ph.zoom(tcf + 1.0, 1.4, 390, 620, 1560, 400)
ph.hand_out(tcf + 1.1)
ti = A('Your Independent Counter receives')
c0 = hx(chip(ico('check', 40, '#2BD17E', 3) + 'Confirm finish', cls='good'), tcf, ti, f'left:{L0}px;top:300px', 'pop')
c1 = hx(chip(ico('chat', 44, '#FFB547') + 'Tell your Independent Counter', cls='hot'), A('let your Independent Counter know'), ti, f'left:{L0}px;top:420px', 'pop')
ph.ring([32, 440, 716, 340], A('let your Independent Counter know'), 2.6)
outs([c0, c1], ti - 0.4)
tr_ = A('If the request is rejected')
b2 = [hx(role('I', 'Independent', 130, '#FFB547'), ti, tr_, f'left:{L0}px;top:290px', 'pop'),
      hx(chip(ico('check', 40, '#2BD17E', 3) + 'Accept', cls='good'), A('either accept'), tr_, f'left:{L0 + 260}px;top:300px', 'pop'),
      hx(chip(ico('x', 40, '#FF5A5F', 3) + 'Reject', cls='bad'), A('or reject it'), tr_, f'left:{L0 + 520}px;top:300px', 'pop')]
outs(b2, tr_ - 0.4)
tb_ = A("Once both counters' requests")
ph.shot('18-finish-counter-1-5-rejected', tr_)
ph.ring([32, 440, 716, 250], tr_ + 0.3, 3.0, RED)
b3 = [hx(chip(ico('chat', 44, '#FF5A5F') + 'The Independent explains why', cls='bad'), A('will explain why'), tb_, f'left:{L0}px;top:300px', 'pop'),
      hx(step(1, 'Back to the count, correct it', 860), A('return to the count'), tb_, f'left:{L0}px;top:430px', 'left'),
      hx(step(2, 'Hold to finish again', 860), A('return to the count') + 0.8, tb_, f'left:{L0}px;top:550px', 'left')]
outs(b3, tb_ - 0.4)
ph.zoom_out(tb_)
hx(f'<div class="chip good">{ico("check", 40, "#2BD17E", 3)}<span>C1</span></div>', tb_, e, f'left:{L0}px;top:340px', 'pop')
hx(f'<div class="chip good">{ico("check", 40, "#2BD17E", 3)}<span>C2</span></div>', tb_ + 0.3, e, f'left:{L0}px;top:460px', 'pop')
hx(ico('arrow', 90, '#FFB547', 2.4), A('move on to reconciliation') - 0.2, e, f'left:{L0 + 230}px;top:380px', 'left')
hx(chip('Reconciliation', cls='hot'), A('move on to reconciliation'), e, f'left:{L0 + 360}px;top:395px', 'pop')
ph.build()

# ================= 19  REVIEW =================
s, v0, e, A = scene('19-review')
wipe(s)
heading('19', 'Independent Counter', 'Review each request', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '19-review-independent-1-request')
R = BOX['19-review-independent-1-request']
ph.zoom(v0 + 0.8, 1.5, 390, 290, 1560, 360)
ph.ring(R['request'], v0 + 1.0, 2.4)
tx = A('For example')
q = [hx(f'<div class="step" style="width:900px">{ico("help", 44, "#FFB547")}<span>Is the whole area counted?</span></div>', A('whether the assigned area'), tx, f'left:{L0}px;top:300px', 'left'),
     hx(f'<div class="step" style="width:900px">{ico("help", 44, "#FFB547")}<span>Any issue still open?</span></div>', A('whether any issues'), tx, f'left:{L0}px;top:420px', 'left')]
outs(q, tx - 0.4)
ts_ = A('Once you are satisfied')
ex = [hx(chip(ico('search', 42, '#FF8A3D') + 'A product was missed', cls='hot'), A('a product has been missed'), ts_, f'left:{L0}px;top:300px', 'pop'),
      hx(chip(ico('x', 42, '#FF5A5F', 3) + 'Reject: ask them to record it', cls='bad'), A('reject the request'), ts_, f'left:{L0}px;top:430px', 'pop')]
ph.tap(A('reject the request') + 0.2, R['reject'])
outs(ex, ts_ - 0.4)
hx(chip(ico('shield', 42, '#2BD17E') + 'Satisfied?', cls='good'), ts_, e, f'left:{L0}px;top:300px', 'pop')
hx(chip(ico('check', 42, '#2BD17E', 3) + 'Accept the requests', cls='good'), A("accept the counters'"), e, f'left:{L0}px;top:430px', 'pop')
ph.tap(A("accept the counters'") + 0.3, R['accept'])
ph.hand_out(A("accept the counters'") + 1.2)
ph.build()

# ================= 20  RECONCILE =================
s, v0, e, A = scene('20-reconcile')
wipe(s)
heading('20', 'Checking differences', 'Reconcile together', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '20-reconcile-independent-1-comparison')
RC = BOX['20-reconcile-independent-1-comparison']
tb_ = A('Bring the team together')
hd = hx('<div class="trow hd"><span class="p">Product</span><span class="c">C1</span><span class="c">C2</span></div>', v0 + 0.3, e, f'left:{L0}px;top:290px', 'fade')
row = hx('<div class="trow"><span class="p"><b>6500</b> Schweppes Tonic 200ml</span><span class="c">5+0</span><span class="c">6+0</span></div>', v0 + 0.5, e, f'left:{L0}px;top:370px', 'left')
tdf = A('the recorded counts differ')
T(f"tl.to('#{row} .trow',{{borderColor:'#FF8A3D',backgroundColor:'rgba(255,138,61,.16)',duration:0.3}},{r2(tdf)});")
nr = hx(chip('Needs reconciliation', cls='hot'), tdf, A('This reconciled quantity'), f'left:{L0}px;top:490px', 'pop')
out(f'#{nr}', A('This reconciled quantity') - 0.3)
ph.zoom(v0 + 0.8, 1.4, 390, 480, 1560, 380)
ph.ring(RC['row'], tdf, 2.6)
ta = A('agree on the correct quantity')
gp = [hx(role('C1', '', 100), tb_, A('This reconciled quantity'), f'left:{L0}px;top:600px', 'pop'),
      hx(role('C2', '', 100), tb_ + 0.15, A('This reconciled quantity'), f'left:{L0 + 120}px;top:600px', 'pop'),
      hx(role('I', '', 100, '#FFB547'), tb_ + 0.3, A('This reconciled quantity'), f'left:{L0 + 240}px;top:600px', 'pop'),
      hx(chip(ico('repeat', 40, '#FFB547') + 'Recount together'), A('recount each item'), A('This reconciled quantity'), f'left:{L0 + 400}px;top:615px', 'pop')]
outs(gp, A('This reconciled quantity') - 0.3)
te = A('the Independent Counter enters it')
ph.tap(te + 0.2, RC['enter'])
FM = BOX['20-reconcile-independent-2-form']
ph.shot('20-reconcile-independent-2-form', te + 0.6)
ph.zoom(te + 0.6, 1.5, 390, 850, 1560, 430)
ph.tap(te + 1.3, FM['cases'], lead=0.5)
ph.type_in(FM['cases'], '6', te + 1.45, A('This reconciled quantity') + 0.4)
tr_ = A('This reconciled quantity')
ph.tap(tr_ + 0.1, FM['confirm'])
ph.shot('20-reconcile-independent-3-reconciled', tr_ + 0.5)
ph.zoom(tr_ + 0.5, 1.4, 390, 1100, 1560, 470)
ph.ring(BOX['20-reconcile-independent-3-reconciled']['row'], tr_ + 0.8, 3.0, GREEN)
ph.hand_out(tr_ + 0.7)
T(f"tl.to('#{row} .trow',{{borderColor:'#2BD17E',backgroundColor:'rgba(43,209,126,.14)',duration:0.3}},{r2(tr_)});")
hx(chip('&#10003;&nbsp; Final official count: 6+0', cls='good'), tr_ + 0.2, e, f'left:{L0}px;top:490px', 'pop')
trp = A('Repeat the process')
hx(f'<div class="formula" style="display:flex;align-items:center;gap:16px">{ico("repeat", 54, "#FFB547")}Items left: <span class="mono" style="color:#FFB547" id="left20">2</span></div>', trp, e, f'left:{L0}px;top:620px', 'left')
counter('#left20', trp + 0.6, 2, 0, 1.6)
ph.build()

# ================= 21  SUBMIT =================
SID = '21-submit'
split_voice(SID, 'The Administrator reviews', 0.0)
press_rel = wt(SID, 'presses and holds', 0.0) + 0.75
p_, _, cut_ = SPLITS[SID]
SPLITS[SID] = (p_, max(0.0, press_rel + 4.35 - cut_), cut_)
s, v0, e, A = scene(SID)
wipe(s)
heading('21', 'Send for review', 'Hold to submit to admin', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '21-submit-independent-1-submit')
press = v0 + press_rel
HD = BOX['21-submit-independent-1-submit']['hold']
ph.zoom(press - 0.9, 1.6, 390, 1430, 1560, 500)
ph.tap(press, HD, hold=4.0)
ph.progress(HD, press, 4.0)
k0 = hx(tick('Every item reconciled'), v0 + 0.3, press + 4.4, f'left:{L0}px;top:300px', 'left')
tm = hx(f'<div class="timer"><svg viewBox="0 0 220 220"><circle cx="110" cy="110" r="96" stroke="rgba(255,255,255,.15)" stroke-width="14" fill="none"/>'
        f'<circle class="arc" cx="110" cy="110" r="96" stroke="#2BD17E" stroke-width="14" fill="none" stroke-linecap="round" stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ:.1f}"/></svg>'
        '<div class="n" id="hold21">4</div><div class="u">keep holding</div></div>', press - 0.2, press + 4.4, 'left:760px;top:300px', 'pop')
T(f"tl.fromTo('#{tm} .arc',{{attr:{{'stroke-dashoffset':{circ:.1f}}}}},{{attr:{{'stroke-dashoffset':0}},duration:4,ease:'none'}},{r2(press)});")
T(f"const h21={{n:4}};tl.fromTo(h21,{{n:4}},{{n:0.001,duration:4,ease:'none',onUpdate:()=>{{document.querySelector('#hold21').textContent=Math.ceil(h21.n)}}}},{r2(press)});")
outs([tm, k0], press + 4.0)
ph.shot('21-submit-independent-2-sealed', press + 4.0)
ph.zoom(press + 4.05, 1.4, 390, 560, 1560, 380)
ph.ring([32, 440, 716, 170], press + 4.3, 2.4)
ph.hand_out(press + 4.2)
ta = A('The Administrator reviews')
lp = Laptop(L0, 300, ta, e, '21-submit-admin-admin-review', w=600)
lp.ring([96, 400, 1728, 134], ta + 1.0, 2.6)
o1 = hx(chip(ico('check', 40, '#2BD17E', 3) + 'Accept', cls='good'), A('may accept the result'), A('If items are returned'), f'left:{L0 + 680}px;top:320px', 'pop')
o2 = hx(chip(ico('repeat', 40, '#FFB547') + 'Recount items', cls='hot'), A('return specific items'), A('If items are returned'), f'left:{L0 + 680}px;top:450px', 'pop')
outs([o1, o2], A('If items are returned') - 0.4)
tir = A('If items are returned')
lp_out = []
for n, (txt, ph_) in enumerate([('Recount with the team', 'recounts them together'), ('Enter agreed results', 'enters the agreed results'), ('Submit again', 'submits the count again')]):
    lp_out.append(hx(step(n + 1, txt, 420, fs=28), A(ph_), A('Once the Administrator accepts'), f'left:{L0 + 680}px;top:{300 + n * 115}px', 'left'))
outs(lp_out, A('Once the Administrator accepts') - 0.4)
hx(chip(ico('pen', 40, '#2BD17E') + 'Accepted: signatures', cls='good'), A('Once the Administrator accepts'), e, f'left:{L0 + 680}px;top:330px', 'pop')
lp.build()
ph.build()

# ================= 22  SIGN =================
s, v0, e, A = scene('22-sign')
wipe(s)
heading('22', 'Signatures', 'Sign with your Personal PIN', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '22-sign-counter-1-1-counter-popup')
PP = BOX['22-sign-counter-1-1-counter-popup']['pin']
tp = A('using their Personal PIN')
ph.zoom(v0 + 0.6, 1.45, 390, 780, 1560, 430)
ph.tap(tp + 0.2, PP)
ph.type_in(PP, '\u2022\u2022\u2022\u2022', tp + 0.35, tp + 1.6, per=0.18, cls='pinf')
ph.shot('22-sign-counter-1-1-counter-pin', tp + 1.4)
ph.tap(tp + 1.9, BOX['22-sign-counter-1-1-counter-pin']['confirm'], lead=0.4)
ph.shot('22-sign-counter-1-1-counter-signed', tp + 2.3)
ph.zoom(tp + 2.3, 1.4, 390, 560, 1560, 400)
tl_ = A('The Independent Counter signs last')
ph.shot('22-sign-independent-2-independent-popup', tl_ - 0.3)
ph.zoom(tl_ - 0.3, 1.45, 390, 780, 1560, 430)
ph.tap(tl_ + 0.3, PP, lead=0.5)
ph.type_in(PP, '\u2022\u2022\u2022\u2022', tl_ + 0.45, tl_ + 1.5, per=0.14, cls='pinf')
ph.shot('22-sign-independent-2-independent-signed', tl_ + 1.5)
ta = A('Once all signatures')
ph.shot('22-sign-independent-3-all-signed', ta)
ph.zoom(ta, 1.3, 390, 1050, 1560, 450)
ph.ring([32, 1078, 716, 456], ta + 0.3, 2.4, GREEN)
ph.hand_out(ta)
sg = []
for n, (no, txt) in enumerate([('1', 'Counter 1 &mdash; Sam Carter'), ('2', 'Counter 2 &mdash; Jordan Lee'), ('3', 'Independent &mdash; Taylor Reed')]):
    i = hx(f'<div class="step" style="width:900px"><span class="no">{no}</span><span>{txt}</span><span class="ok" style="margin-left:auto;opacity:0">{ico("check", 44, "#2BD17E", 3)}</span></div>',
           v0 + 0.3 + n * 0.25, e, f'left:{L0}px;top:{290 + n * 120}px', 'left')
    sg.append(i)
for n, t in enumerate([A('Counters 1 and 2 sign first'), A('Counters 1 and 2 sign first') + 0.6, tl_ + 1.6]):
    T(f"tl.to('#{sg[n]} .ok',{{opacity:1,duration:0.3}},{r2(t)});")
    T(f"tl.to('#{sg[n]} .step',{{borderColor:'#2BD17E',duration:0.3}},{r2(t)});")
hx(chip(ico('lock', 42, '#FFB547') + 'The Administrator closes the team', cls='hot'), A('the Administrator closes the team'), e, f'left:{L0}px;top:670px', 'pop')
ph.build()

# ================= 23  ABSENT =================
s, v0, e, A = scene('23-absent')
wipe(s)
heading('23', 'Exceptional cases', 'Absent before signing', s, e)
ph = Phone(PH_X, PH_Y, v0 + 0.3, e, '23-absent-independent-1-panel')
ti = A('If the Independent Counter has to leave')
h1 = hx(chip(ico('leave', 42, '#FFB547') + 'A counter has to leave', cls='hot'), v0 + 0.2, ti, f'left:{L0}px;top:290px', 'pop')
s1 = []
for n, (txt, ph_) in enumerate([('Independent marks them absent', 'marks that counter as absent'), ('Records the reason', 'records the reason'), ('Confirms with own Personal PIN', 'confirms with their own')]):
    s1.append(hx(step(n + 1, txt, 900), A(ph_), ti, f'left:{L0}px;top:{420 + n * 120}px', 'left'))
outs([h1] + s1, ti - 0.4)
AB = BOX['23-absent-independent-1-panel']['absent']
ph.zoom(v0 + 0.8, 1.4, 390, 1150, 1560, 470)
ph.tap(A('marks that counter as absent') + 0.2, AB)
ph.shot('23-absent-independent-2-form', A('marks that counter as absent') + 0.6)
ph.zoom(A('marks that counter as absent') + 0.6, 1.4, 390, 780, 1560, 470)
RS, PN = [80, 670, 620, 90], [80, 830, 620, 90]
ph.type_in(RS, 'Left early: family emergency', A('records the reason') + 0.1, ti, per=0.05, cls='srch')
tpn = A('confirms with their own')
ph.tap(tpn + 0.2, PN)
ph.type_in(PN, '\u2022\u2022\u2022\u2022', tpn + 0.35, ti, per=0.18, cls='pinf')
ph.tap(tpn + 1.5, BOX['23-absent-independent-2-form']['record'], lead=0.4)
ph.zoom_out(ti)
ph.hand_out(ti)
tr_ = A('Every absence is recorded')
h2 = hx(chip(ico('leave', 42, '#FFB547') + 'The Independent has to leave', cls='hot'), ti, tr_, f'left:{L0}px;top:290px', 'pop')
s2 = [hx(step(1, 'An Administrator marks the absence', 900), A('an Administrator marks'), tr_, f'left:{L0}px;top:420px', 'left'),
      hx(step(2, 'A present counter confirms as witness', 900), A('a counter who is present'), tr_, f'left:{L0}px;top:540px', 'left'),
      hx(step(3, 'Witness uses their Personal PIN', 900), A('as a witness'), tr_, f'left:{L0}px;top:660px', 'left')]
outs([h2] + s2, tr_ - 0.4)
au = hx('<div class="audit" style="width:1100px"><div class="hd">Recorded with the team count</div><div class="ln">Absent &nbsp;Jordan Lee &nbsp;<b>Left early: family emergency</b></div>'
        '<div class="ln">Confirmed by &nbsp;Taylor Reed (Personal PIN)</div></div>', tr_, e, f'left:{L0}px;top:330px', 'left')
T(f"tl.fromTo('#{au} .ln',{{clipPath:'inset(0% 100% 0% 0%)'}},{{clipPath:'inset(0% 0% 0% 0%)',duration:1.2,ease:'steps(30)',stagger:0.9}},{r2(tr_ + 0.2)});")
ph.build()

# ================= 24  CLOSE =================
s, v0, e, A = scene('24-close')
wipe(s)
heading('24', 'Closing', 'Consolidate and download', s, e)
tf = A('The count and audit files')
tms = []
for n, tn in enumerate(['Team A', 'Team B', 'Team C']):
    i = hx(f'<div class="pcard" style="width:330px;height:330px;justify-content:flex-start;align-items:flex-start;gap:16px"><div class="nm">{tn}</div>'
           + ''.join(f'<div class="tk{k}" style="opacity:0">{tick(t)}</div>' for k, t in enumerate(['Counted', 'Signed', 'Accepted'])) + '</div>',
           v0 + 0.2 + n * 0.2, tf, f'left:{L0 + n * 370}px;top:290px', 'pop')
    tms.append(i)
    for k, ph_ in enumerate(['completed their counts', 'obtained the required signatures', 'had their submissions accepted']):
        T(f"tl.to('#{i} .tk{k}',{{opacity:1,duration:0.3}},{r2(A(ph_) + n * 0.12)});")
cs = hx(chip(ico('sum', 44, '#FFB547') + 'Results consolidated', cls='hot'), A('the overall results are consolidated'), tf, f'left:{L0 + 1150}px;top:420px', 'pop')
outs(tms + [cs], tf - 0.4)
tt = A('Thank you')
lp = Laptop(820, 250, tf, tt + 0.3, '24-close-admin-1-closed-crop')
OY = 435
lp.ring([410, 1424 - OY, 254, 66], A('available for download'), 2.6)
lp.ring([410, 1508 - OY, 272, 66], A('available for download') + 0.5, 2.4)
lp.shot('24-close-admin-2-audit', A('by the Administrators') + 0.2)
lp.zoom(A('by the Administrators') + 0.2, 1.3, 1600, 330, 1560, 520)
lp.ring([1547, 303, 162, 66], A('by the Administrators') + 0.4, 2.0)
lp.ring([1722, 304, 152, 66], A('by the Administrators') + 0.8, 1.8, GREEN)
dl = [hx(chip(ico('download', 44, '#2BD17E') + 'Final Excel', cls='good'), A('available for download'), tt, f'left:{L0}px;top:330px', 'pop'),
      hx(chip(ico('download', 44, '#2BD17E') + 'Audit Count', cls='good'), A('available for download') + 0.5, tt, f'left:{L0}px;top:460px', 'pop')]
outs(dl, tt - 0.3)
lp.build()
ty = hx('<div class="kin" style="font-size:150px">Thank you</div>', tt + 0.3, e, f'left:{L0}px;top:300px', None)
T(f"tl.fromTo('#{ty} .kin',{{opacity:0,y:60,letterSpacing:'0.12em'}},{{opacity:1,y:0,letterSpacing:'-0.02em',duration:1.0,ease:'power3.out'}},{r2(tt + 0.3)});")
hx('<div class="sub" style="font-size:40px">Your care and accuracy make the stock count a success.</div>', A('Your care and accuracy'), e, f'left:{L0}px;top:500px', 'left')
wh2 = hx(warehouse_svg(42), tt + 0.4, e, 'left:1260px;top:300px', 'fade')
T(f"tl.fromTo('#{wh2} .cs',{{opacity:0,y:-70}},{{opacity:1,y:0,duration:0.35,ease:'bounce.out',stagger:0.2}},{r2(tt + 0.6)});")
T(f"tl.fromTo('#{wh2}',{{x:30}},{{x:-30,duration:{r2(e - tt)},ease:'none'}},{r2(tt + 0.4)});")
hg = hx('<div class="formula" style="font-size:64px;color:#FFB547">Have a good stock count!</div>', A('Have a good stock count'), e, f'left:{L0}px;top:620px', 'pop')
