// The application is British English only (PRODUTO.md, DECISOES 2026-11-03). Code comments may stay
// in Portuguese; anything that can reach a screen, an error message or a spreadsheet may not.
import test from 'node:test'
import assert from 'node:assert/strict'
import { readdir, readFile } from 'node:fs/promises'
import { join } from 'node:path'

const root = new URL('../../', import.meta.url).pathname
const roots = ['app', 'components', 'actions', 'lib']
const portuguese = /[ãõçáéíóúâêôÃÕÇÁÉÍÓÚÂÊÔ]|\b(não|para|uma|produtos?|busca|ativos?|inativos?|resultados?|dos|das|pelo|pela|está|você|ocorreu|antes|depois|dados|tentar|novamente|equipe|sistema|sessão|contagem)\b/i
// Not after "-": CSS custom properties such as var(--color-ink) are not text.
const american = /(?<![-\w])(authorized|authorize|finalize|finalized|canceled|color)\b/

async function* sources(dir) {
  for (const entry of await readdir(join(root, dir), { withFileTypes: true })) {
    const path = join(dir, entry.name)
    if (entry.isDirectory()) yield* sources(path)
    else if (/\.tsx?$/.test(entry.name) && !entry.name.endsWith('.d.ts')) yield path
  }
}

// Remove comments, then look only inside string literals and JSX text.
function visibleText(source) {
  const code = source.replace(/\/\*[\s\S]*?\*\//g, '').replace(/(^|[^:])\/\/.*$/gm, '$1')
  const strings = [...code.matchAll(/(['"`])((?:\\.|(?!\1)[^\\])*)\1/g)].map(m => m[2])
  const jsx = [...code.matchAll(/>([^<>{}=;]+)</g)].map(m => m[1]) // "=" or ";" means TypeScript, not text
  // Lowercase single words are keys and database values ('fechada'); a capitalised one is a label.
  return [...strings, ...jsx].filter(text => !/^[@./]/.test(text) && !/^[a-z0-9_-]+$/.test(text))
}

test('no Portuguese or American spelling in any text the application can show', async () => {
  const found = []
  for (const dir of roots) for await (const path of sources(dir)) {
    const source = await readFile(join(root, path), 'utf8')
    if (/lang=["']pt/.test(source)) found.push(path + ': lang pt')
    for (const text of visibleText(source))
      if (portuguese.test(text) || american.test(text)) found.push(path + ': ' + text.trim().slice(0, 80))
  }
  assert.deepEqual(found, [])
})
