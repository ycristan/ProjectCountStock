// "Start session count" with 10 screens (Yuri, 30/11): one admin laptop and three teams of three
// (Independent + 2 counters) on phones. Every phone waits in "Not started", the admin presses the
// button once, and all nine phones must switch to counting on their own, without a reload.
// Disposable runner only; synthetic data. VIDEO_DIR set: one video per screen + session-start.mp4.
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { createClient } from '@supabase/supabase-js'
import { LAPTOP, PHONE, all, assertNoSidewaysScroll, base, checked, composeGrid, confirmInApp, disposableSupabase, failureShots,
  openDevices, options, pace, startApp, until } from './multi-device.mjs'

const { status, db } = disposableSupabase()
const videoDir = process.env.VIDEO_DIR
const suffix = randomUUID().slice(0, 6)
const code = 'SS-' + suffix
const wh = checked(await db.from('warehouses').insert({ name: 'Session start ' + suffix }).select('id').single())
checked(await db.from('inventory_items').insert({ brand_code: code, brand_name: 'Session start product', category: 'Test',
  category1: 'Test', bpu: 10, pallet_size: 5, weight_avg: 0, warehouse_id: wh.id, brand_active: true }))
const session = checked(await db.from('count_sessions').insert({ warehouse_id: wh.id, title: 'Session start test' }).select('id').single())
const email = 'start-admin-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin' } })).user
checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))
// Names fill the setup form in order; roles come from the generated plan. Each counter counts once.
const TEAMS = [
  { name: 'Team A', people: ['Alice', 'Ben', 'Carla'], counts: [[3, 1], [3, 2]] },
  { name: 'Team B', people: ['Diego', 'Elena', 'Farid'], counts: [[4, 0], [4, 0]] },
  { name: 'Team C', people: ['Grace', 'Hugo', 'Ines'], counts: [[1, 5], [2, 0]] },
]
const PHONES = TEAMS.flatMap(t => [t.name.slice(-1) + ' Independent', t.name.slice(-1) + ' Counter 1', t.name.slice(-1) + ' Counter 2'])

const { browser, stop, lastLog } = await startApp(status)
const serverErrors = []
let stage = 'start', admin, phones = []
const phase = async (name, work) => { stage = name; await work(); console.log('PASS: ' + name) }
try {
  ;[admin, ...phones] = await openDevices(browser, [['Admin', LAPTOP], ...PHONES.map(l => [l, PHONE])], videoDir, serverErrors)
  await all([admin, ...phones], x => x.p.goto(base + '/login'))

  await phase('admin logs in and creates 3 teams of 3', async () => {
    const p = admin.p
    await p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await p.locator('[name="email"]').fill(email); await p.locator('[name="password"]').fill(password)
    await p.getByRole('button', { name: 'Log In', exact: true }).click(); await p.waitForURL(base + '/admin')
    await p.goto(base + '/admin/sessao/' + session.id + '/equipes?n=3')
    for (const [t, team] of TEAMS.entries()) {
      await p.locator('[name="team_' + t + '_name"]').fill(team.name)
      for (let j = 0; j < 3; j++) await p.locator('[name="team_' + t + '_member_' + j + '"]').fill(team.people[j])
    }
    await pace()
    await p.getByRole('button', { name: 'Create Teams and Generate Logins', exact: true }).click()
    await p.getByRole('heading', { name: 'Logins Generated', exact: true }).waitFor()
    await p.getByText('Start every team at once with "Start session count" below', { exact: false }).waitFor()
  })

  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email, password }))
  const plan = checked(await reader.rpc('read_team_setup', { p_session: session.id })).plan
  const teams = await all(TEAMS, async (team, t) => {
    const stored = plan.find(x => x.name === team.name)
    const id = checked(await db.from('teams').select('id').eq('session_id', session.id).eq('team_name', team.name).single()).id
    const members = [stored.members.find(m => m.role === 'independent'), ...stored.members.filter(m => m.role !== 'independent')]
    return { ...team, id, pin: stored.pin, people: members.map((m, i) => ({ ...phones[t * 3 + i], member: m })) }
  })
  const everyone = teams.flatMap(t => t.people.map(x => ({ ...x, team: t })))

  await phase('nine people log in and wait on "Not started"', () => all(everyone, async x => {
    await x.p.locator('[name="team_pin"]').fill(x.team.pin); await x.p.locator('[name="user_pin"]').fill(x.member.pin)
    await pace()
    await x.p.getByRole('button', { name: 'Log In', exact: true }).click(); await x.p.waitForURL(base + '/team')
    await x.p.goto(base + '/team/' + x.team.id)
    await x.p.locator('[data-phase="setup"]').waitFor()
    await x.p.getByText('Wait: the admin has not started the count yet.', { exact: true }).waitFor()
    assert.equal(await x.p.getByText(/Your count status/).count(), 0, x.label + ': no count status before the start')
  }))
  for (const t of teams) assert.equal(checked(await db.from('team_flows').select('phase').eq('team_id', t.id).single()).phase, 'setup')

  await phase('admin presses "Start session count" once; all nine phones switch to counting without a reload', async () => {
    const p = admin.p
    await p.goto(base + '/admin/sessao/' + session.id + '/equipes')
    await pace()
    await p.getByRole('button', { name: 'Start session count', exact: true }).click()
    await p.getByText('Counting starts now for 3 teams. Counters can enter counts straight away.', { exact: true }).waitFor()
    await pace()
    await confirmInApp(p)
    await p.getByRole('status').filter({ hasText: 'Counting started for 3 teams.' }).waitFor()
    await pace(); await pace()
    await p.getByRole('button', { name: 'Start session count', exact: true }).waitFor({ state: 'detached' })
    // No reload on the phones: the live update alone must bring the counting screen.
    await all(everyone, x => until(async () => (await x.p.locator('[data-phase="counting"]').count()) === 1, x.label + ' switched to counting'))
    for (const t of teams) assert.deepEqual(checked(await db.from('team_flows').select('phase,revision').eq('team_id', t.id).single()),
      { phase: 'counting', revision: 1 })
  })

  await phase('counting works in every team; each Independent sees the counts live', () => all(teams, async t => {
    const [independent, ...counters] = t.people
    await all(counters, async (c, i) => {
      const [cases, units] = t.counts[i]
      await c.p.getByRole('textbox', { name: 'Find product' }).fill(code)
      await c.p.getByRole('button').filter({ hasText: code }).click()
      const inputs = c.p.locator('input[type="number"]')
      await inputs.nth(1).fill(String(cases)); await inputs.nth(2).fill(String(units))
      await pace()
      await c.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
      await c.p.getByText(cases + ' cases · ' + units + ' units', { exact: true }).waitFor()
    })
    const want = t.counts.map(([c, u]) => c + '+' + u)
    await until(async () => JSON.stringify(await independent.p.locator('tr[data-brand="' + code + '"] td')
      .evaluateAll(tds => tds.slice(1, -1).map(td => td.textContent.trim()))) === JSON.stringify(want), t.name + ' live counts')
  }))

  await phase('admin sees all three teams counting in the live view', async () => {
    await admin.p.goto(base + '/admin/sessao/' + session.id + '/ao-vivo')
    for (const t of teams) await admin.p.locator('tr', { hasText: 'Session start product' }).getByText(t.name, { exact: true }).first().waitFor()
    // With the admin's left menu open, the live table still fits a 1280px laptop: more teams add rows, not columns.
    await assertNoSidewaysScroll(admin.p, 'live count on laptop')
    const table = await admin.p.locator('table').first().evaluate(t => ({ scroll: t.parentElement.scrollWidth, box: t.parentElement.clientWidth }))
    assert.ok(table.scroll <= table.box, 'live table fits beside the menu: ' + JSON.stringify(table))
    if (videoDir) await admin.p.screenshot({ path: videoDir + '/live-count-laptop.png', fullPage: true })
    await pace(); await pace()
  })
  assert.deepEqual(serverErrors, [], 'No server error on any of the ten screens')
  console.log('PASS: Start session count with three teams of three, ten screens')
} catch (error) {
  console.error('Last server log lines:\n' + lastLog())
  if (serverErrors.length) console.error('Server errors: ' + serverErrors.join('; '))
  await failureShots([admin, ...phones])
  throw new Error('Session start test failed at stage: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0].replace(/\d{4}/g, '####'))
} finally {
  await Promise.all([admin, ...phones].filter(Boolean).map(x => x.context.close()))
  await browser.close()
  stop()
}

if (videoDir) composeGrid(videoDir, ['Admin'], PHONES, 'session-start.mp4')
