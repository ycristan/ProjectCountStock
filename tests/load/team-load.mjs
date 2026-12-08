// Load test of the team count (Yuri, 03/12): many teams counting at the same time, each phone
// with its own login and its own live connection, behaving like the screens do:
//   - every device subscribes to the 7 team tables (lib/use-team-live.ts) and re-reads its team on
//     every event and every 15 s; the admin live view re-reads EVERY team on every event;
//   - counters save counts nonstop (faster than people do) and edit some of them.
// Then it checks that nothing was lost, duplicated or left stale on any screen.
//
// Target "disposable" (default): local Supabase of the GitHub runner or the agent container;
// the script builds the whole fixture. Target "production" only with LOAD_TARGET=production,
// LOAD_CONFIRM=TESTE and a plan file from a session that Yuri created in the TESTE warehouse
// (team PINs read by the agent); it never touches another warehouse and creates no users.
// Synthetic data only. Never logs PINs, passwords or tokens.
import assert from 'node:assert/strict'
import { execFileSync } from 'node:child_process'
import { randomUUID } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { setTimeout as delay } from 'node:timers/promises'
import { createClient } from '@supabase/supabase-js'
import { pinPassword } from '../../lib/pin-credentials.ts'

const TEAMS = Number(process.env.LOAD_TEAMS ?? 15), COUNTERS = Number(process.env.LOAD_COUNTERS ?? 3)
const PRODUCTS = Number(process.env.LOAD_PRODUCTS ?? 30), SHARED = 10
const SECONDS = Number(process.env.LOAD_SECONDS ?? 300)
const PAUSE = [Number(process.env.LOAD_PAUSE_MIN ?? 2000), Number(process.env.LOAD_PAUSE_MAX ?? 5000)] // between two saves of one counter
const TABLES = ['team_count_records', 'team_flows', 'team_memberships', 'team_item_decisions', 'team_reconciliations', 'team_admin_reviews', 'team_confirmations']
const target = process.env.LOAD_TARGET ?? 'disposable'
const options = { auth: { persistSession: false, autoRefreshToken: false }, realtime: { params: { eventsPerSecond: 100 } } }
const checked = r => { if (r.error) throw new Error('Fixture failed: ' + r.error.message); return r.data }

// ---- metrics -------------------------------------------------------------------------------
const latency = {}, errors = {}, events = { received: 0 }
const timed = async (op, call) => {
  const t = performance.now()
  const r = await call()
  ;(latency[op] ??= []).push(performance.now() - t)
  if (r.error) { const k = op + ' ' + (r.error.code ?? '') + ' ' + (r.error.message ?? '').slice(0, 60); errors[k] = (errors[k] ?? 0) + 1 }
  return r
}
const pct = (list, p) => { const s = [...list].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(s.length * p))] : 0 }

// ---- fixture -------------------------------------------------------------------------------
let url, anon, teams, items, tare, admins = []
if (target === 'disposable') {
  assert.equal(process.env.GITHUB_ACTIONS, 'true', 'Disposable runner required')
  const status = JSON.parse(execFileSync('supabase', ['status', '-o', 'json'], { encoding: 'utf8' }))
  assert.equal(new URL(status.API_URL).origin, 'http://127.0.0.1:54321')
  url = status.API_URL; anon = status.ANON_KEY
  const db = createClient(url, status.SERVICE_ROLE_KEY, options)
  const suffix = randomUUID().slice(0, 6)
  const wh = checked(await db.from('warehouses').insert({ name: 'Load ' + suffix }).select('id').single())
  const code = (t, n) => 'L' + suffix + '-' + (t === 'S' ? 'S' : 'T' + t) + '-' + n
  items = []
  for (let n = 0; n < SHARED; n++) items.push({ brand_code: code('S', n), bpu: 12, pallet_size: 40, weight_avg: 0 })
  for (let t = 0; t < TEAMS; t++) for (let n = 0; n < PRODUCTS - SHARED; n++) items.push({ brand_code: code(t, n), bpu: 12, pallet_size: 40, weight_avg: 0 })
  for (let i = 0; i < items.length; i += 500) checked(await db.from('inventory_items').insert(items.slice(i, i + 500).map(i =>
    ({ ...i, brand_name: 'Load ' + i.brand_code, category: 'Load', category1: 'Load', brand_active: true, warehouse_id: wh.id }))))
  const session = checked(await db.from('count_sessions').insert({ warehouse_id: wh.id, title: 'Load test' }).select('id,box_tare_g').single())
  tare = session.box_tare_g
  const person = async (label, isAdmin) => {
    const email = 'load-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
    const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true })).user
    if (isAdmin) checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))
    return { label, name: label, role: label.includes('Counter') ? 'counter' : 'monitor', id: user.id, email, password }
  }
  admins = await Promise.all([person('admin 1', true), person('admin 2', true)])
  // Teams are guarded against direct API writes; like the other database tests, build them in SQL.
  const sqlEnv = { ...process.env, PGHOST: '127.0.0.1', PGPORT: '54322', PGUSER: 'postgres', PGPASSWORD: 'postgres', PGDATABASE: 'postgres' }
  teams = []
  let sql = ''
  for (let t = 0; t < TEAMS; t++) {
    const id = randomUUID()
    const people = await Promise.all([person('T' + (t + 1) + ' Independent'), ...Array.from({ length: COUNTERS }, (_, i) => person('T' + (t + 1) + ' Counter ' + (i + 1)))])
    sql += "insert into public.teams(id,session_id,team_name) values('" + id + "','" + session.id + "','Load team " + (t + 1) + "');\n"
      + "insert into public.team_flows(team_id) values('" + id + "');\n"
    people.forEach((p, i) => {
      p.member = randomUUID()
      sql += "insert into public.team_memberships(id,team_id,user_id,display_name,role,display_order) values('" + p.member + "','" + id + "','"
        + p.id + "','" + p.label + "','" + (i ? 'counter' : 'independent') + "'," + i + ");\n"
      if (i) {
        const slot = randomUUID()
        sql += "insert into public.team_count_slots(id,team_id,ordinal) values('" + slot + "','" + id + "'," + i + ");\n"
          + "insert into public.team_slot_assignments(team_id,slot_id,membership_id) values('" + id + "','" + slot + "','" + p.member + "');\n"
      }
    })
    teams.push({ id, name: 'Load team ' + (t + 1), independent: people[0], counters: people.slice(1),
      products: items.filter(i => i.brand_code.includes('-S-') || i.brand_code.includes('-T' + t + '-')) })
  }
  execFileSync('psql', ['-v', 'ON_ERROR_STOP=1', '-q', '-c', sql], { env: sqlEnv, stdio: 'pipe' })
  // The admin presses "Start session count" (start_session_count), through an admin login.
  const admin = createClient(url, anon, options)
  checked(await admin.auth.signInWithPassword({ email: admins[0].email, password: admins[0].password }))
  assert.equal(checked(await admin.rpc('start_session_count', { p_session: session.id })).started, TEAMS)
} else {
  assert.equal(target, 'production'); assert.equal(process.env.LOAD_CONFIRM, 'TESTE', 'LOAD_CONFIRM=TESTE required')
  // Plan file written by the agent from the TESTE session: { url, anon, tare, items, teams: [{ id, name, pin, members: [{ name, pin, role }] }] }
  const plan = JSON.parse(readFileSync(process.env.LOAD_PLAN, 'utf8'))
  url = plan.url; anon = plan.anon; tare = plan.tare; items = plan.items
  teams = plan.teams.map(t => {
    const login = m => ({ label: t.name + ' ' + m.name, name: m.name, role: m.role, email: t.pin + m.pin + '@count.local', password: pinPassword(t.pin, m.pin) })
    return { id: t.id, name: t.name, independent: login(t.members.find(m => m.role === 'independent')),
      counters: t.members.filter(m => m.role === 'counter').map(login), products: items }
  })
}

// ---- devices -------------------------------------------------------------------------------
const devices = []
async function device(login, teamIds) {
  const client = createClient(url, anon, options)
  const signed = await timed('login', () => client.auth.signInWithPassword({ email: login.email, password: login.password }))
  assert.ok(!signed.error, login.label + ' login')
  await client.realtime.setAuth(signed.data.session.access_token)
  const d = { label: login.label, role: login.role, client, teamIds, reads: 0, events: 0, last: new Map(), subscribed: false }
  let running = false, again = false
  d.reload = async () => {
    if (running) { again = true; return }
    running = true
    do {
      again = false
      for (const team of teamIds) {
        const r = await timed(teamIds.length > 1 ? 'admin live read' : 'team read', () => client.rpc('read_team_count', { p_team: team }))
        d.reads++
        if (!r.error) d.last.set(team, r.data)
      }
    } while (again)
    running = false
  }
  const filter = teamIds.length > 1 ? 'team_id=in.(' + teamIds.join(',') + ')' : 'team_id=eq.' + teamIds[0]
  const channel = client.channel('team-count-' + teamIds.join(','))
  for (const table of TABLES) channel.on('postgres_changes', { event: '*', schema: 'public', table, filter }, () => { d.events++; events.received++; void d.reload() })
  await new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error(login.label + ' realtime subscribe timed out')), 30000)
    channel.subscribe(s => {
      if (s === 'SUBSCRIBED') { clearTimeout(t); d.subscribed = true; resolve() }
      else if (s === 'CHANNEL_ERROR' || s === 'TIMED_OUT') { errors['realtime ' + s] = (errors['realtime ' + s] ?? 0) + 1 }
    })
  })
  d.timer = setInterval(() => void d.reload(), 15000)
  d.channel = channel
  devices.push(d)
  return d
}

const started = Date.now()
console.log('Target ' + target + ': ' + teams.length + ' teams x (' + COUNTERS + ' counters + Independent)' + (admins.length ? ' + 2 admin live views' : '') + ', ' + SECONDS + ' s')
const allTeamIds = teams.map(t => t.id)
await Promise.all([
  ...admins.map(a => device(a, allTeamIds)),
  ...teams.flatMap(t => [device(t.independent, [t.id]), ...t.counters.map(c => device(c, [t.id]))]),
])
console.log('Devices connected: ' + devices.length + ' (' + devices.filter(d => d.subscribed).length + ' live connections) in ' + ((Date.now() - started) / 1000).toFixed(1) + ' s')
await Promise.all(devices.map(d => d.reload()))

// Like the real day: every phone waits on "Not started" until the admin presses Start session count.
if (target === 'production') {
  console.log('Waiting for "Start session count"...')
  const waitUntil = Date.now() + 15 * 60000
  while (!teams.every(t => devices.some(d => d.teamIds[0] === t.id && d.last.get(t.id)?.phase === 'counting'))) {
    assert.ok(Date.now() < waitUntil, 'Start session count was not pressed within 15 minutes')
    await delay(1000)
  }
  console.log('Started: every team is counting (' + ((Date.now() - started) / 1000).toFixed(1) + ' s after connecting)')
}

// ---- counting ------------------------------------------------------------------------------
const expected = new Map() // team:counter:brand -> { quantity, revision }
const stopAt = Date.now() + SECONDS * 1000
let saves = 0
await Promise.all(teams.flatMap(t => t.counters.map(async (c, ci) => {
  const d = devices.find(x => x.label === c.label)
  const queue = [...t.products].sort(() => Math.random() - 0.5)
  while (Date.now() < stopAt) {
    // Mostly new products; once all are counted, edit earlier ones (revision must advance).
    const item = queue.length ? queue.pop() : t.products[Math.floor(Math.random() * t.products.length)]
    const key = t.id + ':' + ci + ':' + item.brand_code
    const prev = expected.get(key)
    // BPU 1 takes units only; otherwise cases plus loose units below one case.
    const cases = item.bpu === 1 ? 0 : Math.floor(Math.random() * 30), units = item.bpu === 1 ? Math.floor(Math.random() * 200) : Math.floor(Math.random() * item.bpu)
    const r = await timed('save count', () => d.client.rpc('save_team_count', {
      p_team: t.id, p_command: randomUUID(), p_brand: item.brand_code, p_revision: prev ? prev.revision : null, p_parcel: prev ? prev.parcel : null,
      p_pallets: 0, p_cases: cases, p_units: units, p_weight: false,
      p_bpu: item.bpu, p_pallet_size: item.pallet_size, p_weight_avg: item.weight_avg, p_tare: tare, p_weighing: null,
    }))
    saves++
    if (!r.error) expected.set(key, { quantity: cases * item.bpu + units, revision: r.data.revision, parcel: r.data.parcel, team: t.id, counter: c.name, brand: item.brand_code })
    void d.reload() // the counter screen refreshes after its own save
    await delay(PAUSE[0] + Math.random() * (PAUSE[1] - PAUSE[0]))
  }
})))
const countingSeconds = (Date.now() - started) / 1000

// ---- settle and verify -----------------------------------------------------------------------
await delay(8000)
for (const d of devices) clearInterval(d.timer)
await Promise.all(devices.map(d => d.reload()))
await delay(2000)
let stale = 0, wrongValues = 0, missing = 0
for (const t of teams) {
  const want = [...expected.values()].filter(e => e.team === t.id)
  // Counters are blind (they see only their own counts): check the Independent and admin screens.
  for (const d of devices.filter(x => x.teamIds.includes(t.id) && x.role !== 'counter')) {
    const records = d.last.get(t.id)?.records ?? []
    for (const e of want) {
      const counter = d.last.get(t.id)?.members?.find(m => m.name === e.counter)
      const rec = records.find(r => r.brandCode === e.brand && r.membershipId === counter?.id)
      if (!rec) missing++
      else if (Number(rec.quantity) !== e.quantity) wrongValues++
      else if (String(rec.revision) !== String(e.revision)) stale++
    }
  }
}
for (const d of devices) { await d.client.removeChannel(d.channel); await d.client.realtime.disconnect() }

const summary = Object.fromEntries(Object.entries(latency).map(([op, l]) =>
  [op, { calls: l.length, p50_ms: Math.round(pct(l, 0.5)), p95_ms: Math.round(pct(l, 0.95)), max_ms: Math.round(Math.max(...l)) }]))
console.table(summary)
console.log('Saves attempted: ' + saves + ' (' + (saves / countingSeconds).toFixed(1) + ' per second); counts confirmed: ' + expected.size)
console.log('Live events received by all screens: ' + events.received + '; reads made: ' + devices.reduce((s, d) => s + d.reads, 0))
console.log('Errors: ' + (Object.keys(errors).length ? JSON.stringify(errors) : 'none'))
console.log('Monitor screens checked against the database: missing ' + missing + ', wrong value ' + wrongValues + ', stale revision ' + stale)
assert.equal(missing + wrongValues + stale, 0, 'Every Independent and admin screen ends with every confirmed count')
assert.equal(Object.keys(errors).filter(k => !k.startsWith('save count 40001')).length, 0, 'No error other than a visible "count changed" conflict')
console.log('PASS: load test, ' + teams.length + ' teams, ' + devices.length + ' devices, ' + SECONDS + ' s of nonstop counting')
process.exit(0)
