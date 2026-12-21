// Prints pdf/*.html to PDF with Chromium (A4, page numbers in the footer).
import { readdirSync } from 'node:fs'
import { pathToFileURL } from 'node:url'
const { chromium } = await import(process.env.PW ?? 'playwright')
const dir = new URL('pdf/', import.meta.url).pathname
const browser = await chromium.launch()
const page = await browser.newPage()
for (const f of readdirSync(dir).filter(f => f.endsWith('.html'))) {
  await page.goto(pathToFileURL(dir + f).href); await page.evaluate(() => document.fonts.ready)
  await page.pdf({ path: dir + f.replace(/\.html$/, '.pdf'), format: 'A4', printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>', footerTemplate: '<div style="font-size:8px;width:100%;text-align:center;color:#5b6b77">Annual Stock Count 2026 · page <span class="pageNumber"></span> of <span class="totalPages"></span></div>',
    margin: { top: '16mm', bottom: '16mm', left: '15mm', right: '15mm' } })
  console.log(dir + f.replace(/\.html$/, '.pdf'))
}
await browser.close()
