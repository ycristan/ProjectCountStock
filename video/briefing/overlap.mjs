// Finds frames where two visible pieces of the stage cover each other (text over text, text over a picture or the phone).
// node overlap.mjs [step]   (HTML=v5.html by default) -> lists time, the two elements and the overlap size.
import { pathToFileURL } from 'node:url'
const { chromium } = await import(process.env.PW ?? 'playwright')
const step = Number(process.argv[2] ?? 0.25)
const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } })
await page.goto(pathToFileURL(new URL(process.env.HTML ?? 'v5.html', import.meta.url).pathname).href)
await page.evaluate(() => document.fonts.ready)
const found = await page.evaluate(step => {
  const clips = [...document.querySelectorAll('#stage > .clip:not(.fx)')].map(e => ({ e, s: +e.dataset.start, d: +e.dataset.duration }))
  const all = [...document.querySelectorAll('#root [data-start]')].filter(e => e.tagName !== 'AUDIO').map(e => ({ e, s: +e.dataset.start, d: +e.dataset.duration }))
  const cut = new Set(), tl = window.__timelines.main, end = +document.getElementById('root').dataset.duration, out = []
  const alpha = e => { let a = 1; for (let n = e; n && n.id !== 'root'; n = n.parentElement) { const cs = getComputedStyle(n); if (cs.visibility === 'hidden' || cs.display === 'none') return 0; a *= +cs.opacity } return a }
  const box = c => {
    // the phone counts as its screen; anything else as the union of its painted children
    const t = c.e.classList.contains('phone') ? c.e.querySelector('.scr') : c.e
    // painted parts: text, pictures, and any box with a border or a background
    const painted = n => { if (n.childElementCount === 0 || n.tagName === 'svg' || n.tagName === 'IMG') return true
      const cs = getComputedStyle(n); return parseFloat(cs.borderTopWidth) > 0 || cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || cs.backgroundImage !== 'none' }
    const parts = [t, ...t.querySelectorAll('*')].filter(n => n.closest('svg') === n || !n.closest('svg')).filter(painted)
    let r = null
    for (const n of parts) { const b = n.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue
      r = r ? { l: Math.min(r.l, b.left), t: Math.min(r.t, b.top), r: Math.max(r.r, b.right), b: Math.max(r.b, b.bottom) } : { l: b.left, t: b.top, r: b.right, b: b.bottom } }
    if (r && !c.e.classList.contains('phone') && (r.l < -2 || r.t < -2 || r.r > 1922 || r.b > 932)) cut.add(name(c))
    return r && { l: Math.max(r.l, 0), t: Math.max(r.t, 0), r: Math.min(r.r, 1920), b: Math.min(r.b, 930) }
  }
  const name = c => (c.e.className.replace('clip', '').trim() || 'div') + ' "' + c.e.textContent.trim().slice(0, 28) + '"'
  for (let t = 0; t < end; t += step) {
    for (const { e, s, d } of all) e.style.visibility = t >= s && t < s + d ? '' : 'hidden'
    tl.seek(t, false)
    const vis = clips.filter(c => t >= c.s && t < c.s + c.d && alpha(c.e) > 0.15).map(c => ({ c, r: box(c) })).filter(x => x.r)
    for (let i = 0; i < vis.length; i++) for (let j = i + 1; j < vis.length; j++) {
      const a = vis[i].r, b = vis[j].r, w = Math.min(a.r, b.r) - Math.max(a.l, b.l), h = Math.min(a.b, b.b) - Math.max(a.t, b.t)
      if (w > 4 && h > 4) out.push(`${t.toFixed(2)}s  ${name(vis[i].c)}  x  ${name(vis[j].c)}  ${Math.round(w)}x${Math.round(h)}`)
    }
  }
  return [...out, ...[...cut].map(n => '0s  CUT AT THE STAGE EDGE: ' + n + '  0x0')]
}, step)
// one line per pair: first and last time it happens, largest overlap
const groups = new Map()
for (const l of found) { const [, t, pair, w, h] = l.match(/^([\d.]+)s  (.*)  (\d+)x(\d+)$/)
  const g = groups.get(pair) ?? { a: t, b: t, w: 0, h: 0 }; g.b = t; g.w = Math.max(g.w, +w); g.h = Math.max(g.h, +h); groups.set(pair, g) }
console.log([...groups].map(([p, g]) => `${g.a}s-${g.b}s  ${p}  up to ${g.w}x${g.h}px`).join('\n') || 'no overlaps')
await browser.close()
