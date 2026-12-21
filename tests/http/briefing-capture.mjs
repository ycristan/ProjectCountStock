// Screens for the briefing video (Yuri, 08/12; v4 script 21/12): one team (2 counters + Independent) and the admin.
// Runs the real app on a disposable Supabase with synthetic English data and saves sharp screenshots
// (phones at 2x) of every step the video shows, plus one video per device. Disposable runner only.
// Output: VIDEO_DIR/shots/<scene>-<device>-<step>.png and VIDEO_DIR/raw/<device>/*.webm.
import assert from 'node:assert/strict'
import { mkdirSync, writeFileSync } from 'node:fs'
import { randomUUID } from 'node:crypto'
import { setTimeout as delay } from 'node:timers/promises'
import { createClient } from '@supabase/supabase-js'
import { LAPTOP, PHONE, all, base, checked, confirmInApp, disposableSupabase, failureShots, hold, options, startApp, until } from './multi-device.mjs'

const videoDir = process.env.VIDEO_DIR
assert.ok(videoDir, 'VIDEO_DIR required')
const shotsDir = videoDir + '/shots'
mkdirSync(shotsDir, { recursive: true })
const { status, db } = disposableSupabase()

const wh = checked(await db.from('warehouses').select('id').eq('name_key', 'main').maybeSingle()) ?? checked(await db.from('warehouses').insert({ name: 'MAIN' }).select('id').single())
// Synthetic products for the v4 script (Yuri, 21/12): 6323 is the script's own example.
const P = (code, name, bpu, pallet, weight, active = true) =>
  ({ brand_code: code, brand_name: name, bpu, pallet_size: pallet, weight_avg: weight, brand_active: active, warehouse_id: wh.id, category: 'Demo', category1: 'Demo' })
checked(await db.from('inventory_items').insert([
  P('6323', 'Coca-Cola Can Tall 330ml', 24, 117, 0), P('6324', 'Coca-Cola Bottle 500ml', 24, 80, 0),
  P('6301', 'Coca-Cola Can 150ml', 24, 150, 0, false), P('6410', 'Sprite Can 330ml', 24, 117, 0),
  P('6500', 'Schweppes Tonic 200ml', 24, 90, 0), P('7001', 'Fruit Gums Bag 160g', 12, 60, 165),
  P('8001', 'Water Filter (spare part)', 1, 0, 0),
]))
for (const [code, bin] of [['6323', 'A-01-02'], ['6324', 'A-01-03'], ['6410', 'A-02-01']])
  await db.from('item_bin_locations').insert({ brand_code: code, bin_location: bin, warehouse_id: wh.id }).then(r => r.error && db.from('item_bin_locations').insert({ brand_code: code, bin_location: bin }))
checked(await db.from('app_settings').update({ default_box_tare_g: 640 }).eq('id', 1).select('id'))
const email = 'briefing-admin-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin' } })).user
checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))

const { browser, stop, lastLog } = await startApp(status)
const devices = []
const open = async (label, size, scale) => {
  const context = await browser.newContext({ viewport: size, deviceScaleFactor: scale })
  const p = await context.newPage(); p.setDefaultTimeout(60000)
  const x = { label, context, p, scale }; devices.push(x); return x
}
const slow = () => delay(Number(process.env.VIDEO_PACE_MS ?? 600))
// marks: { name: locator } — where each element sits in the shot, in shot pixels, so the video can point at it.
const boxes = {}
const shot = async (x, scene, step, full = false, marks = {}) => {
  await slow()
  const name = scene + '-' + x.label.toLowerCase().replace(/ /g, '-') + '-' + step
  const top = full ? await x.p.evaluate(() => scrollY) : 0 // a full-page shot starts at the top of the page
  boxes[name] = {}
  for (const [key, locator] of Object.entries(marks)) {
    const b = await locator.first().boundingBox()
    if (b) boxes[name][key] = [b.x, b.y + top, b.width, b.height].map(v => Math.round(v * x.scale))
  }
  await x.p.screenshot({ path: shotsDir + '/' + name + '.png', fullPage: full })
}
let stage = 'start'
const phase = async (name, work) => { stage = name; await work(); console.log('DONE: ' + name) }

try {
  const admin = await open('Admin', LAPTOP, 1.5)
  const c1 = await open('Counter 1', PHONE, 2), c2 = await open('Counter 2', PHONE, 2), ind = await open('Independent', PHONE, 2)
  await all(devices, x => x.p.goto(base + '/login'))
  let session, team, plan

  await phase('admin creates the session, and the team', async () => {
    const p = admin.p
    await p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await p.locator('[name="email"]').fill(email); await p.locator('[name="password"]').fill(password)
    await p.getByRole('button', { name: 'Log In', exact: true }).click(); await p.waitForURL(base + '/admin')
    await p.goto(base + '/admin/sessao/team')
    await p.locator('[name="title"]').fill('Stock Take - Main Warehouse')
    await p.locator('select[name="warehouse_id"]').selectOption({ label: 'Main' })
    await p.locator('[name="num_equipes"]').fill('1')
    await p.getByRole('button', { name: 'Create Session', exact: true }).click()
    await p.waitForURL(/\/admin\/sessao\/[0-9a-f-]+\/equipes/)
    session = p.url().match(/sessao\/([0-9a-f-]+)\//)[1]
    await p.locator('[name="team_0_name"]').fill('Team A')
    for (const [j, name] of ['Sam Carter', 'Jordan Lee', 'Taylor Reed'].entries()) await p.locator('[name="team_0_member_' + j + '"]').fill(name)
    await p.getByRole('button', { name: 'Create Teams and Generate Logins', exact: true }).click()
    await p.getByRole('heading', { name: 'Logins Generated', exact: true }).waitFor()
    await shot(admin, '06-admins', 'logins')
  })
  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email, password }))
  plan = checked(await reader.rpc('read_team_setup', { p_session: session })).plan[0]
  team = checked(await db.from('teams').select('id').eq('session_id', session).single()).id
  const who = name => plan.members.find(m => m.name === name)
  for (const [x, name] of [[c1, 'Sam Carter'], [c2, 'Jordan Lee'], [ind, 'Taylor Reed']]) Object.assign(x, { name, pin: who(name).pin })

  await phase('everyone signs in and waits', async () => {
    await shot(c1, '08-login', '1-login-empty', false, { teamPin: c1.p.locator('[name="team_pin"]'), userPin: c1.p.locator('[name="user_pin"]') })
    await all([c1, c2, ind], async x => {
      await x.p.locator('[name="team_pin"]').fill(plan.pin); await x.p.locator('[name="user_pin"]').fill(x.pin)
    })
    await shot(c1, '08-login', '2-login-filled', false, { login: c1.p.getByRole('button', { name: 'Log In', exact: true }) })
    await all([c1, c2, ind], async x => {
      await x.p.getByRole('button', { name: 'Log In', exact: true }).click(); await x.p.waitForURL(base + '/team')
      await x.p.goto(base + '/team/' + team); await x.p.locator('[data-phase="setup"]').waitFor()
    })
    await shot(c1, '08-login', '3-waiting')
  })

  await phase('admin starts the count', async () => {
    await admin.p.goto(base + '/admin/sessao/' + session + '/equipes')
    await admin.p.getByRole('button', { name: 'Start session count', exact: true }).click(); await confirmInApp(admin.p)
    await all([c1, c2, ind], x => until(async () => (await x.p.locator('[data-phase="counting"]').count()) === 1, x.label + ' counting'))
    await admin.p.goto(base + '/admin/sessao/' + session + '/ao-vivo')
    await shot(c1, '08-login', '4-counting', false, { search: c1.p.getByRole('textbox', { name: 'Find product' }), blind: c1.p.getByText('Blind count: you only see your own quantities.') })
  })

  const find = x => x.p.getByRole('textbox', { name: 'Find product' })
  const pick = async (x, code) => {
    await find(x).fill(code)
    await x.p.getByRole('button').filter({ hasText: code }).first().click()
  }
  const fill = async (x, fields) => { const inputs = x.p.locator('input[type="number"]'); for (const [i, v] of fields) await inputs.nth(i).fill(String(v)) }
  const save = async (x, label = /^Confirm (Count|Addition)$|^Save Edit$/) => {
    await x.p.getByRole('button', { name: label }).click()
    await x.p.getByRole('button', { name: 'Count next product', exact: true }).waitFor()
  }
  const next = async x => {
    await x.p.getByRole('button', { name: 'Count next product', exact: true }).click({ timeout: 1500 }).catch(() => {})
    await find(x).waitFor(); await delay(400)
  }
  const count = async (x, code, fields) => { await pick(x, code); await fill(x, fields); await save(x); await next(x) }
  const btn = (x, name) => x.p.getByRole('button', { name, exact: true })
  // The phone is short: bring the part the narration talks about to the top before each shot.
  const top = async loc => { await loc.first().evaluate(e => e.scrollIntoView({ block: 'start' })); await delay(300) }
  const toSearch = x => top(x.p.getByText('Search Item', { exact: true }))
  const toForm = x => top(x.p.getByRole('button', { name: 'Back to search', exact: true }).or(x.p.getByText('Back to search', { exact: true })))

  await phase('counter 1 searches, counts, adds, edits, excludes and weighs (filmed)', async () => {
    const p = c1.p
    await find(c1).fill('6323')
    await toSearch(c1)
    await shot(c1, '10-search', '1-code', false, { search: find(c1), result: p.getByRole('button').filter({ hasText: '6323' }) })
    await find(c1).fill('coca')
    await toSearch(c1)
    await shot(c1, '10-search', '2-name', false, { search: find(c1), inactive: p.getByText('Inactive', { exact: true }) })
    await find(c1).fill('A-01')
    await toSearch(c1)
    await shot(c1, '10-search', '3-bin', false, { search: find(c1) })
    await find(c1).fill('6323')
    await p.getByRole('button').filter({ hasText: '6323' }).first().click()
    await toForm(c1)
    await shot(c1, '09-bpu', '1-form', false, { info: p.getByText(/BPU 24/).first(), pallets: p.locator('input[type="number"]').nth(0) })
    await fill(c1, [[0, 1]])
    await toForm(c1)
    await shot(c1, '09-bpu', '2-one-pallet', false, { pallets: p.locator('input[type="number"]').nth(0) })
    await fill(c1, [[0, 1], [1, 2], [2, 3]])
    await toForm(c1)
    await shot(c1, '11-enter', '1-filled', false, { pallets: p.locator('input[type="number"]').nth(0), cases: p.locator('input[type="number"]').nth(1), units: p.locator('input[type="number"]').nth(2), confirm: btn(c1, 'Confirm Count') })
    await save(c1)
    await shot(c1, '11-enter', '2-saved')
    await next(c1)
    await find(c1).fill('6323')
    await toSearch(c1)
    await shot(c1, '11-enter', '3-already', false, { tag: p.getByText('Already counted').first() })
    await p.getByRole('button').filter({ hasText: '6323' }).first().click()
    await shot(c1, '13-add', '1-choice', false, { add: btn(c1, 'Add to Count'), edit: btn(c1, 'Edit Count') })
    await btn(c1, 'Add to Count').click()
    await fill(c1, [[1, 1]])
    await toForm(c1)
    await shot(c1, '13-add', '2-add', false, { cases: p.locator('input[type="number"]').nth(1), confirm: btn(c1, 'Confirm Addition') })
    await save(c1); await next(c1)
    // Edit: two counts of 6410, the second typed as 1 unit instead of 1 case.
    await count(c1, '6410', [[1, 2]])
    await pick(c1, '6410'); await btn(c1, 'Add to Count').click(); await fill(c1, [[2, 1]]); await save(c1); await next(c1)
    await pick(c1, '6410'); await btn(c1, 'Edit Count').click()
    await p.getByText('Which count do you want to edit?').waitFor()
    await shot(c1, '14-edit', '1-which', false, { list: p.getByText('Which count do you want to edit?'), second: p.getByRole('button').filter({ hasText: 'Count 2' }) })
    await p.getByRole('button').filter({ hasText: 'Count 2' }).click()
    await fill(c1, [[1, 1], [2, 0]])
    await toForm(c1)
    await shot(c1, '14-edit', '2-fixed', false, { cases: p.locator('input[type="number"]').nth(1), save: btn(c1, 'Save Edit') })
    await save(c1); await next(c1)
    // Exclude: cans recorded against the bottles by mistake.
    await count(c1, '6324', [[1, 3]])
    await pick(c1, '6324'); await btn(c1, 'Edit Count').click()
    await toForm(c1)
    await shot(c1, '15-exclude', '1-edit', false, { hold: btn(c1, 'Hold to exclude') })
    await btn(c1, 'Hold to exclude').focus(); await p.keyboard.down('Space')
    await delay(1500); await shot(c1, '15-exclude', '2-holding'); await delay(3000); await p.keyboard.up('Space')
    const popup = p.locator('dialog[open]')
    await popup.locator('input[type="password"]').waitFor()
    await shot(c1, '15-exclude', '3-warning', false, { pin: popup.locator('input[type="password"]'), exclude: popup.getByRole('button', { name: 'Exclude count', exact: true }) })
    await popup.locator('input[type="password"]').fill(c1.pin)
    await shot(c1, '15-exclude', '4-pin', false, { exclude: popup.getByRole('button', { name: 'Exclude count', exact: true }) })
    await popup.getByRole('button', { name: 'Exclude count', exact: true }).click()
    await find(c1).waitFor(); await shot(c1, '15-exclude', '5-done')
    // Weight: two weighings and two full cases seen.
    await pick(c1, '7001')
    await btn(c1, 'Count by Weight').click()
    await toForm(c1)
    await shot(c1, '16-weight', '1-mode', false, { mode: btn(c1, 'Count by Weight') })
    await p.locator('input[type="number"]').first().fill('3')
    await p.locator('input[type="text"]').first().fill('6870')
    await top(btn(c1, 'Count by Weight'))
    await shot(c1, '16-weight', '2-first', false, { boxes: p.locator('input[type="number"]').first(), gross: p.locator('input[type="text"]').first() })
    await btn(c1, '+ Add another weighing').click()
    await p.locator('input[type="number"]').nth(1).fill('1')
    await p.locator('input[type="text"]').nth(1).fill('2290')
    await btn(c1, 'One case more').click(); await btn(c1, 'One case more').click()
    await btn(c1, '+ Add another weighing').scrollIntoViewIfNeeded()
    await shot(c1, '16-weight', '3-second', false, { add: btn(c1, '+ Add another weighing'), full: btn(c1, 'One case more') })
    await save(c1); await next(c1)
    for (const [code, f] of [['6500', [[1, 5]]], ['8001', [[2, 4]]]]) await count(c1, code, f)
  })

  await phase('counter 2 counts; 6500 differs and 7001 is inside the weight tolerance', async () => {
    for (const [code, f] of [['6323', [[0, 1], [1, 3], [2, 3]]], ['6410', [[1, 3]]], ['6500', [[1, 6]]], ['8001', [[2, 4]]]]) await count(c2, code, f)
    await pick(c2, '7001'); await btn(c2, 'Count by Weight').click()
    await c2.p.locator('input[type="number"]').first().fill('4'); await c2.p.locator('input[type="text"]').first().fill('8995')
    await btn(c2, 'One case more').click(); await btn(c2, 'One case more').click()
    await save(c2); await next(c2)
  })

  await phase('Independent and admin watch live', async () => {
    await until(async () => (await ind.p.locator('tr[data-brand="6500"]').count()) === 1, 'live row')
    await shot(ind, '05-independent', '1-live')
    await shot(admin, '06-admins', 'live-count')
  })

  const finish = async x => {
    await hold(x.p, 'Hold to finish'); await confirmInApp(x.p)
    await x.p.getByText(/^Your count status: (Waiting for the Independent|Accepted)$/).waitFor()
  }
  await phase('Counter 1 holds to finish; the Independent rejects once, then accepts both', async () => {
    await shot(c1, '18-finish', '1-before', false, { hold: btn(c1, 'Hold to finish') })
    await btn(c1, 'Hold to finish').focus(); await c1.p.keyboard.down('Space')
    await delay(2200); await shot(c1, '18-finish', '2-holding'); await delay(2300); await c1.p.keyboard.up('Space')
    await c1.p.locator('dialog[open]').waitFor()
    await shot(c1, '18-finish', '3-confirm', false, { confirm: c1.p.locator('dialog[open] [data-confirm]') })
    await confirmInApp(c1.p)
    await c1.p.getByText(/^Your count status: Waiting for the Independent$/).waitFor()
    await shot(c1, '18-finish', '4-waiting')
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Reject', exact: true }).waitFor()
    await ind.p.locator('[data-member="1"]').scrollIntoViewIfNeeded()
    await shot(ind, '19-review', '1-request', false, { request: ind.p.locator('[data-member="1"]'), reject: ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Reject', exact: true }), accept: ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Accept', exact: true }) })
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Reject', exact: true }).click()
    await c1.p.getByText('Finish rejected', { exact: false }).first().waitFor()
    await shot(c1, '18-finish', '5-rejected')
    await finish(c1)
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Accept', exact: true }).click()
    await finish(c2)
    await ind.p.locator('[data-member="2"]').getByRole('button', { name: 'Accept', exact: true }).click()
    await ind.p.locator('[data-phase="reconciling"]').waitFor()
  })

  const row = code => ind.p.locator('tr[data-brand="' + code + '"]')
  await phase('Independent reconciles and submits', async () => {
    await ind.p.locator('tr[data-brand="7001"][data-result="Within weight tolerance"]').waitFor()
    await row('6500').scrollIntoViewIfNeeded()
    await shot(ind, '20-reconcile', '1-comparison', false, { row: row('6500'), enter: row('6500').getByRole('button', { name: 'Enter reconciled count', exact: true }) })
    await row('7001').scrollIntoViewIfNeeded()
    await shot(ind, '17-tolerance', '1-tolerance', false, { row: row('7001'), reconcile: row('7001').getByRole('button', { name: 'Reconcile', exact: true }) })
    await row('7001').getByRole('button', { name: /^Use / }).first().click()
    await ind.p.locator('tr[data-brand="7001"][data-result^="Using"]').waitFor()
    await row('6500').getByRole('button', { name: 'Enter reconciled count', exact: true }).click()
    await fill(ind, [[1, 6]])
    await shot(ind, '20-reconcile', '2-form', false, { cases: ind.p.locator('input[type="number"]').nth(1), confirm: btn(ind, 'Confirm Count') })
    await btn(ind, 'Confirm Count').click()
    await ind.p.locator('tr[data-brand="6500"][data-result^="Reconciled"]').waitFor()
    await row('6500').scrollIntoViewIfNeeded()
    await shot(ind, '20-reconcile', '3-reconciled', false, { row: row('6500') })
    await btn(ind, 'Hold to submit to admin').scrollIntoViewIfNeeded()
    await shot(ind, '21-submit', '1-submit', false, { hold: btn(ind, 'Hold to submit to admin') })
    await hold(ind.p, 'Hold to submit to admin'); await confirmInApp(ind.p)
    await ind.p.locator('[data-phase="admin_review"]').waitFor()
    await shot(ind, '21-submit', '2-sealed')
  })

  const sign = async (x, film) => {
    const block = x.p.locator('[data-participant="' + x.name + '"]')
    await block.getByRole('heading', { name: 'Sign: ' + x.name, exact: true }).waitFor()
    if (film) await shot(x, '22-sign', film + '-popup', false, { pin: block.locator('input[type="password"]') })
    await block.locator('input[type="password"]').fill(x.pin)
    if (film) await shot(x, '22-sign', film + '-pin', false, { confirm: block.getByRole('button', { name: 'Confirm signature', exact: true }) })
    await block.getByRole('button', { name: 'Confirm signature', exact: true }).click()
    await x.p.locator('[data-participant="' + x.name + '"][data-status="Signed by PIN"]').waitFor()
    if (film) await shot(x, '22-sign', film + '-signed')
  }
  await phase('admin accepts; Independent shows the absence form; everyone signs; admin closes', async () => {
    await admin.p.goto(base + '/team/' + team)
    await admin.p.locator('[data-phase="admin_review"]').waitFor()
    await shot(admin, '21-submit', 'admin-review', false, { accept: btn(admin, 'Accept result') })
    await btn(admin, 'Accept result').click(); await confirmInApp(admin.p)
    await all([c1, c2, ind], x => x.p.locator('[data-signing]').waitFor())
    const c2block = ind.p.locator('[data-participant="' + c2.name + '"]')
    await c2block.scrollIntoViewIfNeeded()
    await shot(ind, '23-absent', '1-panel', false, { absent: c2block.getByRole('button', { name: 'Absent', exact: true }) })
    await c2block.getByRole('button', { name: 'Absent', exact: true }).click()
    await c2block.locator('input:not([type="password"])').first().fill('Left early: family emergency')
    await shot(ind, '23-absent', '2-form', false, { record: c2block.getByRole('button', { name: 'Record absence', exact: true }) })
    await c2block.getByRole('button', { name: 'Cancel', exact: true }).click()
    await sign(c1, '1-counter'); await sign(c2)
    await sign(ind, '2-independent')
    await ind.p.getByText('All signatures received. Waiting for the admin to close the team.', { exact: true }).waitFor()
    await shot(ind, '22-sign', '3-all-signed')
    await btn(admin, 'Confirm and close team').click(); await confirmInApp(admin.p)
    await admin.p.waitForURL(base + '/admin/sessao/' + session + '/equipes')
    await admin.p.locator('[data-closing="ready"]').waitFor()
    await btn(admin, 'Acknowledge and close the count').click(); await confirmInApp(admin.p)
    await admin.p.locator('[data-closing="closed"]').waitFor()
    await shot(admin, '24-close', '1-closed', true)
    await admin.p.goto(base + '/admin/audit')
    await shot(admin, '24-close', '2-audit', true)
  })
  writeFileSync(shotsDir + '/boxes.json', JSON.stringify(boxes, null, 1))
  console.log('DONE: briefing screens in ' + shotsDir)
} catch (error) {
  console.error('Last server log lines:\n' + lastLog())
  await failureShots(devices)
  throw new Error('Briefing capture failed at: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0].replace(/\d{4}/g, '####'))
} finally {
  await Promise.all(devices.map(x => x.context.close()))
  await browser.close()
  stop()
}
