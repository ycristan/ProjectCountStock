// Count parcels (Yuri, 08/12) on real screens: a counter adds to a count by quantity and by weight,
// picks which count to edit, and excludes a count entered on the wrong product (hold, message,
// personal PIN). The Independent sees the totals live. Disposable database, synthetic data only.
// VIDEO_DIR set: one video per screen plus count-parcels.mp4.
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { createClient } from '@supabase/supabase-js'
import * as XLSX from 'xlsx'
import { LAPTOP, PHONE, all, assertButtonsLookLikeButtons, assertNoSidewaysScroll, base, checked, composeGrid, confirmInApp,
  disposableSupabase, failureShots, hold, openDevices, options, pace, startApp, until } from './multi-device.mjs'

const { status, db } = disposableSupabase()
const videoDir = process.env.VIDEO_DIR
const wh = checked(await db.from('warehouses').insert({ name: 'Parcels' }).select('id').single())
const P = (code, name, bpu, pallet, weight) =>
  ({ brand_code: code, brand_name: name, bpu, pallet_size: pallet, weight_avg: weight, brand_active: true, warehouse_id: wh.id, category: 'Test', category1: 'Test' })
// Ten more products for the exclusion batch (Yuri, 18/12: P814 and others were not excluded in the official count).
const BATCH = Array.from({ length: 10 }, (_, i) => 'EXC-' + String(i + 1).padStart(2, '0'))
checked(await db.from('inventory_items').insert([P('PAR-001', 'Parcel Lata (normal)', 24, 80, 0), P('PAR-005', 'Parcel Presunto (peso 500g)', 8, 40, 500),
  ...BATCH.map(code => P(code, 'Exclusion ' + code, 12, 60, 0))]))
checked(await db.from('app_settings').update({ default_box_tare_g: 640 }).eq('id', 1).select('id'))
const email = 'parcels-admin-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin' } })).user
checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))

const { browser, stop, lastLog } = await startApp(status)
const serverErrors = []
let stage = 'start', admin, c1, c2, ind
const phase = async (name, work) => { stage = name; await work(); console.log('PASS: ' + name) }
const step = name => { stage = stage.split(' > ')[0] + ' > ' + name; if (process.env.DEBUG_STEPS) console.log('  ' + name) }
const open = async (code, x = c1) => {
  await x.p.getByRole('textbox', { name: 'Find product' }).fill(code)
  await x.p.getByRole('button').filter({ hasText: code }).click()
}
// The screen re-reads the team after a save; open the product only once it shows as counted.
const openCounted = async (code, x = c1) => {
  await x.p.getByRole('textbox', { name: 'Find product' }).fill(code)
  await x.p.getByRole('button').filter({ hasText: code }).filter({ hasText: 'Counted' }).click()
}
const save = async (label, x = c1) => {
  await pace()
  await x.p.getByRole('button', { name: label, exact: true }).click()
  await x.p.getByRole('button', { name: 'Count next product', exact: true }).click()
}
const fill = async (values, x = c1) => { const inputs = x.p.locator('input[type="number"]'); for (const [i, v] of values) await inputs.nth(i).fill(String(v)) }
// Exclusion through the screen: Edit Count, pick the count when there are several, hold, PIN in the pop-up.
const exclude = async (code, x, pick) => {
  await openCounted(code, x); await x.p.getByRole('button', { name: 'Edit Count', exact: true }).click()
  if (pick) await x.p.getByRole('button').filter({ hasText: pick }).click()
  await hold(x.p, 'Hold to exclude')
  const popup = x.p.locator('dialog[open]')
  await popup.getByText('This count will be deleted from your total.', { exact: false }).waitFor()
  await popup.locator('input[type="password"]').fill(x.pin)
  await pace()
  await popup.getByRole('button', { name: 'Exclude count', exact: true }).click()
  await x.p.getByRole('textbox', { name: 'Find product' }).waitFor()
}
const records = async code => checked(await db.from('team_count_records').select('id,slot_id,quantity_units,excluded_at').eq('brand_code', code))
const parcels = async ids => checked(await db.from('team_count_parcels').select('record_id,cases,ended_reason').in('record_id', ids))
// textContent waits for the row; a short timeout keeps until() polling instead of hanging.
const cell = code => ({ textContent: () => ind.p.locator('tr[data-brand="' + code + '"] td').nth(1).textContent({ timeout: 1000 }) })
const record = async code => checked(await db.from('team_count_records').select('id,quantity_units,excluded_at,method').eq('brand_code', code).single())

try {
  ;[admin, c1, c2, ind] = await openDevices(browser, [['Admin', LAPTOP], ['Counter 1', PHONE], ['Counter 2', PHONE], ['Independent', PHONE]],
    videoDir, serverErrors)
  await all([admin, c1, c2, ind], x => x.p.goto(base + '/login'))
  let session, team
  await phase('Admin: team session with one team and logins', async () => {
    const p = admin.p
    await p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await p.locator('[name="email"]').fill(email); await p.locator('[name="password"]').fill(password)
    await p.getByRole('button', { name: 'Log In', exact: true }).click(); await p.waitForURL(base + '/admin')
    await p.goto(base + '/admin/sessao/team')
    await p.locator('[name="title"]').fill('Parcels')
    await p.locator('select[name="warehouse_id"]').selectOption({ label: 'Parcels' })
    await p.locator('[name="num_equipes"]').fill('1')
    await p.getByRole('button', { name: 'Create Session', exact: true }).click()
    await p.waitForURL(/\/admin\/sessao\/[0-9a-f-]+\/equipes/)
    session = p.url().match(/sessao\/([0-9a-f-]+)\//)[1]
    await p.locator('[name="team_0_name"]').fill('Team A')
    for (const [j, name] of ['Counter One', 'Counter Two', 'Independent Person'].entries()) await p.locator('[name="team_0_member_' + j + '"]').fill(name)
    await p.getByRole('button', { name: 'Create Teams and Generate Logins', exact: true }).click()
    await p.getByRole('heading', { name: 'Logins Generated', exact: true }).waitFor()
  })
  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email, password }))
  const plan = checked(await reader.rpc('read_team_setup', { p_session: session })).plan[0]
  team = checked(await db.from('teams').select('id').eq('session_id', session).single()).id
  const who = name => plan.members.find(m => m.name === name)
  for (const [x, name] of [[c1, 'Counter One'], [c2, 'Counter Two'], [ind, 'Independent Person']]) Object.assign(x, { name, pin: who(name).pin })

  await phase('Everyone logs in; admin starts the count', async () => {
    await all([c1, c2, ind], async x => {
      await x.p.locator('[name="team_pin"]').fill(plan.pin); await x.p.locator('[name="user_pin"]').fill(x.pin)
      await x.p.getByRole('button', { name: 'Log In', exact: true }).click(); await x.p.waitForURL(base + '/team')
      await x.p.goto(base + '/team/' + team)
    })
    await admin.p.goto(base + '/admin/sessao/' + session + '/equipes')
    await admin.p.getByRole('button', { name: 'Start session count', exact: true }).click(); await confirmInApp(admin.p)
    await all([c1, c2, ind], x => until(async () => (await x.p.locator('[data-phase="counting"]').count()) === 1, x.label + ' counting'))
  })

  await phase('Counter: first count, then Add to Count by weight and by quantity', async () => {
    await open('PAR-005'); await fill([[1, 2]]); await save('Confirm Count')
    await openCounted('PAR-005'); await c1.p.getByRole('button', { name: 'Add to Count', exact: true }).click()
    await c1.p.getByRole('button', { name: 'Count by Weight', exact: true }).click()
    await c1.p.locator('input[type="number"]').first().fill('1')
    await c1.p.locator('input[type="text"]').first().fill('1640') // 1000 g net / 500 g = 2 units
    await save('Confirm Addition')
    await openCounted('PAR-005'); await c1.p.getByRole('button', { name: 'Add to Count', exact: true }).click()
    await fill([[1, 1]]); await save('Confirm Addition')
    assert.equal((await record('PAR-005')).quantity_units, 26, '2 cases + 2 weighed units + 1 case')
    await until(async () => (await cell('PAR-005').textContent()).trim() === '3+2', 'Independent sees 3+2')
  })

  await phase('Counter: Edit Count asks which count; only that one changes', async () => {
    await openCounted('PAR-005'); await c1.p.getByRole('button', { name: 'Edit Count', exact: true }).click()
    await c1.p.getByText('Which count do you want to edit?').waitFor()
    await assertNoSidewaysScroll(c1.p, 'parcel picker')
    await assertButtonsLookLikeButtons(c1.p, 'parcel picker')
    await pace()
    await c1.p.getByRole('button').filter({ hasText: 'Count 3' }).click()
    assert.equal(await c1.p.locator('input[type="number"]').nth(1).inputValue(), '1', 'The chosen count opens with its own values')
    await fill([[1, 0], [2, 5]]); await save('Save Edit')
    assert.equal((await record('PAR-005')).quantity_units, 23, '26 - 8 + 5')
    await until(async () => (await cell('PAR-005').textContent()).trim() === '2+7', 'Independent sees 2+7')
  })

  await phase('Counter: excludes a count on the wrong product with hold, message and personal PIN', async () => {
    step('wrong count'); await open('PAR-001'); await fill([[1, 4]]); await save('Confirm Count')
    await openCounted('PAR-001'); await c1.p.getByRole('button', { name: 'Edit Count', exact: true }).click()
    step('hold'); await hold(c1.p, 'Hold to exclude')
    await c1.p.locator('dialog[open]').getByText('This count will be deleted from your total.', { exact: false }).waitFor()
    await assertNoSidewaysScroll(c1.p, 'exclusion pop-up')
    await pace()
    // The official count of 18/12 failed here: Save Edit stayed pressable next to the PIN and saved instead of excluding.
    step('save edit is blocked'); await c1.p.locator('dialog[open] input[type="password"]').fill(c1.pin)
    const blocked = await c1.p.getByRole('button', { name: 'Save Edit', exact: true }).click({ timeout: 1500 }).then(() => false, () => true)
    assert.ok(blocked, 'Save Edit cannot be pressed while the exclusion pop-up is open')
    const untouched = await record('PAR-001')
    assert.equal(untouched.quantity_units, 96, 'Nothing saved while the pop-up is open')
    assert.equal(checked(await db.from('team_count_parcels').select('id').eq('record_id', untouched.id)).length, 1, 'No edit parcel created')
    step('wrong pin'); await c1.p.locator('input[type="password"]').fill('0000') // never issued: PINs are 1000-9999
    await c1.p.getByRole('button', { name: 'Exclude count', exact: true }).click()
    await c1.p.getByRole('alert').filter({ hasText: 'PIN does not match this person.' }).waitFor()
    assert.equal((await record('PAR-001')).excluded_at, null, 'A wrong PIN excludes nothing')
    step('right pin'); await c1.p.locator('input[type="password"]').fill(c1.pin)
    await pace()
    await c1.p.getByRole('button', { name: 'Exclude count', exact: true }).click()
    await c1.p.getByRole('textbox', { name: 'Find product' }).waitFor()
    step('db check'); const excluded = await record('PAR-001')
    assert.notEqual(excluded.excluded_at, null, 'Last count excluded: product not counted')
    const parcel = checked(await db.from('team_count_parcels').select('ended_reason,ended_by').eq('record_id', excluded.id).single())
    assert.equal(parcel.ended_reason, 'excluded')
    // Nobody counted it any more, so it leaves the Independent's live table.
    await until(async () => (await ind.p.locator('tr[data-brand="PAR-001"]').count()) === 0, 'Independent no longer sees PAR-001')
    step('count again'); await c1.p.getByRole('textbox', { name: 'Find product' }).fill('PAR-001')
    await until(async () => (await c1.p.getByRole('button').filter({ hasText: 'PAR-001' }).filter({ hasText: 'Already counted' }).count()) === 0,
      'Counter sees PAR-001 as not counted')
    await c1.p.getByRole('button').filter({ hasText: 'PAR-001' }).click()
    await c1.p.getByRole('button', { name: 'Confirm Count', exact: true }).waitFor() // a new count, no Add/Edit choice
    await c1.p.getByRole('button', { name: 'Back to search', exact: true }).click()
  })

  await phase('Ten exclusions on two phones: each one really leaves the total', async () => {
    // Counter 1: EXC-01..06, and EXC-05/06 get a second count. Counter 2: EXC-07..10.
    for (const code of BATCH.slice(0, 6)) { step('c1 count ' + code); await open(code); await fill([[1, 3]]); await save('Confirm Count') }
    for (const code of BATCH.slice(4, 6)) {
      step('c1 add ' + code); await openCounted(code); await c1.p.getByRole('button', { name: 'Add to Count', exact: true }).click()
      await fill([[1, 2]]); await save('Confirm Addition')
    }
    for (const code of BATCH.slice(6)) { step('c2 count ' + code); await open(code, c2); await fill([[1, 5]], c2); await save('Confirm Count', c2) }
    // Exclusions at the same time on both phones.
    await Promise.all([
      (async () => {
        for (const code of BATCH.slice(0, 4)) { step('c1 exclude ' + code); await exclude(code, c1) }
        for (const code of BATCH.slice(4, 6)) { step('c1 exclude first count of ' + code); await exclude(code, c1, 'Count 1') }
      })(),
      (async () => { for (const code of BATCH.slice(6)) await exclude(code, c2) })(),
    ])
    step('db check')
    for (const code of BATCH) {
      const [r] = await records(code)
      const ended = (await parcels([r.id])).filter(x => x.ended_reason === 'excluded')
      assert.equal(ended.length, 1, code + ': exactly one parcel excluded')
      if (code === 'EXC-05' || code === 'EXC-06') {
        assert.equal(r.excluded_at, null, code + ': still counted with its second count')
        assert.equal(r.quantity_units, 24, code + ': only the 2 cases added remain')
        assert.equal(ended[0].cases, 3, code + ': the chosen first count was the one excluded')
      } else assert.notEqual(r.excluded_at, null, code + ': only count excluded, product not counted')
    }
    const edited = checked(await db.from('team_count_parcels').select('id').eq('ended_reason', 'edited'))
    assert.equal(edited.length, 1, 'No exclusion turned into an edit (only the PAR-005 edit exists)')
    // The Independent's live table follows: gone for the 8 not counted, 2+0 for the two that keep a count.
    for (const code of BATCH) await until(async () => code === 'EXC-05' || code === 'EXC-06'
      ? (await cell(code).textContent()).trim() === '2+0' : (await ind.p.locator('tr[data-brand="' + code + '"]').count()) === 0, 'Independent sees ' + code)
    // Counted again after the exclusion: a fresh count, no Add/Edit choice.
    step('count again'); await open('EXC-01'); await fill([[1, 1]]); await save('Confirm Count')
    assert.equal((await records('EXC-01'))[0].quantity_units, 12, 'EXC-01 counted again after exclusion')
  })

  // Official count of 18/12: the connection dropped several times. A failed read used to rebuild the
  // counter's screen and wipe the open form; the numbers must stay and save once the network is back.
  await phase('Connection drops with a count form open: numbers stay and save when it returns', async () => {
    await open('EXC-08', c2); await fill([[1, 7]], c2)
    await c2.context.setOffline(true)
    await c2.p.getByRole('button', { name: 'Refresh team', exact: true }).click()
    await c2.p.getByRole('alert').filter({ hasText: 'Connection or access unavailable' }).waitFor()
    assert.equal(await c2.p.locator('input[type="number"]').nth(1).inputValue(), '7', 'Typed cases kept while offline')
    await pace()
    await c2.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
    await c2.p.getByRole('alert').filter({ hasText: 'Response unavailable' }).waitFor()
    assert.equal(await c2.p.locator('input[type="number"]').nth(1).inputValue(), '7', 'Typed cases kept after a failed save')
    await c2.context.setOffline(false)
    await save('Confirm Count', c2)
    const [r] = await records('EXC-08')
    assert.equal(r.quantity_units, 84, 'Saved once the connection is back: 7 cases of 12')
    assert.equal(r.excluded_at, null)
  })

  await phase('Audit Count keeps the exclusion and the edit', async () => {
    const res = await admin.p.request.get(base + '/api/sessao/' + session + '/audit-export')
    assert.equal(res.status(), 200)
    const book = XLSX.read(Buffer.from(await res.body()), { type: 'buffer' })
    const events = XLSX.utils.sheet_to_json(book.Sheets['Decisions and signatures'], { defval: '' })
    const actions = events.map(e => e.Action + ' ' + e.Person + ' ' + e.Detail)
    assert.ok(actions.includes('Count parcel excluded Counter One PAR-001: 0p 4c 0u'), 'Exclusion, who and what: ' + actions.join(' | '))
    assert.ok(actions.includes('Count parcel edited Counter One PAR-005: 0p 1c 0u'), 'Edit, who and what')
    assert.equal(events.filter(e => e.Action === 'Count parcel excluded').length, 11, 'PAR-001 and the ten batch exclusions')
    for (const code of BATCH.slice(6)) assert.ok(actions.includes('Count parcel excluded Counter Two ' + code + ': 0p 5c 0u'), code + ' by Counter Two')
    const counts = XLSX.utils.sheet_to_json(book.Sheets.Counts, { defval: '' })
    assert.ok(counts.some(c => c['Brand Code'] === 'PAR-001' && c.Method === 'excluded'), 'Current version marked excluded')
  })
  assert.deepEqual(serverErrors, [], 'No server error on any screen')
  console.log('PASS: count parcels on four screens')
} catch (error) {
  console.error('Last server log lines:\n' + lastLog())
  if (serverErrors.length) console.error('Server errors: ' + serverErrors.join('; '))
  await failureShots([admin, c1, c2, ind])
  throw new Error('Count parcels failed at stage: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0].replace(/\d{4}/g, '####'))
} finally {
  await Promise.all([admin, c1, c2, ind].filter(Boolean).map(x => x.context.close()))
  await browser.close()
  stop()
}

if (videoDir) composeGrid(videoDir, ['Admin'], ['Counter 1', 'Counter 2', 'Independent'], 'count-parcels.mp4')
