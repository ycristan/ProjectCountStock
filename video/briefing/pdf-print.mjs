// Prints pdf/*.html to PDF with Chromium (A4, page numbers in the footer).
import { readdirSync, rmSync } from 'node:fs'
import { execFileSync } from 'node:child_process'
import { pathToFileURL } from 'node:url'
const { chromium } = await import(process.env.PW ?? 'playwright')
const dir = new URL('pdf/', import.meta.url).pathname
const browser = await chromium.launch()
const page = await browser.newPage()
for (const f of readdirSync(dir).filter(f => f.endsWith('.html'))) {
  await page.goto(pathToFileURL(dir + f).href); await page.evaluate(() => document.fonts.ready)
  // page 1 is the cover: printed without the footer, then joined to the numbered pages
  const out = dir + f.replace(/\.html$/, '.pdf'), opts = { format: 'A4', printBackground: true, margin: { top: '16mm', bottom: '16mm', left: '15mm', right: '15mm' } }
  await page.pdf({ ...opts, path: out + '.cover', pageRanges: '1' })
  await page.pdf({ ...opts, path: out + '.body', pageRanges: '2-', displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#5b6b77">Annual Stock Count 2026 · page <span class="pageNumber"></span> of <span class="totalPages"></span></div>' })
  execFileSync('pdfunite', [out + '.cover', out + '.body', out]); rmSync(out + '.cover'); rmSync(out + '.body')
  console.log(out)
}
await browser.close()
