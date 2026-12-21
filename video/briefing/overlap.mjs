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
  // painted pieces of one clip: each run of text (its glyph box), each drawing (union of its shapes), each picture
  const SKIP = '.hl, .timer, .wl, .card7, .ring, .tap'
  const inner = root => {
    const items = []
    for (const n of root.querySelectorAll('*')) {
      if (n.closest(SKIP) || alpha(n) < 0.15) continue
      if (n.tagName === 'svg' && !n.parentElement.closest('svg')) {
        let r = null
        for (const k of n.querySelectorAll('*')) { if (!k.getBBox || k.tagName === 'g' || k.tagName === 'text') continue; const b = k.getBoundingClientRect(); if (b.width < 1 && b.height < 1) continue
          r = r ? { l: Math.min(r.l, b.left), t: Math.min(r.t, b.top), r: Math.max(r.r, b.right), b: Math.max(r.b, b.bottom) } : { l: b.left, t: b.top, r: b.right, b: b.bottom } }
        if (r) items.push({ n, r, k: 'drawing' })
      } else if (n.tagName === 'IMG') { const b = n.getBoundingClientRect(); items.push({ n, r: { l: b.left, t: b.top, r: b.right, b: b.bottom }, k: 'picture' }) }
      else if (!n.closest('svg')) for (const tn of n.childNodes) if (tn.nodeType === 3 && tn.textContent.trim()) {
        const rg = document.createRange(); rg.selectNodeContents(tn); const b = rg.getBoundingClientRect()
        // the range box is the font's content area (1.3em in IBM Plex); the ink sits 0.27em lower at the top,
        // and 0.25em higher at the bottom unless a letter hangs below the line
        const fs = parseFloat(getComputedStyle(n).fontSize), tx = tn.textContent, down = /[gjpqy,;()]/.test(tx) ? 0.07 : 0.25
        if (b.width > 1) items.push({ n, r: { l: b.left, t: b.top + 0.27 * fs, r: b.right, b: b.bottom - down * fs }, k: '"' + tx.trim().slice(0, 16) + '"' })
      }
    }
    const res = []
    for (let i = 0; i < items.length; i++) for (let j = i + 1; j < items.length; j++) {
      const a = items[i], b = items[j]; if (a.n === b.n || a.n.contains(b.n) && a.k === 'drawing' || b.n.contains(a.n) && b.k === 'drawing') continue
      const w = Math.min(a.r.r, b.r.r) - Math.max(a.r.l, b.r.l), h = Math.min(a.r.b, b.r.b) - Math.max(a.r.t, b.r.t)
      if (w > 3 && h > 3) res.push([a.k + (a.k === 'drawing' ? '#' + i : ''), b.k + (b.k === 'drawing' ? '#' + j : ''), Math.round(w), Math.round(h)])
    }
    return res
  }
  const name = c => (c.e.className.replace('clip', '').trim() || 'div') + ' "' + c.e.textContent.trim().slice(0, 28) + '"'
  for (let t = 0; t < end; t += step) {
    for (const { e, s, d } of all) e.style.visibility = t >= s && t < s + d ? '' : 'hidden'
    tl.seek(t, false)
    const vis = clips.filter(c => t >= c.s && t < c.s + c.d && alpha(c.e) > 0.15).map(c => ({ c, r: box(c) })).filter(x => x.r)
    // inside one clip: text, drawings and pictures must not cover each other (a number over a pallet)
    for (const { c } of vis) { if (c.e.classList.contains('phone')) continue
      for (const [p, q, w, h] of inner(c.e)) out.push(`${t.toFixed(2)}s  INSIDE ${name(c)}: ${p}  x  ${q}  ${w}x${h}`) }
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
