# Briefing PDFs to send by email (Yuri, 21/12): one for Counters 1 and 2, one for the Independent Counter,
# one for Administrators. Same content and screens as the video (synthetic data, disposable database).
# Run: python3 -I pdf.py  (writes pdf/*.html), then node pdf-print.mjs (writes pdf/*.pdf)
import os, html as h
os.makedirs('pdf', exist_ok=True)

def img(*names, cap=''):
    tags = ''.join(f'<img src="../assets/shots/{n}.png" alt="">' for n in names)
    return f'<figure class="shots">{tags}{f"<figcaption>{h.escape(cap)}</figcaption>" if cap else ""}</figure>'

def wide(name, cap=''):
    return f'<figure class="wide"><img src="../assets/shots/{name}.png" alt="">{f"<figcaption>{h.escape(cap)}</figcaption>" if cap else ""}</figure>'

def sec(title, *parts):
    body = ''
    for p in parts:
        if isinstance(p, list): body += '<ul>' + ''.join(f'<li>{x}</li>' for x in p) + '</ul>'
        elif p.startswith('<'): body += p
        else: body += f'<p>{p}</p>'
    return f'<section><h2>{title}</h2>{body}</section>'

def steps(*xs): return '<ol class="steps">' + ''.join(f'<li>{x}</li>' for x in xs) + '</ol>'
def note(x, tone='info'): return f'<div class="note {tone}">{x}</div>'

CARD = ('<div class="zcard"><div class="l"><h3>Main Warehouse<br>Team A</h3><div class="who"><b>Counter 1</b>Sam Carter</div><div class="pins">'
        '<div class="pin"><small>TEAM PIN</small><span>7542</span></div><div class="pin"><small>PERSONAL PIN</small><span>••••</span></div></div></div>'
        '<div class="r"><img src="../assets/qr-demo.svg" alt=""><small>SCAN TO LOG IN</small></div></div>')

WHY = sec('Why we count',
  'A stock count is an essential control that helps ensure the stock recorded in our systems reflects the stock physically held in the warehouse.',
  'All stock must be counted:', ['Warehouse stock, on shelves and pallets', 'Fresh stock in fridges', 'Spare parts'],
  'An accurate count helps us identify discrepancies and ensure that our records are as reliable as possible.')

METHOD = sec('The counting method: a blind count',
  'Each team has <b>Counter 1</b>, <b>Counter 2</b> and an <b>Independent Counter</b>. Counters 1 and 2 count their assigned area separately, without seeing each other\'s results.',
  'To reduce contact and conversation, they work in opposite directions: Counter 1 from point A to point B, Counter 2 from point B to point A.',
  ['<b>Match</b>: the quantity is accepted.', '<b>Difference</b>: the team recounts the item together and the Independent Counter enters the agreed quantity.'])

NEED = sec('What you need',
  'A mobile phone with internet access. If you do not have internet access, BDS will provide a connection or a suitable device.',
  'Before the count you receive a card with a QR code, a Team PIN and a Personal PIN (example below, not a real card).', CARD,
  note('<b>Keep your Personal PIN private.</b> It identifies you and is needed to exclude a count and to sign at the end. Never share it.', 'alert'))

LOGIN = sec('Logging in',
  steps('Scan the QR code on your card.', 'Enter your <b>Team PIN</b> (the screen calls it "Team Code").', 'Enter your <b>Personal PIN</b> ("Your PIN") and press <b>Log In</b>.',
        'You see the screen for your role. Before the Administrator starts the count, it says "Not started": wait.'),
  img('08-login-counter-1-1-login-empty', '08-login-counter-1-2-login-filled', '08-login-counter-1-3-waiting', cap='Log in, then wait for the start.'))

BPU = sec('Product labels and BPU',
  'Most products have a label with the brand code, the <b>case units</b>, the location (BIN) and the product name. Case units is the BPU (Brand Purchase Unit): how many individual units are in one case.',
  'Example: brand code <b>6323</b>, Coca-Cola Can Tall 330ml. Case units (BPU) 24 = 24 cans per case. A full pallet = 117 cases. Instead of entering 117 cases you can enter <b>1 pallet</b>: the app knows the pallet size.',
  img('09-bpu-counter-1-1-form', '09-bpu-counter-1-2-one-pallet', cap='The product screen shows BPU and pallet size.'))

SEARCH = sec('Searching for a product',
  'Use the search bar. Search by brand code, by all or part of the product name, or by location (BIN). Results can include active and inactive products: inactive ones are marked "Inactive" and must still be counted if you find them.',
  note('Check the brand code and product name before entering the quantity.', 'warn'),
  img('10-search-counter-1-1-code', '10-search-counter-1-2-name', '10-search-counter-1-3-bin', cap='By code, by name, by location.'))

ENTER = sec('Entering a count',
  'Select the product and enter what you counted. Depending on the product you can use Pallets, Cases and Units, and you can use more than one field in the same count.',
  'Example: one full pallet, two extra cases and three loose units: Pallets 1, Cases 2, Units 3. Check and press <b>Confirm Count</b>. If you search for the product again, it shows <b>Already counted</b>.',
  note('<b>Zero is a valid count.</b> If a product is not found in its location, enter 0: it confirms you checked the location and the product was not there. A blank is not a count.'),
  img('11-enter-counter-1-1-filled', '11-enter-counter-1-2-saved', '11-enter-counter-1-3-already'))

UNEXPECTED = sec('Stock in an unexpected location',
  'A product may be in an unexpected place, for example a case of Coca-Cola in the snacks aisle. If it is physically in your assigned area, count it as normal.',
  'Do not enter another team\'s area to count their stock. At the end, quantities of the same product from different areas are brought together.')

ADD = sec('Adding to an existing count',
  'Found more of the same product elsewhere in your area? Do not change your first entry. Search, select the product (even if marked Already counted), choose <b>Add to Count</b>, enter the extra quantity and press <b>Confirm Addition</b>. The app shows the new total.',
  img('13-add-counter-1-1-choice', '13-add-counter-1-2-add', cap='Previous 1p 2c 3u + 1 case = 120 cases + 3 units.'))

EDIT = sec('Editing a count',
  'Typed one unit instead of one case? Search the product and select <b>Edit Count</b>. If there is more than one entry, the app asks "Which count do you want to edit?": use the quantity and time to pick the right one. Enter the correct quantity and press <b>Save Edit</b>.',
  note('Editing changes an existing entry. It does not add a new quantity.'),
  img('14-edit-counter-1-1-which', '14-edit-counter-1-2-fixed'))

EXCLUDE = sec('Excluding a count (wrong product)',
  'Recorded cans against the bottles by mistake? Search the wrong product, select <b>Edit Count</b> and the entry, then press and hold <b>Hold to exclude</b> for 4 seconds. Read the warning, enter your Personal PIN and press <b>Exclude count</b>. Then record the quantity against the correct product.',
  note('Every exclusion stays recorded for audit, with who did it and when.'),
  img('15-exclude-counter-1-1-edit', '15-exclude-counter-1-3-warning', '15-exclude-counter-1-5-done'))

WEIGHT = sec('Counting by weight',
  'Some products, mainly on the picking line, can be counted by weight. Select the product and choose <b>Count by Weight</b>.',
  steps('<b>Boxes on scale</b>: the number of grey boxes on the scale.', '<b>Gross weight (g)</b>: the weight shown on the scale.',
        'The app deducts the grey boxes and calculates the units. Example: 6,870 g − 3 × 640 g = 4,950 g ÷ 165 g = 30 units.',
        '<b>Full Cases (visually confirmed)</b>: add whole cases you have seen.', 'More than one batch? <b>+ Add another weighing</b>.'),
  'The result is shown in cases and units before you confirm.',
  img('16-weight-counter-1-1-mode', '16-weight-counter-1-2-first', '16-weight-counter-1-3-second'))

TOL = sec('Weight tolerance: 2%',
  'Between the two counters there is an accepted tolerance of 2% for weighed products. Inside it, the app shows "Within weight tolerance" and the Independent Counter can use one of the counts or reconcile the item. Still weigh carefully and check the number of boxes.')

FINISH = sec('Finishing your count',
  steps('Count every item in your area and review your work.', 'Press and hold <b>Hold to finish</b> for 4 seconds, then confirm.', 'Tell your Independent Counter you have finished. Your count is locked until they answer.',
        'If the request is rejected, the Independent Counter tells you why: correct the count and hold to finish again.'),
  img('18-finish-counter-1-1-before', '18-finish-counter-1-3-confirm', '18-finish-counter-1-4-waiting', '18-finish-counter-1-5-rejected'))

def sign(role_line):
    return sec('Signing', 'After the Administrator accepts the team\'s count, each person signs on their own phone with their Personal PIN. The signing window opens by itself when it is your turn. Counters 1 and 2 sign first; the Independent Counter signs last; then the Administrator closes the team.' + role_line,
               img('22-sign-counter-1-1-counter-popup', '22-sign-counter-1-1-counter-signed', '22-sign-independent-3-all-signed'))

ABSENT = sec('If someone has to leave early',
  ['A <b>counter</b> leaves before signing: the Independent Counter presses <b>Absent</b> next to the counter, writes the reason and confirms with the Independent Counter\'s own Personal PIN.',
   'The <b>Independent Counter</b> leaves: an Administrator marks the absence, and a counter who is present confirms it as a witness with their Personal PIN (<b>Witness by counter PIN</b>).'],
  'Every absence is recorded with the team\'s count.', img('23-absent-independent-1-panel', '23-absent-independent-2-form'))

CLOSE = sec('Consolidation',
  'When every team has completed its count, signed and been accepted, the results are consolidated and the count and audit files are available to the Administrators.')

COUNTER_ROLE = sec('Your role: Counter 1 or Counter 2',
  ['Count the stock in your assigned area independently and enter it in the app.', 'Stay within your assigned area.',
   'Follow a clear, consistent route (for example left to right) so nothing is missed.',
   'Count every item that has a brand code in the system, active or inactive, whatever the quantity.',
   'Use the right units: pallets, cases and units, depending on the product.',
   'Unsure? Ask your Independent Counter or an Administrator. Do not discuss your count with the other counter.',
   'No calculator is provided: use the calculator on your own mobile phone, for example for cases per layer or per pallet.'])

IND_ROLE = sec('Your role: Independent Counter',
  'An active role: oversee and support the team throughout the count.',
  ['Monitor the count and answer questions.', 'Carry out your own checks that products are counted correctly.', 'Review Counter 1 and Counter 2 completion requests: accept or reject.',
   'Lead reconciliation and enter the agreed final quantities.', 'Submit the team\'s count to an Administrator.'],
  'Your screen shows both counters\' quantities live. A difference during counting is only an alert. You can search products, but initial counts are entered only by the counters.',
  img('05-independent-independent-1-live'))

REVIEW = sec('Reviewing completion requests',
  'Before accepting, consider whether the area has been fully counted and whether anything still needs attention. Missed a product? <b>Reject</b> and ask the counter to record it. Satisfied? <b>Accept</b>.',
  img('19-review-independent-1-request', '18-finish-counter-1-5-rejected', cap='Your screen, and the counter\'s screen after a rejection.'))

RECON = sec('Reconciliation',
  'When both requests are accepted, the app lists the items whose counts differ (for example Counter 1: 5 cases, Counter 2: 6 cases). Bring the team together, recount, and enter the agreed quantity with <b>Enter reconciled count</b>. Both counters may be wrong: enter what you checked. This becomes the official count. Original counts are never erased.',
  'For weighed items within 2% you can use one of the counts or reconcile. Zero is a valid reconciled count when the team confirms the product is not in the location.',
  img('20-reconcile-independent-1-comparison', '20-reconcile-independent-2-form', '20-reconcile-independent-3-reconciled', '17-tolerance-independent-1-tolerance'))

SUBMIT = sec('Submitting to the Administrator',
  'When every item is resolved, press and hold <b>Hold to submit to admin</b>. The Administrator accepts the result or returns specific items for a recount. Returned items: recount them with the team, enter the results and submit again.',
  img('21-submit-independent-1-submit', '21-submit-independent-2-sealed'))

ADMIN_ROLE = sec('Your role: Administrator',
  ['Authorise the start: <b>Start session count</b> on the session\'s teams page. Before that, team logins show "Not started".',
   'Support teams with system or stock-related questions and manage technical issues.',
   'Follow every team live: counts, differences and phase.',
   'Review each submitted team count: <b>Accept result</b>, or <b>Return</b> specific items for a recount.',
   'Close each team after the signatures (<b>Confirm and close team</b>), then close the count.',
   'Analyse and consolidate the results, make the necessary notes and corrections, and prepare the final figures for upload.'],
  wide('06-admins-admin-live-count', 'Live view of the session.'))

ADMIN_FLOW = sec('The team flow you oversee',
  steps('Counters log in with Team PIN and Personal PIN and wait for your start.', 'Counters count blind; the Independent Counter monitors live.',
        'Each counter holds to finish; the Independent Counter accepts or rejects.', 'The Independent Counter reconciles differences (2% tolerance for weighed items) and submits to you.',
        'You accept the result or return items for a recount.', 'Everyone signs with their Personal PIN: counters first, the Independent last.', 'You close the team. Its result can no longer change.'),
  wide('21-submit-admin-admin-review', 'A team result waiting for your review.'))

ADMIN_ABSENT = sec('Absences',
  ['A counter who leaves early is marked Absent by the Independent Counter, with the reason and the Independent\'s PIN.',
   'Only an Administrator can mark the Independent Counter as absent; a counter who is present then witnesses it with their Personal PIN.'],
  'Every absence is recorded with the team\'s count.')

ADMIN_CLOSE = sec('Consolidation and files',
  'When every team is closed, the results are consolidated into one final count for the warehouse. Products that no team counted must be acknowledged before the count is closed. The count file and the Audit Count file (every count, change, exclusion, decision and signature, with who and when) are then available for download.',
  wide('24-close-admin-1-closed', 'Count closed: consolidated results and files.'))

INTRO = lambda who: (f'<header><div class="k">Annual Stock Count 2026 · CCH Main Warehouse | BDS</div><h1>Briefing for {who}</h1>'
                     '<p class="lead">How the count works and how to use the Count Stock app. Screens are examples from a test session with fictitious data.</p></header>')

def logo(name, label):
    # Use assets/cover/<name>.(svg|png|jpg) when downloaded; otherwise a plain text name (no logo artwork invented).
    for ext in ('svg', 'png', 'jpg'):
        if os.path.exists(f'assets/cover/{name}.{ext}'):
            return f'<img src="../assets/cover/{name}.{ext}" alt="{h.escape(label)} logo">'
    return f'<span class="wordmark">{h.escape(label)}</span>'

def cover(role):
    photo = next((f'../assets/cover/photo.{e}' for e in ('jpg', 'png', 'webp') if os.path.exists(f'assets/cover/photo.{e}')), '')
    band_style = f' style="background-image: linear-gradient(rgba(27,53,71,.55), rgba(27,53,71,.85)), url(\'{photo}\')"' if photo else ''
    return (f'<section class="cover"><div class="band"{band_style}>'
            '<div class="k">CCH Main Warehouse</div>'
            '<h1>Annual Stock Count 2026</h1>'
            f'<div class="sub"><b>Briefing</b><span>{h.escape(role)}</span></div></div>'
            f'<div class="logos">{logo("bds", "BDS Vending Solutions")}{logo("cch", "Coca-Cola HBC Ireland")}</div></section>')

DOCS = {
  'Briefing - Counters 1 and 2': cover('for Counters 1 and 2') + INTRO('Counters 1 and 2') + WHY + METHOD + COUNTER_ROLE + NEED + LOGIN + BPU + SEARCH + ENTER + UNEXPECTED + ADD + EDIT + EXCLUDE + WEIGHT + TOL + FINISH + sign(' Wait for the signing window after the Administrator accepts.') + ABSENT + CLOSE,
  'Briefing - Independent Counter': cover('for the Independent Counter') + INTRO('the Independent Counter') + WHY + METHOD + IND_ROLE + NEED + LOGIN + BPU + SEARCH + REVIEW + RECON + TOL + SUBMIT + sign(' You sign after both counters.') + ABSENT + CLOSE,
  'Briefing - Administrator': cover('for Administrators') + INTRO('Administrators') + WHY + METHOD + ADMIN_ROLE + ADMIN_FLOW + TOL + ADMIN_ABSENT + ADMIN_CLOSE,
}

CSS = open('pdf.css').read()
for title, body in DOCS.items():
    open(f'pdf/{title}.html', 'w').write(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{body}'
                                         '<footer>Questions on the day: ask your Independent Counter or an Administrator.</footer></body></html>')
    print('pdf/' + title + '.html')
