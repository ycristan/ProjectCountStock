// Renders index.html frame by frame (Playwright + ffmpeg), without the HyperFrames CLI or any network.
// node render.mjs frames <t1,t2,...> <outDir>     -> PNG stills, to check the layout
// node render.mjs video <from> <to> <out.mp4> [fps] -> silent video segment (run several in parallel)
import { spawn } from 'node:child_process'
import { mkdirSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
const { chromium } = await import(process.env.PW ?? 'playwright')

const [mode, a, b, c, fpsArg] = process.argv.slice(2)
const browser = await chromium.launch()
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } })
await page.goto(pathToFileURL(new URL(process.env.HTML ?? 'index.html', import.meta.url).pathname).href)
await page.evaluate(() => document.fonts.ready)
// HyperFrames shows a clip only between data-start and data-start + data-duration; do the same here.
await page.evaluate(() => {
  const clips = [...document.querySelectorAll('#root [data-start]')].filter(e => e.tagName !== 'AUDIO')
    .map(e => ({ e, s: +e.dataset.start, d: +e.dataset.duration }))
  window.__at = t => {
    for (const { e, s, d } of clips) e.style.visibility = t >= s && t < s + d ? '' : 'hidden'
    window.__timelines.main.seek(t, false)
  }
})
const at = t => page.evaluate(t => window.__at(t), t)

if (mode === 'frames') {
  mkdirSync(b, { recursive: true })
  for (const t of a.split(',').map(Number)) { await at(t); await page.screenshot({ path: `${b}/t${String(t).padStart(6, '0')}.png` }) }
} else {
  const fps = Number(fpsArg ?? 30), from = Number(a), to = Number(b)
  const ff = spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', String(fps), c], { stdio: ['pipe', 'inherit', 'inherit'] })
  const n = Math.round((to - from) * fps)
  for (let i = 0; i < n; i++) {
    await at(from + i / fps)
    const img = await page.screenshot({ type: 'jpeg', quality: 92 })
    if (!ff.stdin.write(img)) await new Promise(r => ff.stdin.once('drain', r))
    if (i % 600 === 0) console.log(c, Math.round(100 * i / n) + '%')
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r))
}
await browser.close()
