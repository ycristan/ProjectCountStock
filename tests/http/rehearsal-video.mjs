// The TESTE rehearsal briefing (30/11-03/12) played by the agent on four screens: admin laptop,
// Counter 1, Counter 2 and the Independent, each in an isolated browser context. Same products,
// pack sizes, weights and 640 g box tare as production TESTE, in a disposable database.
// Checks every expected result of the briefing. VIDEO_DIR set: one video per screen + rehearsal.mp4.
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { createClient } from '@supabase/supabase-js'
import * as XLSX from 'xlsx'
import { LAPTOP, PHONE, all, assertButtonsLookLikeButtons, assertNothingFloats, base, checked, composeGrid, confirmInApp, disposableSupabase, failureShots, hold,
  openDevices, options, pace, startApp, until } from './multi-device.mjs'

const { status, db } = disposableSupabase()
const videoDir = process.env.VIDEO_DIR
const wh = checked(await db.from('warehouses').insert({ name: 'TESTE' }).select('id').single())
const P = (code, name, bpu, pallet, weight, active = true) =>
  ({ brand_code: code, brand_name: name, bpu, pallet_size: pallet, weight_avg: weight, brand_active: active, warehouse_id: wh.id, category: 'Test', category1: 'Test' })
checked(await db.from('inventory_items').insert([
  P('TESTE-001', 'Teste Lata 330ml (normal)', 24, 80, 0), P('TESTE-002', 'Teste Garrafa 500ml (normal)', 12, 60, 0),
  P('TESTE-003', 'Teste Suco 1L (normal)', 6, 100, 0), P('TESTE-004', 'Teste Queijo (peso 250g)', 10, 50, 3.25),
  P('TESTE-005', 'Teste Presunto (peso 500g)', 8, 40, 500), P('TESTE-006', 'Teste Salame (peso 120g)', 20, 0, 120),
  P('TESTE-007', 'Teste Unidade avulsa (BPU 1)', 1, 0, 0), P('TESTE-008', 'Teste Peca unica (BPU 1)', 1, 0, 0),
  P('TESTE-009', 'Teste Avulso com peso (BPU 1, 300g)', 1, 0, 300), P('TESTE-010', 'Teste Snack (normal)', 30, 90, 0),
  P('TESTE-011', 'Teste Nao contar (ativo)', 10, 50, 0), P('TESTE-012', 'Teste Inativo', 10, 50, 0, false),
]))
checked(await db.from('app_settings').update({ default_box_tare_g: 640 }).eq('id', 1).select('id'))
const email = 'rehearsal-admin-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin' } })).user
checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))

const { browser, stop, lastLog } = await startApp(status)
const serverErrors = []
let stage = 'start', admin, c1, c2, ind
const phase = async (name, work) => { stage = name; await work(); console.log('PASS: ' + name) }
const count = async (c, code, fields) => {
  await c.p.getByRole('textbox', { name: 'Find product' }).fill(code)
  await c.p.getByRole('button').filter({ hasText: code }).click()
  const inputs = c.p.locator('input[type="number"]')
  for (const [i, v] of fields) await inputs.nth(i).fill(String(v))
  await pace()
  await c.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
  await c.p.getByRole('button', { name: 'Count next product', exact: true }).click()
}
const byWeight = async (c, grams) => {
  await c.p.getByRole('textbox', { name: 'Find product' }).fill('TESTE-005')
  await c.p.getByRole('button').filter({ hasText: 'TESTE-005' }).click()
  await c.p.getByRole('button', { name: 'Count by Weight', exact: true }).click()
  await c.p.locator('input[type="number"]').first().fill('1')
  await c.p.locator('input[type="text"]').first().fill(String(grams))
  await pace()
  await c.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
  await c.p.getByRole('button', { name: 'Count next product', exact: true }).click()
}
const finish = async c => {
  await hold(c.p, 'Hold to finish'); await confirmInApp(c.p)
  await c.p.getByText(/^Your count status: (Waiting for the Independent|Accepted)$/).waitFor()
}
const row = code => ind.p.locator('tr[data-brand="' + code + '"]')
const sign = async x => {
  await assertButtonsLookLikeButtons(x.p, x.name + ' signing')
  // Signing opens by itself as a pop-up in front of the screen (Yuri, 18/12): no scrolling, no button to find.
  const popup = x.p.locator('dialog[open]')
  await popup.getByRole('heading', { name: 'Sign: ' + x.name, exact: true }).waitFor()
  await popup.locator('input[type="password"]').fill(x.pin)
  assert.ok(await popup.locator('input[type="password"]').evaluate(i => { const r = i.getBoundingClientRect(); return r.top >= 0 && r.bottom <= innerHeight }),
    x.name + ': PIN visible without scrolling')
  await pace()
  await popup.getByRole('button', { name: 'Confirm signature', exact: true }).click()
  await x.p.locator('[data-participant="' + x.name + '"][data-status="Signed by PIN"]').waitFor()
}
try {
  ;[admin, c1, c2, ind] = await openDevices(browser, [['Admin', LAPTOP], ['Counter 1', PHONE], ['Counter 2', PHONE], ['Independent', PHONE]],
    videoDir, serverErrors)
  await all([admin, c1, c2, ind], x => x.p.goto(base + '/login'))
  let session, team
  await phase('Admin 1-2: new team session "Rehearsal 02/12" in TESTE, one team, logins', async () => {
    const p = admin.p
    await p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await p.locator('[name="email"]').fill(email); await p.locator('[name="password"]').fill(password)
    await p.getByRole('button', { name: 'Log In', exact: true }).click(); await p.waitForURL(base + '/admin')
    await p.goto(base + '/admin/sessao/team')
    await p.locator('[name="title"]').fill('Rehearsal 02/12')
    await p.locator('select[name="warehouse_id"]').selectOption({ label: 'TESTE' })
    await p.locator('[name="num_equipes"]').fill('1')
    await pace()
    await p.getByRole('button', { name: 'Create Session', exact: true }).click()
    await p.waitForURL(/\/admin\/sessao\/[0-9a-f-]+\/equipes/)
    session = p.url().match(/sessao\/([0-9a-f-]+)\//)[1]
    await p.locator('[name="team_0_name"]').fill('Team A')
    for (const [j, name] of ['Counter One', 'Counter Two', 'Independent Person'].entries()) await p.locator('[name="team_0_member_' + j + '"]').fill(name)
    await pace()
    await p.getByRole('button', { name: 'Create Teams and Generate Logins', exact: true }).click()
    await p.getByRole('heading', { name: 'Logins Generated', exact: true }).waitFor()
    assert.equal(checked(await db.from('count_sessions').select('box_tare_g').eq('id', session).single()).box_tare_g, 640)
  })
  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email, password }))
  const plan = checked(await reader.rpc('read_team_setup', { p_session: session })).plan[0]
  team = checked(await db.from('teams').select('id').eq('session_id', session).single()).id
  const who = name => plan.members.find(m => m.name === name)
  for (const [x, name, role] of [[c1, 'Counter One', 'counter'], [c2, 'Counter Two', 'counter'], [ind, 'Independent Person', 'independent']]) {
    assert.equal(who(name).role, role, name + ' role'); Object.assign(x, { name, pin: who(name).pin })
  }

  await phase('Everyone 1: log in with the card and wait on "Not started"', () => all([c1, c2, ind], async x => {
    await x.p.locator('[name="team_pin"]').fill(plan.pin); await x.p.locator('[name="user_pin"]').fill(x.pin)
    await pace()
    await x.p.getByRole('button', { name: 'Log In', exact: true }).click(); await x.p.waitForURL(base + '/team')
    await x.p.goto(base + '/team/' + team)
    await x.p.locator('[data-phase="setup"]').waitFor()
    assert.equal(await x.p.getByText(/Your count status/).count(), 0)
  }))

  await phase('Admin 4: "Start session count"; all phones switch to counting without a reload', async () => {
    await admin.p.goto(base + '/admin/sessao/' + session + '/equipes')
    await pace()
    await admin.p.getByRole('button', { name: 'Start session count', exact: true }).click(); await confirmInApp(admin.p)
    await admin.p.getByRole('status').filter({ hasText: 'Counting started for 1 team.' }).waitFor()
    await all([c1, c2, ind], x => until(async () => (await x.p.locator('[data-phase="counting"]').count()) === 1, x.label + ' counting'))
    await admin.p.goto(base + '/admin/sessao/' + session + '/ao-vivo')
  })

  await phase('Counter screen: search, list and buttons share the phone without covering each other', async () => {
    const p = c1.p, finishButton = p.getByRole('button', { name: 'Hold to finish', exact: true })
    const search = p.getByRole('textbox', { name: 'Find product' })
    await assertNothingFloats(p, 'empty search')
    assert.equal(await p.getByText(/Your count status|Blind count/).count(), 0, 'no status card while counting')
    assert.equal(await finishButton.count(), 1)
    await search.fill('teste')
    await p.getByRole('button').filter({ hasText: 'TESTE-010' }).waitFor()
    await assertNothingFloats(p, 'results')
    assert.equal(await finishButton.count(), 0, 'Finish never over the results')
    await p.evaluate(() => scrollTo(0, 0))
    const first = await p.getByRole('region', { name: 'Active products', exact: true }).getByRole('button').first().boundingBox()
    assert.ok(first.y + first.height <= 844 - 336, 'first result above an open keyboard, bottom at ' + Math.round(first.y + first.height))
    await pace()
    await p.getByRole('button').filter({ hasText: 'TESTE-005' }).click()
    await assertNothingFloats(p, 'count form')
    await p.getByRole('button', { name: 'Count by Weight', exact: true }).click()
    await assertNothingFloats(p, 'weight form')
    await pace()
    await p.getByRole('button', { name: 'Back to search', exact: true }).click()
    await search.fill('')
    await finishButton.waitFor()
  })

  await phase('Counters 3-4: the briefing quantities, at the same time', () => all([
    (async () => {
      for (const [code, f] of [['TESTE-001', [[1, 5], [2, 3]]], ['TESTE-002', [[1, 10], [2, 0]]], ['TESTE-003', [[1, 7], [2, 2]]],
        ['TESTE-007', [[2, 15]]], ['TESTE-008', [[2, 4]]], ['TESTE-010', [[0, 1], [1, 2], [2, 0]]]]) await count(c1, code, f)
      await byWeight(c1, 10640)
    })(),
    (async () => {
      for (const [code, f] of [['TESTE-001', [[1, 5], [2, 3]]], ['TESTE-002', [[1, 10], [2, 0]]], ['TESTE-003', [[1, 7], [2, 4]]],
        ['TESTE-008', [[2, 4]]], ['TESTE-010', [[0, 1], [1, 2], [2, 0]]]]) await count(c2, code, f)
      await byWeight(c2, 10140)
    })(),
  ], x => x))

  await phase('Independent 2: every count arrives live', async () => {
    const want = { 'TESTE-001': ['5+3', '5+3'], 'TESTE-003': ['7+2', '7+4'], 'TESTE-005': ['2+4', '2+3'], 'TESTE-007': ['15+0', 'Not counted'], 'TESTE-010': ['92+0', '92+0'] }
    for (const [code, values] of Object.entries(want)) await until(async () => JSON.stringify(await row(code).locator('td')
      .evaluateAll(tds => tds.slice(1, -1).map(td => td.textContent.trim()))) === JSON.stringify(values), 'live ' + code)
  })

  await phase('Finish: Independent rejects Counter 1 once, then accepts both', async () => {
    await finish(c1)
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Reject', exact: true }).click()
    await c1.p.getByText('Finish rejected', { exact: false }).first().waitFor()
    await pace()
    await finish(c1)
    await ind.p.locator('[data-member="1"]').getByRole('button', { name: 'Accept', exact: true }).click()
    await finish(c2)
    await ind.p.locator('[data-member="2"]').getByRole('button', { name: 'Accept', exact: true }).click()
    await ind.p.locator('[data-phase="reconciling"]').waitFor()
    await assertNothingFloats(ind.p, 'reconciling')
  })

  await phase('Independent 4: weight tolerance, two reconciliations, submit', async () => {
    await ind.p.locator('tr[data-brand="TESTE-005"][data-result="Within weight tolerance"]').waitFor()
    // Open items come first and equal products are hidden until asked for.
    assert.equal(await ind.p.locator('tr[data-result="Equal"]').count(), 0, 'equal products hidden by default')
    const rowsShown = await ind.p.locator('tr[data-brand]').evaluateAll(rows => rows.map(r => r.dataset.result))
    assert.ok(rowsShown.length > 0 && rowsShown.every(r => r !== 'Equal'), 'only differences listed')
    // Phone: every action button must be visible without scrolling sideways (the table used to hide them).
    const onScreen = async button => {
      const box = await button.boundingBox()
      assert.ok(box && box.x >= 0 && box.x + box.width <= PHONE.width, 'button inside the phone width')
      assert.ok(await ind.p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), 'no sideways page scroll')
    }
    await assertButtonsLookLikeButtons(ind.p, 'Independent reconciliation')
    for (const name of ['Use 2+4', 'Reconcile']) await onScreen(row('TESTE-005').getByRole('button', { name, exact: true }))
    if (videoDir) await ind.p.screenshot({ path: videoDir + '/independent-reconciliation-phone.png', fullPage: true })
    await row('TESTE-005').getByRole('button', { name: 'Use 2+4', exact: true }).click()
    await ind.p.locator('tr[data-brand="TESTE-005"][data-result="Using 2+4"]').waitFor()
    for (const [code, fields, result] of [['TESTE-003', [[1, 7], [2, 3]], 'Reconciled 7+3'], ['TESTE-007', [[2, 15]], 'Reconciled 15+0']]) {
      await ind.p.locator('tr[data-brand="' + code + '"][data-result="Needs reconciliation"]').waitFor()
      await onScreen(row(code).getByRole('button', { name: 'Enter reconciled count', exact: true }))
      if (videoDir && code === 'TESTE-003') await ind.p.screenshot({ path: videoDir + '/independent-reconciliation-button.png', fullPage: true })
      await row(code).getByRole('button', { name: 'Enter reconciled count', exact: true }).click()
      const inputs = ind.p.locator('input[type="number"]')
      for (const [i, v] of fields) await inputs.nth(i).fill(String(v))
      await pace()
      await ind.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
      await ind.p.locator('tr[data-brand="' + code + '"][data-result="' + result + '"]').waitFor()
    }
    await hold(ind.p, 'Hold to submit to admin'); await confirmInApp(ind.p)
  })

  await phase('Admin 6-7: returns TESTE-003, Independent recounts 7+2, admin accepts', async () => {
    await admin.p.goto(base + '/team/' + team)
    await admin.p.locator('[data-phase="admin_review"]').waitFor()
    await admin.p.getByRole('checkbox', { name: 'Recount TESTE-003', exact: true }).check()
    await pace()
    await admin.p.getByRole('button', { name: 'Return 1 selected for recount', exact: true }).click(); await confirmInApp(admin.p)
    await ind.p.locator('tr[data-brand="TESTE-003"][data-result="Recount requested"]').waitFor()
    assert.equal(await row('TESTE-001').getByRole('button').count(), 0, 'other products stay closed')
    await row('TESTE-003').getByRole('button', { name: 'Enter reconciled count', exact: true }).click()
    // A recount starts from an empty form: type every field, as the briefing says.
    await ind.p.locator('input[type="number"]').nth(1).fill('7'); await ind.p.locator('input[type="number"]').nth(2).fill('2')
    await pace()
    await ind.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
    await ind.p.locator('tr[data-brand="TESTE-003"][data-result="Recounted 7+2"]').waitFor()
    await hold(ind.p, 'Hold to submit to admin'); await confirmInApp(ind.p)
    await admin.p.locator('[data-phase="admin_review"]').waitFor()
    await admin.p.getByText(/Round 1: returned /).waitFor()
    await pace()
    await admin.p.getByRole('button', { name: 'Accept result', exact: true }).click(); await confirmInApp(admin.p)
    await all([c1, c2, ind], x => x.p.locator('[data-signing]').waitFor())
  })

  await phase('Signatures: counters on their own phones, Independent last; admin closes the team', async () => {
    await all([c1, c2], sign)
    await sign(ind)
    await ind.p.getByText('All signatures received. Waiting for the admin to close the team.', { exact: true }).waitFor()
    await pace()
    await admin.p.getByRole('button', { name: 'Confirm and close team', exact: true }).click(); await confirmInApp(admin.p)
    await admin.p.waitForURL(base + '/admin/sessao/' + session + '/equipes')
  })

  await phase('Admin 9: the closed team stays in the live count with its final numbers', async () => {
    await admin.p.goto(base + '/admin/sessao/' + session + '/ao-vivo')
    await admin.p.locator('[data-team-card="Team A"][data-phase="closed"]').waitFor()
    await admin.p.locator('tr[data-team="Team A"][data-brand="TESTE-003"][data-status="reconciled"]').getByText('7+2', { exact: true }).last().waitFor()
    await pace(); await pace()
  })

  await phase('Admin 10: exactly four products not counted; the count closes', async () => {
    await admin.p.goto(base + '/admin/sessao/' + session + '/equipes')
    await admin.p.locator('[data-closing="ready"]').waitFor()
    const uncounted = await admin.p.locator('tr[data-uncounted]').evaluateAll(rows => rows.map(r => r.dataset.uncounted).sort())
    assert.deepEqual(uncounted, ['TESTE-004', 'TESTE-006', 'TESTE-009', 'TESTE-011'])
    await pace()
    await admin.p.getByRole('button', { name: 'Acknowledge and close the count', exact: true }).click(); await confirmInApp(admin.p)
    await admin.p.locator('[data-closing="closed"]').waitFor()
    await pace(); await pace()
  })

  await phase('Admin 11: final Excel matches the briefing table', async () => {
    const res = await admin.p.request.get(base + '/api/sessao/' + session + '/team-export')
    assert.equal(res.status(), 200)
    assert.match(res.headers()['content-disposition'], /team-count-/)
    const book = XLSX.read(Buffer.from(await res.body()), { type: 'buffer' })
    const rows = XLSX.utils.sheet_to_json(book.Sheets.Consolidated, { defval: '' })
    const got = Object.fromEntries(rows.map(r => [r['Brand Code'], r['TOTAL Cases'] + '+' + r['TOTAL Units'] + (r.Note ? ' ' + r.Note : '')]))
    assert.deepEqual(got, { 'TESTE-001': '5+3', 'TESTE-002': '10+0', 'TESTE-003': '7+2', 'TESTE-004': '0+0 Not counted',
      'TESTE-005': '2+4', 'TESTE-006': '0+0 Not counted', 'TESTE-007': '15+0', 'TESTE-008': '4+0', 'TESTE-009': '0+0 Not counted',
      'TESTE-010': '92+0', 'TESTE-011': '0+0 Not counted' })
    const template = XLSX.utils.sheet_to_json(book.Sheets['Template Import Reconc'], { defval: '' })
    assert.deepEqual(Object.keys(template[0]), ['Brand Code', 'Outer (qty)', 'Units (qty)', 'Status', 'Note'])
    assert.equal((await admin.p.request.get(base + '/api/sessao/' + session + '/audit-export')).status(), 200)
  })
  assert.deepEqual(serverErrors, [], 'No server error on any screen')
  console.log('PASS: TESTE rehearsal briefing, four screens, every expected result')
} catch (error) {
  console.error('Last server log lines:\n' + lastLog())
  if (serverErrors.length) console.error('Server errors: ' + serverErrors.join('; '))
  await failureShots([admin, c1, c2, ind])
  throw new Error('Rehearsal failed at stage: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0].replace(/\d{4}/g, '####'))
} finally {
  await Promise.all([admin, c1, c2, ind].filter(Boolean).map(x => x.context.close()))
  await browser.close()
  stop()
}

if (videoDir) composeGrid(videoDir, ['Admin'], ['Counter 1', 'Counter 2', 'Independent'], 'rehearsal.mp4')
