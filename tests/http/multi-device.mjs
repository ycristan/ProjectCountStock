// Shared pieces of the multi-device browser tests (nine users, session start): the built app on a
// disposable Supabase, one isolated browser context per person, optional video per device and a grid.
// Disposable runner only; synthetic data; never a remote URL.
import assert from 'node:assert/strict'
import { execFileSync, spawn } from 'node:child_process'
import { existsSync, mkdirSync, readdirSync } from 'node:fs'
import { setTimeout as delay } from 'node:timers/promises'
import { createClient } from '@supabase/supabase-js'

export const PHONE = { width: 390, height: 844 }, LAPTOP = { width: 1280, height: 800 }
export const base = 'http://127.0.0.1:3100'
export const options = { auth: { persistSession: false, autoRefreshToken: false } }
export const checked = r => { if (r.error) throw new Error('Fixture failed: ' + r.error.message); return r.data }
export const all = (list, work) => Promise.all(list.map(work))
export const pace = () => delay(Number(process.env.VIDEO_PACE_MS ?? 0)) // readable video; everyone still acts at once
export const confirmInApp = async p => { await p.locator('dialog[open] [data-confirm]').click(); await p.locator('dialog[open]').waitFor({ state: 'detached' }) }
export const hold = async (p, name) => {
  await p.getByRole('button', { name, exact: true }).focus(); await p.keyboard.down('Space'); await delay(4300); await p.keyboard.up('Space')
}
export async function until(check, label) {
  for (let i = 0; i < 240; i++) { if (await check().catch(() => false)) return; await delay(250) }
  throw new Error('Timed out: ' + label)
}

export function disposableSupabase() {
  assert.equal(process.env.GITHUB_ACTIONS, 'true', 'Disposable runner required')
  const status = JSON.parse(execFileSync('supabase', ['status', '-o', 'json'], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }))
  assert.equal(new URL(status.API_URL).origin, 'http://127.0.0.1:54321')
  return { status, db: createClient(status.API_URL, status.SERVICE_ROLE_KEY, options) }
}

export async function startApp(status) {
  const env = { ...process.env, NEXT_PUBLIC_SUPABASE_URL: status.API_URL, NEXT_PUBLIC_SUPABASE_ANON_KEY: status.ANON_KEY,
    SUPABASE_SERVICE_ROLE_KEY: status.SERVICE_ROLE_KEY, VERCEL_ENV: 'preview', NEXT_TELEMETRY_DISABLED: '1', TEAM_SETUP_ENABLED: 'true' }
  delete env.NEXT_PUBLIC_SENTRY_DSN; delete env.SENTRY_AUTH_TOKEN
  if (!process.env.SKIP_BUILD) execFileSync('npm', ['run', 'build'], { env, stdio: 'inherit', timeout: 300000 })
  const app = spawn(process.execPath, ['node_modules/next/dist/bin/next', 'start', '-H', '127.0.0.1', '-p', '3100'], { env, stdio: 'pipe' })
  let log = '' // in memory only: never publish cookies, keys or PINs
  for (const s of [app.stdout, app.stderr]) s.on('data', c => { log = (log + c).slice(-20000) })
  let ready = false
  for (let i = 0; i < 60 && !ready; i++) { try { ready = (await fetch(base + '/login')).ok } catch {} if (!ready) await delay(1000) }
  assert.ok(ready, 'Next server must start')
  const { chromium } = await import('/tmp/count-stock-browser/node_modules/playwright/index.mjs')
  // DESIGN_SCAN_PORT: open a DevTools port so the impeccable detector can read the logged-in pages as rendered.
  const port = process.env.DESIGN_SCAN_PORT
  const browser = await chromium.launch(port ? { args: ['--remote-debugging-port=' + port] } : {})
  return { browser, stop: () => app.kill('SIGTERM'),
    lastLog: () => log.split('\n').filter(l => !/@count\.local|password/i.test(l)).slice(-15).join('\n') }
}

// One isolated context per person, all opened together so the videos stay on the same clock.
export async function openDevices(browser, specs, videoDir, serverErrors) {
  return Promise.all(specs.map(async ([label, size]) => {
    if (videoDir) mkdirSync(videoDir + '/raw/' + label, { recursive: true })
    const context = await browser.newContext({ viewport: size, ...(videoDir ? { recordVideo: { dir: videoDir + '/raw/' + label, size } } : {}) })
    // Name badge for the video only; aria-hidden and click-through, so no check can see or hit it.
    if (videoDir) await context.addInitScript(text => addEventListener('DOMContentLoaded', () => {
      const badge = document.createElement('div'); badge.textContent = text; badge.setAttribute('aria-hidden', 'true')
      badge.style.cssText = 'position:fixed;top:4px;right:4px;z-index:99999;pointer-events:none;background:#B42318;color:#fff;font:600 13px system-ui;padding:3px 8px;border-radius:4px'
      document.body.appendChild(badge)
    }), label)
    const p = await context.newPage(); p.setDefaultTimeout(60000)
    p.on('response', r => { if (r.status() >= 500) serverErrors.push(label + ' ' + r.status() + ' ' + new URL(r.url()).pathname) })
    return { label, context, p }
  }))
}

// Synthetic screens of every device at a failure.
export async function failureShots(devices) {
  const dir = process.env.SCREENSHOT_DIR
  if (!dir) return
  mkdirSync(dir, { recursive: true })
  await Promise.all(devices.filter(Boolean).map(x =>
    x.p.screenshot({ path: dir + '/failure-' + x.label.replace(/ /g, '-') + '.png', fullPage: true }).catch(() => {})))
}

// Grid on one clock: laptops side by side on top, phones below in rows of seven.
export function composeGrid(videoDir, laptops, phones, name) {
  const order = [...laptops, ...phones]
  const files = order.map(l => { const d = videoDir + '/raw/' + l; return d + '/' + readdirSync(d).find(f => f.endsWith('.webm')) })
  assert.ok(files.every(existsSync), 'one video per person')
  const lw = Math.min(960, Math.floor(1920 / laptops.length / 2) * 2), lh = Math.round(lw * 0.625 / 2) * 2
  const rows = Math.ceil(phones.length / 7), height = lh + rows * 594
  const scale = files.map((_, i) => '[' + i + ':v]' + (i < laptops.length ? 'scale=' + lw + ':' + lh : 'scale=274:594') + ',setpts=PTS-STARTPTS[v' + i + ']').join(';')
  const layout = [...laptops.map((_, i) => i * lw + '_0'), ...phones.map((_, i) => (i % 7) * 274 + '_' + (lh + Math.floor(i / 7) * 594))].join('|')
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', ...files.flatMap(f => ['-i', f]), '-filter_complex',
    scale + ';' + order.map((_, i) => '[v' + i + ']').join('') + 'xstack=inputs=' + order.length + ':layout=' + layout + ':fill=black,pad=1920:' + height + '[out]',
    '-map', '[out]', '-r', '25', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'veryfast', videoDir + '/' + name], { stdio: 'inherit' })
  console.log('Video: ' + name + ' plus one webm per person')
}

// Buttons must look like buttons (Yuri, 07/12): the flat graphite fill with no edge or shadow read as a label.
// Header and bottom bar are dark on purpose and are not buttons of the page.
export async function flatGraphiteButtons(p) {
  return p.evaluate(() => [...document.querySelectorAll('button, a')].filter(el => !el.closest('header, nav, [data-bottom-bar]') && el.offsetParent !== null)
    .filter(el => { const c = getComputedStyle(el); return c.backgroundColor === 'rgb(53, 53, 53)' && c.boxShadow === 'none' && /font-display/.test(el.className) })
    .map(el => (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 40)))
}
export async function assertButtonsLookLikeButtons(p, where) {
  const flat = await flatGraphiteButtons(p)
  assert.deepEqual(flat, [], where + ': flat graphite buttons found')
}

// No screen may push the page sideways; a wide table scrolls inside its own card (Yuri, 07/12).
export async function assertNoSidewaysScroll(p, where) {
  const { page, view } = await p.evaluate(() => ({ page: document.documentElement.scrollWidth, view: window.innerWidth }))
  assert.ok(page <= view, where + ': page is ' + page + 'px wide on a ' + view + 'px screen')
}

// iOS 26 leaves fixed and sticky bars mid-screen after the keyboard closes, and skipped rows stay blank
// (production count of 30/12). Chromium cannot reproduce the bug, so the counting screens may not use
// either; only the header, which sits at the top, may stick.
export async function assertNothingFloats(p, where) {
  const found = await p.evaluate(() => [...document.body.querySelectorAll('*')].filter(el => {
    if (el.closest('header, dialog, [role=dialog], [aria-hidden=true], next-route-announcer, nextjs-portal') || !el.getClientRects().length) return false
    const c = getComputedStyle(el)
    return c.position === 'fixed' || c.position === 'sticky' || c.contentVisibility === 'auto'
  }).map(el => el.tagName + ' ' + (el.textContent || '').trim().slice(0, 40)))
  assert.deepEqual(found, [], where + ': floating or skipped elements')
}

// impeccable detector over a rendered page (Yuri, 07/12). Report only for now: findings are collected,
// never fail the run. Needs DESIGN_SCAN_PORT and the skill's launcher; telemetry stays off.
export function designScan(pageUrlPart, viewport) {
  const port = process.env.DESIGN_SCAN_PORT
  if (!port) return []
  const env = { ...process.env, DO_NOT_TRACK: '1', IMPECCABLE_NO_TELEMETRY: '1' }
  let out
  try {
    out = execFileSync('sh', ['.claude/skills/impeccable/scripts/impeccable', 'detect', '--json', '--cdp', port, '--target', pageUrlPart],
      { env, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 120000 })
  } catch (error) {
    if (error.status !== 2) return [{ antipattern: 'scan-failed', name: 'Scan failed', description: String(error.stderr || error.message).slice(0, 300), viewport }]
    out = error.stdout
  }
  return JSON.parse(out || '[]').map(f => ({ ...f, viewport, page: pageUrlPart }))
}
