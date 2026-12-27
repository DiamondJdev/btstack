import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { buildSite } from './lib/build.mjs'

const DIST = path.join(path.dirname(fileURLToPath(import.meta.url)), 'dist')

const { files, pages } = buildSite()
fs.rmSync(DIST, { recursive: true, force: true })
for (const [name, content] of files) {
  const target = path.join(DIST, name)
  fs.mkdirSync(path.dirname(target), { recursive: true })
  fs.writeFileSync(target, content)
}
console.log(`Built ${pages.length} pages into ${DIST}`)
