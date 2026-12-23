// Copies the JavaScript library's test cases to tests/fixtures/<lang>.json.
//
// Usage: node fixtures.mjs <n2words checkout> <output directory>
import { readdirSync, writeFileSync } from 'node:fs'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const [checkout, output] = process.argv.slice(2)
const load = path => import(pathToFileURL(resolve(checkout, path)).href)

// andWord -> and_word, and the reserved word "and" -> and_
const pythonName = name => name === 'and' ? 'and_' : name.replace(/[A-Z]/g, letter => `_${letter.toLowerCase()}`)

// JSON integers have no size limit, but JSON.stringify refuses to write a BigInt
const json = value => typeof value === 'bigint' ? String(value) : JSON.stringify(value)

for (const file of readdirSync(join(checkout, 'src')).filter(name => name.endsWith('.js'))) {
  // Bare tags reuse the cases of the locale they stand for
  if ((await load(`src/${file}`)).aliasOf !== undefined) continue
  const cases = await load(`test/fixtures/${file}`)
  const forms = ['cardinal', 'ordinal', 'currency'].map((form) => {
    const lines = cases[form].map(([value, words, options = {}]) => {
      const renamed = Object.entries(options).map(([name, option]) => [pythonName(name), option])
      return `    [${json(value)}, ${json(words)}, ${JSON.stringify(Object.fromEntries(renamed))}]`
    })
    return `  "${form}": [\n${lines.join(',\n')}\n  ]`
  })
  writeFileSync(join(output, file.replace('.js', '.json')), `{\n${forms.join(',\n')}\n}\n`)
}
