# v5 style frames (run by v5.py): scenes 09-bpu, 11-enter, 15-exclude.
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

# ================= 09  BPU =================
s, v0, e, A = scene('09-bpu')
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
hx(tick('Valid count'), A('Zero is a valid count'), A('Check your entry'), 'left:800px;top:430px', 'left')
hx(tick('Location checked'), A('it confirms that you checked'), A('Check your entry'), 'left:650px;top:600px', 'left')
hx(tick('Product not there'), A('the product was not there'), A('Check your entry'), 'left:650px;top:680px', 'left')
T(f"tl.to('#stage .tick',{{opacity:0,duration:0.3}},{r2(A('Check your entry') - 0.3)});")
for i in (rk, bt, z): out(f'#{i}', A('Check your entry') - 0.3)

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
ph.ring([60, 600, 660, 200], A('Read the warning'), 1.8, RED)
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
