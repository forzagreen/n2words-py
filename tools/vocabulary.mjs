// Prints the word tables of a language in the JavaScript library as Python source,
// so that nobody has to retype them.
//
// Usage: node vocabulary.mjs <n2words checkout> <lang>
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const [checkout, lang] = process.argv.slice(2)
const src = resolve(checkout, 'src')
const source = readFileSync(join(src, `${lang}.js`), 'utf8')
const names = [...source.matchAll(/^const (\w+) = (?!\(|function|new |\/)/gm)].map(match => match[1])

const directory = mkdtempSync(join(tmpdir(), 'n2words-'))
const copy = join(directory, 'module.mjs')
writeFileSync(copy, source.replaceAll("'./", `'${pathToFileURL(src).href}/`)
  + `\nexport const TABLES = { ${names.join(', ')} }\n`)
const { TABLES } = await import(pathToFileURL(copy).href)
rmSync(directory, { recursive: true })

const isPlain = word => word !== '' && !/\s/.test(word)

function python(value) {
  if (Array.isArray(value)) {
    const blanks = value.findIndex(word => word !== '')
    const words = value.slice(Math.max(blanks, 0))
    if (words.length > 2 && words.every(word => typeof word === 'string' && isPlain(word))) {
      const split = `"${words.join(' ')}".split()`
      return blanks > 0 ? `[${'"", '.repeat(blanks)}*${split}]` : split
    }
    return `[${value.map(python).join(', ')}]`
  }
  if (value === null || value === undefined) return 'None'
  if (typeof value === 'boolean') return value ? 'True' : 'False'
  if (typeof value === 'object') {
    return `{${Object.entries(value).map(([key, item]) => `${JSON.stringify(key)}: ${python(item)}`).join(', ')}}`
  }
  return typeof value === 'bigint' ? String(value) : JSON.stringify(value)
}

for (const [name, value] of Object.entries(TABLES)) {
  if (typeof value !== 'function') console.log(`${name} = ${python(value)}`)
}
