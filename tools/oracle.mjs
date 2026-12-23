// Answers conversion requests with the original JavaScript library.
//
// Usage: node oracle.mjs <n2words checkout>, one JSON request per line on stdin:
//   {"lang": "en-US", "form": "cardinal", "type": "string", "value": "42", "options": {}}
// Prints one JSON answer per line: {"words": "..."} or {"error": "RangeError"}.
import { createInterface } from 'node:readline'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const src = resolve(process.argv[2], 'src')
const functions = { cardinal: 'toCardinal', ordinal: 'toOrdinal', currency: 'toCurrency' }
const read = { string: String, number: Number, bigint: BigInt }

for await (const line of createInterface({ input: process.stdin })) {
  const { lang, form, type, value, options } = JSON.parse(line)
  const module = await import(pathToFileURL(resolve(src, `${lang}.js`)).href)
  let answer
  try {
    answer = { words: module[functions[form]](read[type](value), options) }
  }
  catch (error) {
    answer = { error: error.name }
  }
  process.stdout.write(JSON.stringify(answer) + '\n')
}
