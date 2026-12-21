// Screens for the briefing video (Yuri, 08/12): one team (2 counters + Independent), admin, Auditor.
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
const P = (code, name, bpu, pallet, weight) =>
  ({ brand_code: code, brand_name: name, bpu, pallet_size: pallet, weight_avg: weight, brand_active: true, warehouse_id: wh.id, category: 'Demo', category1: 'Demo' })
checked(await db.from('inventory_items').insert([
  P('1001', 'Sparkling Water 500ml', 24, 80, 0), P('1002', 'Orange Juice 1L', 12, 60, 0),
  P('1003', 'Apple Juice 1L', 6, 100, 0), P('2001', 'Sliced Ham (weighed)', 8, 40, 500),
  P('3001', 'Water Filter (spare part)', 1, 0, 0), P('1004', 'Snack Bar Box', 30, 90, 0),
]))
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
  const auditor = await open('Auditor', LAPTOP, 1.5)
  await all(devices, x => x.p.goto(base + '/login'))
  let session, team, plan

  await phase('admin creates the session, the team and the Auditor access', async () => {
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
    await shot(admin, '13-admin', 'logins')
    await p.goto(base + '/admin/sessao/' + session + '/equipes')
    await p.getByRole('button', { name: 'Create Auditor access', exact: true }).click()
    await confirmInApp(p).catch(() => {})
    await p.getByRole('link', { name: 'Print card', exact: true }).waitFor()
    await p.goto(base + '/admin/sessao/' + session + '/imprimir')
    await shot(admin, '05-signin', 'print-cards', true)
  })
  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email, password }))
  plan = checked(await reader.rpc('read_team_setup', { p_session: session })).plan[0]
  team = checked(await db.from('teams').select('id').eq('session_id', session).single()).id
  const who = name => plan.members.find(m => m.name === name)
  for (const [x, name] of [[c1, 'Sam Carter'], [c2, 'Jordan Lee'], [ind, 'Taylor Reed']]) Object.assign(x, { name, pin: who(name).pin })
  const audit = checked(await db.from('session_auditors').select('team_code, pin').eq('session_id', session).is('revoked_at', null).single())

  await phase('everyone signs in and waits', async () => {
    await shot(c1, '05-signin', '1-login-empty', false, { teamPin: c1.p.locator('[name="team_pin"]'), userPin: c1.p.locator('[name="user_pin"]') })
    await all([c1, c2, ind], async x => {
      await x.p.locator('[name="team_pin"]').fill(plan.pin); await x.p.locator('[name="user_pin"]').fill(x.pin)
    })
    await shot(c1, '05-signin', '2-login-filled', false, { login: c1.p.getByRole('button', { name: 'Log In', exact: true }) })
    await all([c1, c2, ind], async x => {
      await x.p.getByRole('button', { name: 'Log In', exact: true }).click(); await x.p.waitForURL(base + '/team')
      await x.p.goto(base + '/team/' + team); await x.p.locator('[data-phase="setup"]').waitFor()
    })
    await shot(c1, '05-signin', '3-waiting')
    await auditor.p.locator('[name="team_pin"]').fill(audit.team_code); await auditor.p.locator('[name="user_pin"]').fill(audit.pin)
    await auditor.p.getByRole('button', { name: 'Log In', exact: true }).click(); await auditor.p.waitForURL(base + '/auditor')
  })

  await phase('admin starts the count', async () => {
    await admin.p.goto(base + '/admin/sessao/' + session + '/equipes')
    await admin.p.getByRole('button', { name: 'Start session count', exact: true }).click(); await confirmInApp(admin.p)
    await all([c1, c2, ind], x => until(async () => (await x.p.locator('[data-phase="counting"]').count()) === 1, x.label + ' counting'))
    await admin.p.goto(base + '/admin/sessao/' + session + '/ao-vivo')
    await shot(c1, '06-count', '1-counting', false, { search: c1.p.getByRole('textbox', { name: 'Find product' }), blind: c1.p.getByText('Blind count: you only see your own quantities.') })
  })

  const pick = async (x, code) => {
    await x.p.getByRole('textbox', { name: 'Find product' }).fill(code)
    await x.p.getByRole('button').filter({ hasText: code }).click()
  }
  const fill = async (x, fields) => { const inputs = x.p.locator('input[type="number"]'); for (const [i, v] of fields) await inputs.nth(i).fill(String(v)) }
  const save = async x => {
    await x.p.getByRole('button', { name: /^Confirm (Count|Addition)$/ }).click()
    await x.p.getByRole('button', { name: 'Count next product', exact: true }).waitFor()
  }
  const next = async x => {
    // The success screen returns to the search on its own after a moment.
    await x.p.getByRole('button', { name: 'Count next product', exact: true }).click({ timeout: 1500 }).catch(() => {})
    await x.p.getByRole('textbox', { name: 'Find product' }).waitFor(); await delay(400)
  }
  const count = async (x, code, fields) => { await pick(x, code); await fill(x, fields); await save(x); await next(x) }
  const byWeight = async (x, grams, film) => {
    await pick(x, '2001')
    await x.p.getByRole('button', { name: 'Count by Weight', exact: true }).click()
    await x.p.locator('input[type="number"]').first().fill('1')
    await x.p.locator('input[type="text"]').first().fill(String(grams))
    if (film) await shot(x, '06-count', '8-weight', false, { weight: x.p.getByRole('button', { name: 'Count by Weight', exact: true }) })
    await save(x); await next(x)
  }

  await phase('counters count; Counter 1 is filmed step by step', async () => {
    const p = c1.p
    await p.getByRole('textbox', { name: 'Find product' }).fill('1001')
    await shot(c1, '06-count', '2-search', false, { result: p.getByRole('button').filter({ hasText: '1001' }) })
    await p.getByRole('button').filter({ hasText: '1001' }).click()
    await shot(c1, '06-count', '3-form')
    await fill(c1, [[1, 5], [2, 3]])
    await shot(c1, '06-count', '4-filled', false, { inputs: p.locator('input[type="number"]').nth(0), confirm: p.getByRole('button', { name: 'Confirm Count', exact: true }) })
    await save(c1)
    await shot(c1, '06-count', '5-saved')
    await next(c1)
    await pick(c1, '1001')
    await shot(c1, '06-count', '6-add-or-edit', false, { add: p.getByRole('button', { name: 'Add to Count', exact: true }) })
    await p.getByRole('button', { name: 'Add to Count', exact: true }).click()
    await fill(c1, [[1, 1]])
    await shot(c1, '06-count', '7-add-more', false, { confirm: p.getByRole('button', { name: 'Confirm Addition', exact: true }) })
    await save(c1); await next(c1)
    await byWeight(c1, 10640, true)
    for (const [code, f] of [['1002', [[1, 10]]], ['1003', [[1, 7], [2, 2]]], ['3001', [[2, 15]]], ['1004', [[0, 1], [1, 2]]]]) await count(c1, code, f)
    for (const [code, f] of [['1001', [[1, 6], [2, 3]]], ['1002', [[1, 10]]], ['1003', [[1, 7], [2, 4]]], ['1004', [[0, 1], [1, 2]]]]) await count(c2, code, f)
    await byWeight(c2, 10140, false)
  })

  await phase('Independent, admin and Auditor watch live', async () => {
    await until(async () => (await ind.p.locator('tr[data-brand="1003"]').count()) === 1, 'live row')
    await shot(ind, '08-independent-live', '1-live')
    await shot(ind, '08-independent-live', '2-live-full', true)
    await shot(admin, '13-admin', 'live-count')
    await auditor.p.reload()
    await shot(auditor, '11-auditor', 'live')
  })

  const finish = async x => {
    await hold(x.p, 'Hold to finish'); await confirmInApp(x.p)
    await x.p.getByText(/^Your count status: (Waiting for the Independent|Accepted)$/).waitFor()
  }
  await phase('Counter 1 holds to finish; the Independent rejects once, then accepts both', async () => {
    await shot(c1, '07-hold', '1-before', false, { hold: c1.p.getByRole('button', { name: 'Hold to finish', exact: true }) })
    await c1.p.getByRole('button', { name: 'Hold to finish', exact: true }).focus(); await c1.p.keyboard.down('Space')
    await delay(2200); await shot(c1, '07-hold', '2-holding'); await delay(2300); await c1.p.keyboard.up('Space')
    await c1.p.locator('dialog[open]').waitFor()
    await shot(c1, '07-hold', '3-confirm', false, { confirm: c1.p.locator('dialog[open] [data-confirm]') })
    await confirmInApp(c1.p)
    await c1.p.getByText(/^Your count status: Waiting for the Independent$/).waitFor()
    await shot(c1, '07-hold', '4-waiting')
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Reject', exact: true }).waitFor()
    await shot(ind, '08-independent-live', '3-request', false, { request: ind.p.locator('[data-member="1"]') })
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Reject', exact: true }).click()
    await c1.p.getByText('Finish rejected', { exact: false }).first().waitFor()
    await shot(c1, '07-hold', '5-rejected')
    await finish(c1)
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Accept', exact: true }).click()
    await finish(c2)
    await ind.p.locator('[data-member="2"]').getByRole('button', { name: 'Accept', exact: true }).click()
    await ind.p.locator('[data-phase="reconciling"]').waitFor()
  })

  const row = code => ind.p.locator('tr[data-brand="' + code + '"]')
  await phase('Independent checks the differences and submits', async () => {
    await ind.p.locator('tr[data-brand="2001"][data-result="Within weight tolerance"]').waitFor()
    await shot(ind, '09-reconcile', '1-comparison', false, { enter: row('1003').getByRole('button', { name: 'Enter reconciled count', exact: true }) })
    await shot(ind, '09-reconcile', '2-comparison-full', true)
    await row('2001').getByRole('button', { name: 'Reconcile', exact: true }).scrollIntoViewIfNeeded()
    await shot(ind, '09-reconcile', '3-tolerance', false, { reconcile: row('2001').getByRole('button', { name: 'Reconcile', exact: true }), use: row('2001').getByRole('button', { name: 'Use 2+4', exact: true }) })
    await row('2001').getByRole('button', { name: 'Use 2+4', exact: true }).click()
    await ind.p.locator('tr[data-brand="2001"][data-result="Using 2+4"]').waitFor()
    for (const [code, fields, result] of [['1003', [[1, 7], [2, 3]], 'Reconciled 7+3'], ['3001', [[2, 15]], 'Reconciled 15+0']]) {
      await ind.p.locator('tr[data-brand="' + code + '"][data-result="Needs reconciliation"]').waitFor()
      await row(code).getByRole('button', { name: 'Enter reconciled count', exact: true }).click()
      await fill(ind, fields)
      if (code === '1003') await shot(ind, '09-reconcile', '4-reconcile-form')
      await ind.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
      await ind.p.locator('tr[data-brand="' + code + '"][data-result="' + result + '"]').waitFor()
      if (code === '1003') await shot(ind, '09-reconcile', '5-reconciled')
    }
    await shot(ind, '09-reconcile', '6-all-done', true)
    await shot(ind, '09-reconcile', '6b-submit', false, { hold: ind.p.getByRole('button', { name: 'Hold to submit to admin', exact: true }) })
    await ind.p.getByRole('button', { name: 'Hold to submit to admin', exact: true }).focus(); await ind.p.keyboard.down('Space')
    await delay(2200); await shot(ind, '09-reconcile', '7-holding'); await delay(2300); await ind.p.keyboard.up('Space')
    await confirmInApp(ind.p)
    await ind.p.locator('[data-phase="admin_review"]').waitFor()
    await shot(ind, '10-review-sign', '1-sealed')
  })

  const sign = async (x, film) => {
    const block = x.p.locator('[data-participant="' + x.name + '"]')
    if (film) { await block.scrollIntoViewIfNeeded(); await shot(x, '10-review-sign', film + '-sign', false, { sign: block.getByRole('button', { name: 'SIGN WITH PERSONAL PIN CODE', exact: true }) }) }
    await block.getByRole('button', { name: 'SIGN WITH PERSONAL PIN CODE', exact: true }).click()
    await block.locator('input[type="password"]').fill(x.pin)
    if (film) await shot(x, '10-review-sign', film + '-pin')
    await block.getByRole('button', { name: 'Confirm signature', exact: true }).click()
    await x.p.locator('[data-participant="' + x.name + '"][data-status="Signed by PIN"]').waitFor()
    if (film) await shot(x, '10-review-sign', film + '-signed')
  }
  await phase('admin accepts; everyone signs; admin closes the team and the count', async () => {
    await admin.p.goto(base + '/team/' + team)
    await admin.p.locator('[data-phase="admin_review"]').waitFor()
    await shot(admin, '10-review-sign', 'admin-review')
    await admin.p.getByRole('button', { name: 'Accept result', exact: true }).click(); await confirmInApp(admin.p)
    await all([c1, c2, ind], x => x.p.locator('[data-signing]').waitFor())
    await shot(ind, '10-review-sign', '2-independent-waits')
    await sign(c1, '3-counter'); await sign(c2)
    await sign(ind, '4-independent')
    await ind.p.getByText('All signatures received. Waiting for the admin to close the team.', { exact: true }).waitFor()
    await admin.p.getByRole('button', { name: 'Confirm and close team', exact: true }).waitFor()
    await shot(admin, '10-review-sign', 'admin-close')
    await admin.p.getByRole('button', { name: 'Confirm and close team', exact: true }).click(); await confirmInApp(admin.p)
    await admin.p.waitForURL(base + '/admin/sessao/' + session + '/equipes')
    await admin.p.locator('[data-closing="ready"]').waitFor()
    await shot(admin, '13-consolidated', '1-not-counted', true)
    await admin.p.getByRole('button', { name: 'Acknowledge and close the count', exact: true }).click(); await confirmInApp(admin.p)
    await admin.p.locator('[data-closing="closed"]').waitFor()
    await shot(admin, '13-consolidated', '2-closed', true)
    await admin.p.goto(base + '/admin/sessao/' + session + '/ao-vivo')
    await admin.p.locator('[data-team-card="Team A"][data-phase="closed"]').waitFor()
    await shot(admin, '13-consolidated', '3-live-closed')
    const auditFile = await admin.p.request.get(base + '/api/sessao/' + session + '/audit-export')
    assert.equal(auditFile.status(), 200)
    writeFileSync(shotsDir + '/audit-count.xlsx', Buffer.from(await auditFile.body())) // synthetic session only
    await admin.p.goto(base + '/admin/audit')
    await shot(admin, '12-audit', 'audit-count', true)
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
