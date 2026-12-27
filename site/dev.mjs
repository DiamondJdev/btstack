// Serves the site on this computer and rebuilds it when the plugin's Markdown or the site changes.
import { spawnSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'
import { ROOT } from './lib/repo.mjs'
import { startServer } from './lib/serve.mjs'

const PORT = Number(process.env.PORT ?? 4321)
const SITE = path.join(ROOT, 'site')
const DIST = path.join(SITE, 'dist')
const WATCHED = ['plugin', 'help', 'evals', 'site/lib', 'site/assets']
// Polls, because an open connection per tab runs into the browser's limit of six.
const RELOAD = `<script>
  let build
  setInterval(async () => {
    if (document.hidden) return
    const now = await fetch('/__build').then((response) => response.text()).catch(() => build)
    if (build && now !== build) location.reload()
    build = now
  }, 1000)
</script>`

function readDist() {
  const names = fs.readdirSync(DIST, { recursive: true, withFileTypes: true }).filter((entry) => entry.isFile())
  return new Map(
    names.map((entry) => {
      const file = path.join(entry.parentPath, entry.name)
      const bytes = fs.readFileSync(file)
      return [file.slice(DIST.length), file.endsWith('.html') ? bytes.toString() : bytes]
    }),
  )
}

// A child process, so an edit to the generator itself takes effect too.
function build() {
  const { status } = spawnSync(process.execPath, ['build.mjs'], { cwd: SITE, stdio: 'inherit' })
  return status === 0 ? { id: String(Date.now()), files: readDist() } : null
}

let site = build()
if (!site) process.exit(1)
let timer
function rebuildSoon() {
  clearTimeout(timer)
  // A failed build prints its error and keeps the last good site up.
  timer = setTimeout(() => (site = build() ?? site), 100)
}
for (const dir of WATCHED) {
  fs.watch(path.join(ROOT, dir), { recursive: true }, rebuildSoon)
}
// Files such as code.md sit in the root, next to folders the site does not read.
fs.watch(ROOT, (_, name) => name?.endsWith('.md') && rebuildSoon())
const { url } = await startServer({ port: PORT, inject: RELOAD, files: () => site.files, routes: { '/__build': () => site.id } })
console.log(`Docs at ${url}`)
