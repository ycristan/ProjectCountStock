// Force Close and Delete of a team session (Yuri, 04/12): both buttons did nothing on a versioned
// team session. One admin laptop and a team of three phones count; the admin's live view shows each
// count as it lands (it now re-reads only the team that changed); Force Close stops the team and
// keeps the counts; Delete removes the session, its team and the team logins.
// Disposable runner only; synthetic data. VIDEO_DIR set: one video per screen + session-force-close.mp4.
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { createClient } from '@supabase/supabase-js'
import { LAPTOP, PHONE, all, base, checked, composeGrid, confirmInApp, disposableSupabase, failureShots,
  openDevices, options, pace, startApp, until } from './multi-device.mjs'

const { status, db } = disposableSupabase()
const videoDir = process.env.VIDEO_DIR
const suffix = randomUUID().slice(0, 6)
const code = 'FC-' + suffix
const title = 'Force close test ' + suffix
const wh = checked(await db.from('warehouses').insert({ name: 'Force close ' + suffix }).select('id').single())
checked(await db.from('inventory_items').insert({ brand_code: code, brand_name: 'Force close product', category: 'Test',
  category1: 'Test', bpu: 10, pallet_size: 5, weight_avg: 0, warehouse_id: wh.id, brand_active: true }))
const session = checked(await db.from('count_sessions').insert({ warehouse_id: wh.id, title }).select('id').single())
const email = 'fc-admin-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin' } })).user
checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))
const PEOPLE = ['Alice', 'Ben', 'Carla'], PHONES = ['Independent', 'Counter 1', 'Counter 2']

const { browser, stop, lastLog } = await startApp(status)
const serverErrors = []
let stage = 'start', admin, phones = []
const phase = async (name, work) => { stage = name; await work(); console.log('PASS: ' + name) }
try {
  ;[admin, ...phones] = await openDevices(browser, [['Admin', LAPTOP], ...PHONES.map(l => [l, PHONE])], videoDir, serverErrors)
  await all([admin, ...phones], x => x.p.goto(base + '/login'))

  await phase('admin creates a team of three and starts the count', async () => {
    const p = admin.p
    await p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await p.locator('[name="email"]').fill(email); await p.locator('[name="password"]').fill(password)
    await p.getByRole('button', { name: 'Log In', exact: true }).click(); await p.waitForURL(base + '/admin')
    await p.goto(base + '/admin/sessao/' + session.id + '/equipes?n=1')
    await p.locator('[name="team_0_name"]').fill('Team A')
    for (let j = 0; j < 3; j++) await p.locator('[name="team_0_member_' + j + '"]').fill(PEOPLE[j])
    await pace()
    await p.getByRole('button', { name: 'Create Teams and Generate Logins', exact: true }).click()
    await p.getByRole('heading', { name: 'Logins Generated', exact: true }).waitFor()
    await p.goto(base + '/admin/sessao/' + session.id + '/equipes')
    await p.getByRole('button', { name: 'Start session count', exact: true }).click()
    await confirmInApp(p)
    await p.getByRole('status').filter({ hasText: 'Counting started for 1 team' }).waitFor()
  })

  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email, password }))
  const stored = checked(await reader.rpc('read_team_setup', { p_session: session.id })).plan[0]
  const team = checked(await db.from('teams').select('id').eq('session_id', session.id).single())
  const members = [stored.members.find(m => m.role === 'independent'), ...stored.members.filter(m => m.role !== 'independent')]
  const people = phones.map((x, i) => ({ ...x, member: members[i] }))
  const counters = people.slice(1)
  const logins = checked(await db.from('team_memberships').select('user_id').eq('team_id', team.id)).map(m => m.user_id)

  await phase('three people log in; the admin watches the live view', async () => {
    await all(people, async x => {
      await x.p.locator('[name="team_pin"]').fill(stored.pin); await x.p.locator('[name="user_pin"]').fill(x.member.pin)
      await x.p.getByRole('button', { name: 'Log In', exact: true }).click(); await x.p.waitForURL(base + '/team')
      await x.p.goto(base + '/team/' + team.id)
      await x.p.locator('[data-phase="counting"]').waitFor()
    })
    await admin.p.goto(base + '/admin/sessao/' + session.id + '/ao-vivo')
    // No product row before the first count: the team card is there from the start.
    await admin.p.locator('section[aria-label="Teams"]').getByText('Team A', { exact: true }).waitFor()
  })

  await phase('both counters count; the live view shows each count without a reload', async () => {
    for (const [i, c] of counters.entries()) {
      await c.p.getByRole('textbox', { name: 'Find product' }).fill(code)
      await c.p.getByRole('button').filter({ hasText: code }).click()
      const inputs = c.p.locator('input[type="number"]')
      await inputs.nth(1).fill(String(i + 2)); await inputs.nth(2).fill('0')
      await pace()
      await c.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
      await c.p.getByText((i + 2) + ' cases · 0 units', { exact: true }).waitFor()
      await until(async () => (await admin.p.locator('tr', { hasText: 'Force close product' }).first().textContent()).includes((i + 2) + '+0'),
        'live view shows count ' + (i + 1))
      await pace()
    }
  })

  await phase('Force Close stops the team and keeps the counts', async () => {
    const p = admin.p
    await p.goto(base + '/admin/sessoes')
    const card = p.locator('div', { hasText: title }).filter({ has: p.getByRole('button', { name: 'Force Close' }) }).last()
    await pace()
    await card.getByRole('button', { name: 'Force Close', exact: true }).click()
    await pace()
    await confirmInApp(p)
    await p.getByRole('status').filter({ hasText: 'Session closed.' }).waitFor()
    await until(async () => (await p.locator('div', { hasText: title }).last().getByText('Closed', { exact: true }).count()) > 0, 'session shows Closed')
    assert.equal(checked(await db.from('count_sessions').select('status').eq('id', session.id).single()).status, 'fechada')
    assert.equal(checked(await db.from('team_count_records').select('id').eq('team_id', team.id)).length, 2, 'Counts kept for the audit')
    // Nobody counts after a Force Close: the counter's screen loses the counting form.
    const c = counters[0]
    await c.p.reload()
    await until(async () => (await c.p.locator('[data-phase="counting"]').count()) === 0, 'counter screen leaves counting')
    await pace(); await pace()
  })

  await phase('Delete removes the session, its team and the team logins', async () => {
    const p = admin.p
    const card = p.locator('div', { hasText: title }).filter({ has: p.getByRole('button', { name: 'Delete' }) }).last()
    await card.getByRole('button', { name: 'Delete', exact: true }).click()
    await pace()
    await p.getByRole('dialog').getByRole('button', { name: 'Delete', exact: true }).click()
    await p.getByRole('status').filter({ hasText: 'Session deleted.' }).waitFor()
    await until(async () => (await p.getByText(title, { exact: true }).count()) === 0, 'session leaves the list')
    assert.equal(checked(await db.from('count_sessions').select('id').eq('id', session.id)).length, 0)
    assert.equal(checked(await db.from('teams').select('id').eq('id', team.id)).length, 0)
    for (const id of logins) assert.ok((await db.auth.admin.getUserById(id)).error, 'Team login removed from Auth')
    await pace(); await pace()
  })
  assert.deepEqual(serverErrors, [], 'No server error on any screen')
  console.log('PASS: Force Close and Delete of a team session, four screens')
} catch (error) {
  console.error('Last server log lines:\n' + lastLog())
  if (serverErrors.length) console.error('Server errors: ' + serverErrors.join('; '))
  await failureShots([admin, ...phones])
  throw new Error('Force close test failed at stage: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0].replace(/\d{4}/g, '####'))
} finally {
  await Promise.all([admin, ...phones].filter(Boolean).map(x => x.context.close()))
  await browser.close()
  stop()
}

if (videoDir) composeGrid(videoDir, ['Admin'], PHONES, 'session-force-close.mp4')
