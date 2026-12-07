// Every admin screen, on a laptop and a tablet, in a disposable database (Yuri, 07/12): no button may be
// a flat graphite rectangle and no screen may scroll sideways. One video per device plus a screenshot per screen.
// Team and signing screens are covered inside rehearsal-video.mjs. Synthetic data only.
import assert from 'node:assert/strict'
import { mkdirSync, writeFileSync } from 'node:fs'
import { randomUUID } from 'node:crypto'
import { LAPTOP, all, assertButtonsLookLikeButtons, assertNoSidewaysScroll, base, checked, composeGrid, designScan, disposableSupabase, failureShots, openDevices, pace, startApp } from './multi-device.mjs'

const TABLET = { width: 820, height: 1180 }
const { status, db } = disposableSupabase()
const videoDir = process.env.VIDEO_DIR
const wh = checked(await db.from('warehouses').insert({ name: 'Screen check' }).select('id').single())
checked(await db.from('inventory_items').insert([1, 2, 3].map(n => ({ brand_code: 'BTN-00' + n, brand_name: 'Button test ' + n, bpu: 12, pallet_size: 50,
  weight_avg: 0, brand_active: true, warehouse_id: wh.id, category: 'Test', category1: 'Test' }))))
const email = 'button-admin-' + randomUUID() + '@example.invalid', password = randomUUID() + 'aA!9'
const user = checked(await db.auth.admin.createUser({ email, password, email_confirm: true, user_metadata: { full_name: 'Admin' } })).user
checked(await db.from('app_user_access').insert({ user_id: user.id, access_kind: 'admin' }))

const { browser, stop, lastLog } = await startApp(status)
const serverErrors = []
let devices = [], stage = 'start'
const SCREENS = ['/admin', '/admin/inventario', '/admin/upload', '/admin/settings', '/admin/solo', '/admin/sessao/solo', '/admin/sessoes', '/admin/audit']
try {
  devices = await openDevices(browser, [['Admin laptop', LAPTOP], ['Admin tablet', TABLET]], videoDir, serverErrors)
  if (videoDir) mkdirSync(videoDir + '/screens', { recursive: true })
  await all(devices, async ({ p }) => {
    await p.goto(base + '/login')
    await p.getByRole('button', { name: 'Log In as Admin', exact: true }).click()
    await p.locator('[name="email"]').fill(email); await p.locator('[name="password"]').fill(password)
    await p.getByRole('button', { name: 'Log In', exact: true }).click(); await p.waitForURL(base + '/admin')
  })
  await all(devices, async ({ p, label }) => {
    for (const path of SCREENS) {
      stage = label + ' ' + path
      await p.goto(base + path, { waitUntil: 'load' })
      await pace()
      await assertButtonsLookLikeButtons(p, label + ' ' + path)
      await assertNoSidewaysScroll(p, label + ' ' + path)
      if (videoDir) await p.screenshot({ path: videoDir + '/screens/' + label.replace(/ /g, '-') + path.replace(/\//g, '_') + '.png', fullPage: true })
      console.log('PASS: ' + label + ' ' + path)
    }
  })
  // impeccable detector, one device at a time so the DevTools target is unambiguous (report only).
  if (process.env.DESIGN_SCAN_PORT) {
    const findings = []
    for (const { p, label } of devices) {
      for (const other of devices) if (other.p !== p) await other.p.goto('about:blank')
      for (const path of SCREENS) {
        stage = 'design scan ' + label + ' ' + path
        await p.goto(base + path, { waitUntil: 'load' }); await pace()
        findings.push(...designScan(base + path, label))
      }
    }
    const dir = videoDir ?? process.env.SCREENSHOT_DIR ?? '.'
    mkdirSync(dir, { recursive: true })
    writeFileSync(dir + '/design-findings.json', JSON.stringify(findings, null, 1))
    const count = {}
    for (const f of findings) count[f.antipattern] = (count[f.antipattern] ?? 0) + 1
    console.log('DESIGN SCAN (report only): ' + findings.length + ' findings ' + JSON.stringify(count))
  }
  assert.deepEqual(serverErrors, [], 'No server error on any screen')
} catch (error) {
  console.error('Last server log lines:\n' + lastLog())
  await failureShots(devices)
  throw new Error('Button look failed at: ' + stage + ' [' + error?.name + '] ' + String(error?.message ?? '').split('\n')[0])
} finally {
  await Promise.all(devices.map(x => x.context.close()))
  await browser.close()
  stop()
}
if (videoDir) composeGrid(videoDir, ['Admin laptop', 'Admin tablet'], [], 'button-look.mp4')
