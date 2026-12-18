// Nine people at the same time (SIMULACAO_EQUIPES.md): 2 admins, team A (2 counters + Independent)
// and team B (3 counters + Independent), each in an isolated browser context, through the real
// screens, from login to the final Excel. Disposable runner only; synthetic data; never a remote URL.
// VIDEO_DIR set: one video per person plus a 3x3-style grid (nine-users.mp4) for review/tutorials.
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { createClient } from '@supabase/supabase-js'
import * as XLSX from 'xlsx'
import { LAPTOP, PHONE, all, base, checked, composeGrid, confirmInApp, disposableSupabase, failureShots, hold,
  openDevices, options, pace, startApp, until } from './multi-device.mjs'

const { status, db } = disposableSupabase()
const videoDir = process.env.VIDEO_DIR

// Fixture: one warehouse, seven active products (BPU 10, pallet 5). P7 is counted by nobody.
const suffix = randomUUID().slice(0, 6)
const code = n => 'N9-' + suffix + '-P' + n
const wh = checked(await db.from('warehouses').insert({ name: 'Nine users ' + suffix }).select('id,name').single())
checked(await db.from('inventory_items').insert([1, 2, 3, 4, 5, 6, 7].map(n => ({
  brand_code: code(n), brand_name: 'Nine product ' + n, category: 'Test', category1: 'Test',
  bpu: 10, pallet_size: 5, weight_avg: 0, warehouse_id: wh.id, brand_active: true,
}))))
const session = checked(await db.from('count_sessions').insert({ warehouse_id: wh.id, title: 'Nine users ' + suffix }).select('id').single())
const admins = []
for (const n of [1, 2]) {
  const email = 'nine-admin-' + n + '-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
  const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin ' + n } })).user
  checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))
  admins.push({ label: 'Admin ' + n, email, password })
}
// First person is the Independent. Counts per counter (cases, units) and the Independent's reconciled value for each difference.
const TEAMS = [
  { name: 'Team A', people: ['Alice', 'Ben', 'Carla'], counters: 2,
    counts: [{ 1: [3, 0], 2: [2, 5], 3: [4, 0], 4: [1, 1] }, { 1: [3, 0], 2: [2, 4], 3: [4, 0] }],
    reconcile: { 2: [2, 5], 4: [1, 1] } },
  { name: 'Team B', people: ['Diego', 'Elena', 'Farid', 'Grace'], counters: 3,
    counts: [{ 3: [2, 0], 5: [6, 2], 6: [1, 0] }, { 3: [2, 0], 5: [6, 2], 6: [1, 0] }, { 3: [2, 0], 5: [6, 2], 6: [1, 1] }],
    reconcile: { 6: [1, 1] } },
]
// R13: inside a team compare, across teams add. P3 is counted by both teams.
const EXPECTED = { 1: [3, 0], 2: [2, 5], 3: [6, 0], 4: [1, 1], 5: [6, 2], 6: [1, 1], 7: [0, 0] }

const { browser, stop, lastLog } = await startApp(status)
const started = Date.now(), timings = []
let stage = 'start'
const phase = async (name, work) => {
  stage = name; const t = Date.now(); await work(); timings.push([name, ((Date.now() - t) / 1000).toFixed(1)])
  console.log('PASS: ' + name)
}
const serverErrors = [], clicks = { accept: 0 }
const cells = (p, brand) => p.locator('tr[data-brand="' + brand + '"] td').evaluateAll(tds => tds.slice(1, -1).map(td => td.textContent.trim()))

let admin1, admin2, people = [], teams = []
try {
  ;[admin1, admin2, ...people] = await openDevices(browser, [['Admin 1', LAPTOP], ['Admin 2', LAPTOP],
    ...['A Independent', 'A Counter 1', 'A Counter 2', 'B Independent', 'B Counter 1', 'B Counter 2', 'B Counter 3'].map(l => [l, PHONE])],
    videoDir, serverErrors)
  await all([...people.map(x => x.p), admin1.p, admin2.p], p => p.goto(base + '/login'))

  await phase('two admins log in at the same time', () => all([admin1, admin2], async (a, i) => {
    await a.p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await a.p.locator('[name="email"]').fill(admins[i].email)
    await a.p.locator('[name="password"]').fill(admins[i].password)
    await pace()
    await a.p.getByRole('button', { name: 'Log In', exact: true }).click()
    await a.p.waitForURL(base + '/admin')
  }))

  await phase('admin 1 creates 2 teams (3 + 4 people)', async () => {
    const p = admin1.p
    await p.goto(base + '/admin/sessao/' + session.id + '/equipes?n=2')
    await p.getByRole('heading', { name: 'Configure Variable Teams' }).waitFor()
    await p.locator('fieldset').nth(1).getByRole('button', { name: 'Add counter', exact: true }).click()
    for (const [t, team] of TEAMS.entries()) {
      await p.locator('[name="team_' + t + '_name"]').fill(team.name)
      for (let j = 0; j <= team.counters; j++) await p.locator('[name="team_' + t + '_member_' + j + '"]').fill(team.people[j])
    }
    await pace()
    await p.getByRole('button', { name: 'Create Teams and Generate Logins', exact: true }).click()
    await p.getByRole('heading', { name: 'Logins Generated', exact: true }).waitFor()
  })

  // PINs come from the setup result (an admin RPC), as the printed cards would.
  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email: admins[0].email, password: admins[0].password }))
  const plan = checked(await reader.rpc('read_team_setup', { p_session: session.id })).plan
  for (const [t, team] of TEAMS.entries()) {
    const stored = plan.find(x => x.name === team.name)
    const id = checked(await db.from('teams').select('id').eq('session_id', session.id).eq('team_name', team.name).single()).id
    const independent = stored.members.find(m => m.role === 'independent')
    const counters = stored.members.filter(m => m.role !== 'independent')
    assert.equal(counters.length, team.counters)
    const offset = t === 0 ? 0 : 3
    teams.push({ ...team, id, pin: stored.pin, admin: t === 0 ? admin1 : admin2,
      independent: { ...people[offset], member: independent },
      counters: counters.map((m, i) => ({ ...people[offset + 1 + i], member: m, counts: team.counts[i] })) })
  }
  const everyone = teams.flatMap(t => [t.independent, ...t.counters].map(x => ({ ...x, team: t })))

  await phase('seven people log in with their PINs at the same time', () => all(everyone, async x => {
    await x.p.locator('[name="team_pin"]').fill(x.team.pin)
    await x.p.locator('[name="user_pin"]').fill(x.member.pin)
    await pace()
    await x.p.getByRole('button', { name: 'Log In', exact: true }).click()
    await x.p.waitForURL(base + '/team')
    await x.p.getByText('Hello, ' + x.member.name, { exact: true }).waitFor()
  }))

  // "Start session count" (findings of 02/11, item 2): both admins press it at the same moment.
  await phase('both admins press "Start session count" at the same time; every team starts once', async () => {
    await all([admin1, admin2], async a => {
      await a.p.goto(base + '/admin/sessao/' + session.id + '/equipes')
      await a.p.getByRole('button', { name: 'Start session count', exact: true }).waitFor()
    })
    await pace()
    await all([admin1, admin2], async a => {
      await a.p.getByRole('button', { name: 'Start session count', exact: true }).click(); await confirmInApp(a.p)
    })
    const notices = await all([admin1, admin2], async a => {
      const status = a.p.getByRole('status').filter({ hasText: /^Counting (started for \d teams?|had already started)\.$/ })
      await status.waitFor(); return status.innerText()
    })
    assert.deepEqual(notices.sort(), ['Counting had already started.', 'Counting started for 2 teams.'])
    for (const t of teams) assert.equal(checked(await db.from('team_flows').select('phase,revision').eq('team_id', t.id).single()).revision, 1)
    await all([admin1, admin2], a => a.p.getByRole('button', { name: 'Start session count', exact: true }).waitFor({ state: 'detached' }))
    await all(teams, async t => { await t.admin.p.goto(base + '/team/' + t.id); await t.admin.p.locator('[data-phase="counting"]').waitFor() })
    await all(everyone, async x => { await x.p.goto(base + '/team/' + x.team.id); await x.p.locator('[data-phase="counting"]').waitFor() })
  })

  await phase('five counters count at the same time; Independents see every count live', () => all(teams, async t => {
    const watch = all(Object.keys(Object.assign({}, ...t.counts)), async n => {
      const want = t.counts.map(c => c[n] ? c[n][0] + '+' + c[n][1] : 'Not counted')
      await until(async () => JSON.stringify(await cells(t.independent.p, code(n))) === JSON.stringify(want), t.name + ' live P' + n)
    })
    await all(t.counters, async c => {
      for (const [n, [cases, units]] of Object.entries(c.counts)) {
        await c.p.getByRole('textbox', { name: 'Find product' }).fill(code(n))
        await c.p.getByRole('button').filter({ hasText: code(n) }).click()
        const inputs = c.p.locator('input[type="number"]')
        await inputs.nth(1).fill(String(cases)); await inputs.nth(2).fill(String(units))
        await pace()
        await c.p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
        await c.p.getByText(cases + ' cases · ' + units + ' units', { exact: true }).waitFor()
        await c.p.getByRole('button', { name: 'Count next product', exact: true }).click()
      }
    })
    await watch
  }))

  await phase('admin 2 sees both teams in the consolidated live view', async () => {
    await admin2.p.goto(base + '/admin/sessao/' + session.id + '/ao-vivo')
    const row = admin2.p.locator('tr', { hasText: 'Nine product 3' })
    for (const t of teams) await row.getByText(t.name, { exact: true }).first().waitFor()
    await pace()
    await admin2.p.goto(base + '/team/' + teams[1].id)
    await admin2.p.locator('[data-phase="counting"]').waitFor()
  })

  await phase('admin 2 sees the teams and the progress on the Home', async () => {
    await admin2.p.goto(base + '/admin')
    const table = admin2.p.getByRole('region', { name: 'Teams in this session' })
    for (const t of teams) {
      const row = table.locator('tr', { hasText: t.name })
      await row.getByText('Counting', { exact: true }).waitFor()
      // Counted reads "N / total" with N > 0: the counters already registered products.
      assert.match(await row.locator('td').nth(3).innerText(), /^[1-9]\d* \/ \d+$/)
    }
    await admin2.p.getByLabel('Session progress').getByText(/products counted/).waitFor()
    await pace()
    // Back to the team screen this admin follows: the next phases wait for it there.
    await admin2.p.goto(base + '/team/' + teams[1].id)
    await admin2.p.locator('[data-phase="counting"]').waitFor()
  })

  // Same-instant finishes collide on the team revision (40001, nothing saved). The screen retries
  // with the current revision on its own, so nobody has to hold Finish or tap Accept twice.
  await phase('every counter holds Finish at the same time; Independents accept each one', () => all(teams, async t => {
    const accepting = (async () => { // the Independent taps Accept on whoever is waiting, while counters keep finishing
      await until(async () => {
        const accept = t.independent.p.locator('[data-member] button:not([disabled])', { hasText: /^Accept$/ }).first()
        if (await accept.count()) { await accept.click(); clicks.accept++; await pace() }
        return (await t.independent.p.locator('[data-phase="reconciling"]').count()) === 1
      }, t.name + ' all finishes accepted')
    })()
    await all(t.counters, async c => {
      await hold(c.p, 'Hold to finish'); await confirmInApp(c.p)
      await until(async () => (await c.p.getByText(/^Your count status: (Waiting for the Independent|Accepted)$/).count()) === 1
        || (await c.p.locator('[data-phase="counting"]').count()) === 0, c.label + ' finish confirmed')
      assert.equal(await c.p.getByText('The team changed. Refresh and try again.', { exact: true }).count(), 0, c.label + ' saw a collision')
    })
    await accepting
  }))
  assert.equal(clicks.accept, 5, 'one Accept per counter, no repeated tap (taps: ' + clicks.accept + ')')

  await phase('both Independents reconcile and submit at the same time', () => all(teams, async t => {
    const p = t.independent.p, counted = Object.keys(Object.assign({}, ...t.counts))
    // The Independent starts with the differences only; equal products sit behind one button.
    await until(async () => (await p.locator('tr[data-result="Needs reconciliation"]').count()) === Object.keys(t.reconcile).length, t.name + ' differences listed')
    assert.equal(await p.locator('tr[data-result="Equal"]').count(), 0, t.name + ': equal products hidden by default')
    assert.equal(await p.getByRole('textbox', { name: 'Find product' }).count(), 0, t.name + ': no product search while reconciling')
    const showEqual = p.getByRole('button', { name: /^Show \d+ equal products?$/ })
    if (await showEqual.count()) await showEqual.click()
    await until(async () => (await p.locator('tr[data-brand]').count()) === counted.length, t.name + ' comparison rows')
    const pending = await p.locator('tr[data-result="Needs reconciliation"]').evaluateAll(rows => rows.map(r => r.dataset.brand).sort())
    assert.deepEqual(pending, Object.keys(t.reconcile).map(code).sort(), t.name + ': only real differences need reconciliation')
    for (const [n, [cases, units]] of Object.entries(t.reconcile)) {
      await p.locator('tr[data-brand="' + code(n) + '"]').getByRole('button', { name: 'Enter reconciled count', exact: true }).click()
      const inputs = p.locator('input[type="number"]')
      await inputs.nth(1).fill(String(cases)); await inputs.nth(2).fill(String(units))
      await pace()
      await p.getByRole('button', { name: 'Confirm Count', exact: true }).click()
      await p.locator('tr[data-brand="' + code(n) + '"][data-result="Reconciled ' + cases + '+' + units + '"]').waitFor()
    }
    await hold(p, 'Hold to submit to admin'); await confirmInApp(p)
    await t.admin.p.locator('[data-phase="admin_review"]').waitFor()
  }))

  await phase('both admins accept their team result at the same time', () => all(teams, async t => {
    await pace()
    await t.admin.p.getByRole('button', { name: 'Accept result', exact: true }).click(); await confirmInApp(t.admin.p)
    await t.independent.p.locator('[data-signing]').waitFor()
  }))

  await phase('five counters sign on their own phone at the same time, then the Independents', () => all(teams, async t => {
    const sign = async x => {
      const block = x.p.locator('[data-participant="' + x.member.name + '"]')
      // The signing pop-up opens by itself on each person's turn (18/12).
      await block.getByRole('heading', { name: 'Sign: ' + x.member.name, exact: true }).waitFor()
      await block.locator('input[type="password"]').fill(x.member.pin)
      await pace()
      await block.getByRole('button', { name: 'Confirm signature', exact: true }).click()
      await x.p.locator('[data-participant="' + x.member.name + '"][data-status="Signed by PIN"]').waitFor()
    }
    await all(t.counters, async c => { await c.p.locator('[data-signing]').waitFor(); await sign(c) })
    await sign(t.independent)
    await t.independent.p.getByText('All signatures received. Waiting for the admin to close the team.', { exact: true }).waitFor()
  }))

  await phase('both admins close their team at the same time; an open live table keeps them as Closed', async () => {
    // A second tab of admin 2 watches the live table while the teams close: no reload allowed.
    const watcher = await admin2.context.newPage()
    await watcher.goto(base + '/admin/sessao/' + session.id + '/ao-vivo')
    for (const t of teams) await watcher.locator('tr[data-team="' + t.name + '"]').first().waitFor()
    await all(teams, async t => {
      await pace()
      await t.admin.p.getByRole('button', { name: 'Confirm and close team', exact: true }).click(); await confirmInApp(t.admin.p)
      await t.admin.p.waitForURL(base + '/admin/sessao/' + session.id + '/equipes')
    })
    for (const t of teams) {
      await watcher.locator('[data-team-card="' + t.name + '"][data-phase="closed"]').waitFor()
      assert.ok(await watcher.locator('tr[data-team="' + t.name + '"]').count() > 0, t.name + ' rows kept after closing')
    }
    await watcher.close()
  })

  // Item 3 of the findings of 02/11: a closed team stays in the live table, read-only, with the
  // numbers of the final Excel (its sealed result), instead of disappearing.
  const FINAL = [{ equal: [1, 3], reconciled: { 2: '2+5', 4: '1+1' } }, { equal: [3, 5], reconciled: { 6: '1+1' } }]
  const closedLive = async p => {
    await p.goto(base + '/admin/sessao/' + session.id + '/ao-vivo')
    for (const [i, t] of teams.entries()) {
      await p.locator('[data-team-card="' + t.name + '"][data-phase="closed"]').waitFor()
      for (const n of FINAL[i].equal) await p.locator('tr[data-team="' + t.name + '"][data-brand="' + code(n) + '"][data-status="equal"]').waitFor()
      for (const [n, value] of Object.entries(FINAL[i].reconciled)) {
        const row = p.locator('tr[data-team="' + t.name + '"][data-brand="' + code(n) + '"][data-status="reconciled"]')
        await row.getByText(value, { exact: true }).last().waitFor()
      }
      assert.equal(await p.locator('tr[data-team="' + t.name + '"]').count(), FINAL[i].equal.length + Object.keys(FINAL[i].reconciled).length)
    }
    assert.equal(await p.getByText('A team is closed or unavailable.').count(), 0)
  }
  await phase('closed teams stay in the live table with their final result', async () => { await closedLive(admin2.p); await pace() })

  await phase('both admins press "close the count" at the same time; it closes once', async () => {
    await all([admin1, admin2], async a => {
      await a.p.goto(base + '/admin/sessao/' + session.id + '/equipes')
      await a.p.locator('[data-closing="ready"]').waitFor()
      await a.p.locator('tr[data-uncounted="' + code(7) + '"]').waitFor()
    })
    await pace()
    await all([admin1, admin2], async a => {
      await a.p.getByRole('button', { name: 'Acknowledge and close the count', exact: true }).click(); await confirmInApp(a.p)
    })
    await all([admin1, admin2], a => a.p.locator('[data-closing="closed"]').waitFor())
    assert.equal(checked(await db.from('team_session_results').select('session_id').eq('session_id', session.id)).length, 1)
  })

  await phase('after the session closes, the live table still shows the final result', async () => { await closedLive(admin1.p); await pace() })

  await phase('final Excel: team results added across teams, P7 not counted', async () => {
    const res = await admin1.p.request.get(base + '/api/sessao/' + session.id + '/team-export')
    assert.equal(res.status(), 200)
    const book = XLSX.read(Buffer.from(await res.body()), { type: 'buffer' })
    const rows = XLSX.utils.sheet_to_json(book.Sheets.Consolidated, { defval: '' })
    const got = Object.fromEntries(rows.map(r => [r['Brand Code'], [r['TOTAL Cases'], r['TOTAL Units']]]))
    for (const [n, want] of Object.entries(EXPECTED)) assert.deepEqual(got[code(n)], want, 'Total P' + n)
    assert.equal(rows.find(r => r['Brand Code'] === code(7)).Note, 'Not counted')
    const template = XLSX.utils.sheet_to_json(book.Sheets['Template Import Reconc'], { defval: '' })
    assert.deepEqual(template.filter(r => r.Note === 'Not counted').map(r => r['Brand Code']), [code(7)], 'Note repeated in the import template')
    // One sealed count per counter and product: nothing duplicated by the simultaneous clicks.
    for (const t of teams) {
      const records = checked(await db.from('team_count_records').select('brand_code,slot_id').eq('team_id', t.id))
      assert.equal(records.length, t.counts.reduce((s, c) => s + Object.keys(c).length, 0), t.name + ' records')
      assert.equal(new Set(records.map(r => r.brand_code + r.slot_id)).size, records.length, t.name + ' no duplicates')
      const kinds = checked(await db.from('team_confirmations').select('kind').eq('team_id', t.id)).map(r => r.kind)
      assert.deepEqual(kinds, kinds.map(() => 'pin')); assert.equal(kinds.length, t.counters.length + 1)
    }
  })

  assert.deepEqual(serverErrors, [], 'No server error on any of the nine devices')
  console.log('PASS: nine people, two teams and two admins at the same time: ' + ((Date.now() - started) / 1000).toFixed(0) + ' s')
  console.table(timings)
} catch (error) {
  // Stage only: Playwright messages may echo typed PINs.
  // What each phone shows at the failure, PIN-like numbers masked: the CI artifacts are not always reachable.
  console.error('Detail: ' + String(error?.message ?? '').split('\n').slice(0, 6).join(' | ').replace(/\d{4}/g, '####'))
  for (const x of people.filter(Boolean)) {
    const screen = await x.p.evaluate(() => ({
      phase: document.querySelector('[data-phase]')?.getAttribute('data-phase'),
      notices: [...document.querySelectorAll('[role=alert],[role=status]')].map(e => e.textContent.trim().slice(0, 90)),
      search: document.querySelector('input[placeholder^="Code"]')?.value,
      buttons: [...document.querySelectorAll('button')].filter(b => b.offsetParent)
        .map(b => b.textContent.trim().slice(0, 40) + (b.disabled ? ' [disabled]' : '')).slice(0, 14),
    })).catch(e => ({ unreadable: String(e?.message).slice(0, 80) }))
    console.error('Screen ' + x.label + ': ' + JSON.stringify(screen).replace(/\d{4}/g, '####'))
  }
  console.error('Last server log lines:\n' + lastLog())
  if (serverErrors.length) console.error('Server errors: ' + serverErrors.join('; '))
  await failureShots([admin1, admin2, ...people])
  throw new Error('Nine users test failed at stage: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0].replace(/\d{4}/g, '####'))
} finally {
  // Closing the contexts writes the videos.
  await Promise.all([admin1, admin2, ...people].filter(Boolean).map(x => x.context.close()))
  await browser.close()
  stop()
}

if (videoDir) composeGrid(videoDir, ['Admin 1', 'Admin 2'],
  ['A Independent', 'A Counter 1', 'A Counter 2', 'B Independent', 'B Counter 1', 'B Counter 2', 'B Counter 3'], 'nine-users.mp4')
