// WARNING (03/12): in production this script exhausted the free plan's connection pool and made the
// app unavailable for about 5 minutes. Run it in production only with Yuri's explicit go-ahead, at a quiet hour.
// End-of-count load (Yuri, 03/12): the teams of a load session finish at the same time, through
// the same database functions the screens call, each person with their own login:
//   counters ask to finish -> Independent accepts -> reconciles every difference -> submits ->
//   [admin accepts on the real screen] -> counters sign, Independent last -> [admin closes].
// The admin steps stay with a real admin (the script waits for them). A "team changed" conflict
// (40001) is retried with the current revision, as the screens do. Never logs PINs or tokens.
// Production only with LOAD_TARGET=production, LOAD_CONFIRM=TESTE and the plan file of team-load.mjs.
// LOAD_SERIAL=1 (04/12): just finish the session, gently: one login at a time, one team at a time.
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { readFileSync } from 'node:fs'
import { setTimeout as delay } from 'node:timers/promises'
import { createClient } from '@supabase/supabase-js'
import { pinPassword } from '../../lib/pin-credentials.ts'

assert.equal(process.env.LOAD_TARGET, 'production'); assert.equal(process.env.LOAD_CONFIRM, 'TESTE', 'LOAD_CONFIRM=TESTE required')
const plan = JSON.parse(readFileSync(process.env.LOAD_PLAN, 'utf8'))
const options = { auth: { persistSession: false, autoRefreshToken: false } }
const latency = {}, errors = {}, retries = { conflict: 0, poolTimeout: 0 }
// The free plan's connection pool can run out at a peak: the screen then shows "Not confirmed" and
// the person tries again. Count it (that is the risk being measured) and retry like a person.
const poolTimeout = e => /connection pool/i.test(e?.message ?? '')
const timed = async (op, call) => {
  const t = performance.now(); const r = await call()
  ;(latency[op] ??= []).push(performance.now() - t)
  if (r.error && poolTimeout(r.error)) retries.poolTimeout++
  else if (r.error && r.error.code !== '40001') { const k = op + ' ' + r.error.code + ' ' + (r.error.message ?? '').slice(0, 60); errors[k] = (errors[k] ?? 0) + 1 }
  return r
}
const pct = (l, p) => { const s = [...l].sort((a, b) => a - b); return s.length ? s[Math.min(s.length - 1, Math.floor(s.length * p))] : 0 }
const item = code => plan.items.find(i => i.brand_code === code)
const serial = process.env.LOAD_SERIAL === '1'
const each = async (list, work) => { if (!serial) return Promise.all(list.map(work)); const out = []; for (const x of list) out.push(await work(x)); return out }
const jitter = ms => serial ? 0 : Math.random() * ms

// People log in over about a minute, not in the same millisecond; a slow login is retried.
async function login(team, m) {
  await delay(serial ? 1500 : Math.random() * 60000)
  const client = createClient(plan.url, plan.anon, options)
  for (let i = 0; ; i++) {
    const r = await timed('login', () => client.auth.signInWithPassword({ email: team.pin + m.pin + '@count.local', password: pinPassword(team.pin, m.pin) }))
    if (!r.error) return client
    retries.loginRetry = (retries.loginRetry ?? 0) + 1
    assert.ok(i < 5, team.name + ' ' + m.name + ' login: ' + r.error.message); await delay(3000)
  }
}
const read = async (db, id) => {
  for (;;) {
    const r = await timed('team read', () => db.rpc('read_team_count', { p_team: id }))
    if (!r.error) return r.data
    assert.ok(poolTimeout(r.error), 'read ' + r.error.message); await delay(1000)
  }
}
// Same as the screens: on "team changed", read the current revision and try again.
async function withRevision(op, db, id, call) {
  for (let i = 0; i < 40; i++) {
    const state = await read(db, id)
    const r = await timed(op, () => call(state))
    if (!r.error) return r
    if (poolTimeout(r.error)) { await delay(1000); continue }
    if (r.error.code !== '40001') throw new Error(op + ': ' + r.error.message)
    retries.conflict++; await delay(100 + Math.random() * 300)
  }
  throw new Error(op + ': still conflicting after 20 tries')
}
const waitPhase = async (db, id, phase, minutes) => {
  const until = Date.now() + minutes * 60000
  while ((await read(db, id)).phase !== phase) { assert.ok(Date.now() < until, 'phase ' + phase + ' not reached'); await delay(2000) }
}

const started = Date.now()
const teams = await each(plan.teams, async t => ({
  ...t, counters: await each(t.members.filter(m => m.role === 'counter'), async m => ({ ...m, db: await login(t, m) })),
  independent: await (async m => ({ ...m, db: await login(t, m) }))(t.members.find(m => m.role === 'independent')),
}))
console.log('Logged in: ' + teams.length + ' teams, ' + teams.reduce((s, t) => s + t.counters.length + 1, 0) + ' people')

// 1. Every counter asks to finish while every Independent accepts as requests arrive.
await each(teams, async t => {
  const ind = t.independent.db
  await Promise.all([
    ...t.counters.map(async c => { await delay(jitter(30000)); const done = await read(c.db, t.id); if (done.finishState !== 'counting') return; await withRevision('finish request', c.db, t.id, s =>
      c.db.rpc('request_team_finish', { p_team: t.id, p_membership: s.membershipId, p_expected_revision: s.revision, p_command: randomUUID() })) }),
    (async () => {
      const until = Date.now() + 10 * 60000
      for (;;) {
        const s = await read(ind, t.id)
        if (s.phase === 'reconciling') return
        assert.ok(Date.now() < until, t.name + ' finish not completed')
        for (const m of s.members.filter(m => m.role === 'counter' && m.finishState === 'requested'))
          await withRevision('finish accept', ind, t.id, now => ind.rpc('decide_team_finish',
            { p_team: t.id, p_membership: m.id, p_accept: true, p_expected_revision: now.revision, p_command: randomUUID() }))
        await delay(2000)
      }
    })(),
  ])
})
console.log('PASS: every finish requested and accepted; all teams checking differences (' + ((Date.now() - started) / 1000).toFixed(0) + ' s)')

// 2. Each Independent reconciles every difference (the first counter's value) and submits.
let reconciled = 0
await each(teams, async t => {
  const ind = t.independent.db
  if ((await read(ind, t.id)).phase !== 'reconciling') return // already submitted in an earlier run
  let comparison
  for (;;) {
    comparison = await timed('comparison read', () => ind.rpc('read_team_comparison', { p_team: t.id }))
    if (!comparison.error) break
    assert.ok(poolTimeout(comparison.error), 'comparison ' + comparison.error.message); await delay(1000)
  }
  for (const row of comparison.data.filter(r => r.status !== 'equal' && !r.reconciliation)) {
    const it = item(row.brandCode), q = Number(row.cells.find(c => c.quantity != null).quantity)
    await withRevision('reconcile', ind, t.id, s => ind.rpc('save_team_reconciliation', {
      p_team: t.id, p_command: randomUUID(), p_brand: row.brandCode, p_expected_revision: s.revision,
      p_pallets: 0, p_cases: Math.floor(q / it.bpu), p_units: q % it.bpu, p_weight: false,
      p_bpu: it.bpu, p_pallet_size: it.pallet_size, p_weight_avg: it.weight_avg, p_tare: plan.tare, p_weighing: null }))
    reconciled++
  }
  await withRevision('submit', ind, t.id, s => ind.rpc('submit_team_reconciliation', { p_team: t.id, p_expected_revision: s.revision, p_command: randomUUID() }))
  if (serial) console.log(t.name + ': submitted')
})
console.log('PASS: ' + reconciled + ' differences reconciled; every team submitted to the admin (' + ((Date.now() - started) / 1000).toFixed(0) + ' s)')
console.log('ADMIN: press "Accept result" on every team now.')

// 3. As each team is accepted, its counters sign at once and the Independent signs last.
await each(teams, async t => {
  await waitPhase(t.independent.db, t.id, 'signing', 30)
  const sign = async p => {
    const s = await timed('signing read', () => p.db.rpc('read_team_signing', { p_team: t.id }))
    assert.ok(!s.error, 'signing read ' + s.error?.message)
    for (;;) {
      const r = await timed('sign', () => p.db.rpc('sign_team_result', { p_team: t.id, p_version: s.data.versionId, p_command: randomUUID() }))
      if (!r.error) break
      assert.ok(poolTimeout(r.error), t.name + ' ' + p.name + ' sign: ' + r.error.message); await delay(1000)
    }
  }
  await Promise.all(t.counters.map(sign))
  await sign(t.independent)
  console.log(t.name + ': all signed')
})
console.log('PASS: every team signed (' + ((Date.now() - started) / 1000).toFixed(0) + ' s)')
console.log('ADMIN: press "Confirm and close team" on every team, then "Acknowledge and close the count".')

console.table(Object.fromEntries(Object.entries(latency).map(([op, l]) =>
  [op, { calls: l.length, p50_ms: Math.round(pct(l, 0.5)), p95_ms: Math.round(pct(l, 0.95)), max_ms: Math.round(Math.max(...l)) }])))
console.log('Team-changed conflicts retried: ' + retries.conflict + '; pool timeouts retried: ' + retries.poolTimeout + '; logins retried: ' + (retries.loginRetry ?? 0) + '; errors: ' + (Object.keys(errors).length ? JSON.stringify(errors) : 'none'))
assert.equal(Object.keys(errors).length, 0, 'No error other than retried conflicts')
process.exit(0)
