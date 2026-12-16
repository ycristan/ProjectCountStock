// Login cards on Zebra labels 101 × 51 mm (Yuri, 16/12): one card per label, every label names its team,
// nothing spills out of a label, and the print output has exactly one 101 × 51 mm page per card (no blank
// label at the end). A4 stays one click away as the fallback. Admin on a laptop and a tablet.
// Disposable runner only; synthetic data and throwaway PINs. VIDEO_DIR set: videos, screenshots and the labels PDF.
import assert from 'node:assert/strict'
import { mkdirSync, writeFileSync } from 'node:fs'
import { randomUUID } from 'node:crypto'
import { createClient } from '@supabase/supabase-js'
import { LAPTOP, all, assertButtonsLookLikeButtons, assertNoSidewaysScroll, base, checked, composeGrid, disposableSupabase, failureShots,
  openDevices, options, pace, startApp } from './multi-device.mjs'

const TABLET = { width: 820, height: 1180 }
const MM = 96 / 25.4 // CSS px per mm
const { status, db } = disposableSupabase()
const videoDir = process.env.VIDEO_DIR
const suffix = randomUUID().slice(0, 6)
const wh = checked(await db.from('warehouses').insert({ name: 'Labels ' + suffix }).select('id').single())
const session = checked(await db.from('count_sessions').insert({ warehouse_id: wh.id, title: 'Labels test' }).select('id').single())
const email = 'labels-admin-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin' } })).user
checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))
// The long names prove a label never spills: they must wrap or be cut inside the label.
const TEAMS = [
  { name: 'Chiller Room North Mezzanine Level Two A', people: ['Alice', 'Ben', 'Carla'] },
  { name: 'Chiller Room North Mezzanine Level Two B', people: ['Maria Fernanda de Oliveira Albuquerque Santos', 'Ben', 'Carla'] },
]

// Every piece of text must sit inside its label, and the name line must end above the PIN boxes.
const measure = p => p.locator('.zl').evaluateAll(els => els.map(el => {
  const box = el.getBoundingClientRect(), r = s => el.querySelector(s).getBoundingClientRect()
  const spill = [...el.querySelectorAll('.zl-team, .zl-who, .zl-num, .zl-cap, .zl-qr svg')].filter(x => {
    const b = x.getBoundingClientRect()
    return b.left < box.left - 0.5 || b.right > box.right + 0.5 || b.top < box.top - 0.5 || b.bottom > box.bottom + 0.5 ||
      (x.tagName !== 'svg' && x.scrollWidth > x.clientWidth + 1)
  }).map(x => x.className.baseVal ?? x.className)
  if (r('.zl-who').bottom > r('.zl-pins').top + 0.5) spill.push('name overlaps PINs')
  if (r('.zl-name').top < r('.zl-role').bottom - 0.5) spill.push('name not on the line below the role')
  return { w: box.width, h: box.height, team: el.querySelector('.zl-team').textContent, text: el.textContent, qr: !!el.querySelector('.zl-qr svg'), spill }
}))

const { browser, stop, lastLog } = await startApp(status)
const serverErrors = []
let stage = 'start', devices = []
const phase = async (name, work) => { stage = name; await work(); console.log('PASS: ' + name) }
try {
  devices = await openDevices(browser, [['Admin laptop', LAPTOP], ['Admin tablet', TABLET]], videoDir, serverErrors)
  const [laptop, tablet] = devices
  await all(devices, async ({ p }) => {
    await p.goto(base + '/login')
    await p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await p.locator('[name="email"]').fill(email); await p.locator('[name="password"]').fill(password)
    await p.getByRole('button', { name: 'Log In', exact: true }).click(); await p.waitForURL(base + '/admin')
  })

  await phase('admin creates 2 teams of 3', async () => {
    const p = laptop.p
    await p.goto(base + '/admin/sessao/' + session.id + '/equipes?n=2')
    for (const [t, team] of TEAMS.entries()) {
      await p.locator('[name="team_' + t + '_name"]').fill(team.name)
      for (let j = 0; j < 3; j++) await p.locator('[name="team_' + t + '_member_' + j + '"]').fill(team.people[j])
    }
    await pace()
    await p.getByRole('button', { name: 'Create Teams and Generate Logins', exact: true }).click()
    await p.getByRole('heading', { name: 'Logins Generated', exact: true }).waitFor()
  })

  const reader = createClient(status.API_URL, status.ANON_KEY, options)
  checked(await reader.auth.signInWithPassword({ email, password }))
  const plan = checked(await reader.rpc('read_team_setup', { p_session: session.id })).plan
  const expected = plan.flatMap(t => t.members.map(m => ({ team: t.name, pin: m.pin })))
  assert.equal(expected.length, 6, 'six members in the plan')

  await phase('"Print login cards" opens one label per card on both screens', async () => {
    await laptop.p.getByRole('link', { name: 'Print login cards', exact: true }).click()
    await laptop.p.waitForURL(u => u.pathname === '/admin/sessao/' + session.id + '/imprimir')
    await tablet.p.goto(base + '/admin/sessao/' + session.id + '/imprimir')
    await all(devices, async ({ p, label }) => {
      await p.getByText('6 cards').waitFor()
      await p.getByRole('link', { name: 'Zebra label 101 × 51 mm', exact: true }).and(p.locator('[aria-current="page"]')).waitFor()
      await pace()
      const labels = await measure(p)
      assert.equal(labels.length, 6, label + ': one label per card')
      for (const l of labels) {
        assert.ok(Math.abs(l.w - 101 * MM) < 1 && Math.abs(l.h - 51 * MM) < 1, label + ': label is 101 × 51 mm, got ' + l.w + ' × ' + l.h)
        assert.deepEqual(l.spill, [], label + ': text spills out of the label of ' + l.team)
        assert.ok(l.qr, label + ': every label has the QR code')
      }
      for (const e of expected) assert.ok(labels.some(l => l.team === e.team && l.text.includes(e.pin)), label + ': label with team name and personal PIN')
      await assertButtonsLookLikeButtons(p, label + ' labels')
      await assertNoSidewaysScroll(p, label + ' labels')
      if (videoDir) { mkdirSync(videoDir + '/screens', { recursive: true }); await p.screenshot({ path: videoDir + '/screens/' + label.replace(/ /g, '-') + '-labels.png', fullPage: true }) }
    })
  })

  await phase('print output: exactly one 101 × 51 mm page per card, no app header', async () => {
    const p = laptop.p
    await p.emulateMedia({ media: 'print' })
    assert.equal(await p.locator('header, aside, .bottom-bar, .no-print').evaluateAll(els => els.filter(el => el.getClientRects().length).length), 0, 'only labels print')
    for (const l of await measure(p)) assert.deepEqual(l.spill, [], 'printed label of ' + l.team + ' spills')
    await p.evaluate(() => document.querySelectorAll('body > div[aria-hidden="true"]').forEach(b => b.remove())) // video name badge, not part of the app
    const pdf = await p.pdf({ preferCSSPageSize: true, printBackground: true })
    const out = videoDir ?? process.env.SCREENSHOT_DIR
    if (out) { mkdirSync(out, { recursive: true }); writeFileSync(out + '/login-labels.pdf', pdf) } // synthetic PINs only
    await p.emulateMedia({ media: 'screen' })
    const text = pdf.toString('latin1')
    const pages = text.match(/\/Type\s*\/Page(?![s\w])/g) ?? []
    assert.equal(pages.length, 6, 'one page (label) per card, no blank label: got ' + pages.length)
    const boxes = [...text.matchAll(/\/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]/g)].map(m => [Number(m[1]), Number(m[2])])
    assert.ok(boxes.length >= 6, 'page sizes found')
    for (const [w, h] of boxes) assert.ok(Math.abs(w - 101 / 25.4 * 72) < 1.5 && Math.abs(h - 51 / 25.4 * 72) < 1.5, 'page is 101 × 51 mm, got ' + w + ' × ' + h + ' pt')
  })

  await phase('A4 sheet stays available as the fallback, and back to labels', async () => {
    await all(devices, async ({ p, label }) => {
      await p.getByRole('link', { name: 'A4 sheet', exact: true }).click()
      await p.waitForURL(u => u.searchParams.get('format') === 'a4')
      for (const t of TEAMS) await p.getByRole('heading', { name: t.name, exact: true }).waitFor()
      assert.equal(await p.locator('.zl').count(), 0, label + ': A4 sheet, not labels')
      await pace()
      await p.getByRole('link', { name: 'Zebra label 101 × 51 mm', exact: true }).click()
      await p.waitForURL(u => !u.searchParams.has('format'))
      await p.locator('.zl').first().waitFor()
      await pace()
    })
  })

  assert.deepEqual(serverErrors, [], 'No server error on any screen')
} catch (error) {
  console.error('Last server log lines:\n' + lastLog())
  await failureShots(devices)
  throw new Error('Print labels failed at: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0])
} finally {
  await Promise.all(devices.map(x => x.context.close()))
  await browser.close()
  stop()
}
if (videoDir) composeGrid(videoDir, ['Admin laptop', 'Admin tablet'], [], 'print-labels.mp4')
