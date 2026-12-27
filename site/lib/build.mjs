import { createHash } from 'node:crypto'
import fs from 'node:fs'
import { createRequire } from 'node:module'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { read, readBytes } from './repo.mjs'
import { loadSite } from './content.mjs'
import { icon, LOGO } from './icons.mjs'
import { notFoundHtml, pageHtml } from './layout.mjs'
import { brokenLinks } from './links.mjs'

const ASSET_DIR = path.join(path.dirname(fileURLToPath(import.meta.url)), '../assets')
const require = createRequire(import.meta.url)
const packageFile = (name) => fs.readFileSync(require.resolve(name))

const UI_ICONS = ['check', 'copy', 'file-text', 'search']

function loadAssets() {
  const own = Object.fromEntries(
    fs.readdirSync(ASSET_DIR).filter((name) => !name.startsWith('.')).map((name) => [name, fs.readFileSync(path.join(ASSET_DIR, name))]),
  )
  const icons = Object.fromEntries(UI_ICONS.map((name) => [name, icon(name)]))
  return {
    ...own,
    'icons.js': Buffer.from(`export default ${JSON.stringify(icons)}\n`),
    'icon.svg': Buffer.from(LOGO.replace('<svg class="logo"', '<svg xmlns="http://www.w3.org/2000/svg" color="#8a8f98"')),
    'inter.woff2': packageFile('@fontsource-variable/inter/files/inter-latin-opsz-normal.woff2'),
    'jetbrains-mono.woff2': packageFile('@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2'),
    'mermaid.js': fs.readFileSync(path.join(path.dirname(require.resolve('mermaid')), 'mermaid.min.js')),
  }
}

const searchIndex = (pages) =>
  pages.map(({ url, title, kind, sections }) => ({ url, title, kind, sections }))

/** Returns every file of the site as a Map from its path to its content. Throws on a broken link. */
export function buildSite() {
  const { pages, images } = loadSite()
  const assets = loadAssets()
  const search = JSON.stringify(searchIndex(pages))
  // One folder name for all assets, so a new build never mixes old and new files in a browser cache.
  const hash = Object.values(assets)
    .reduce((digest, bytes) => digest.update(bytes), createHash('sha256').update(search))
    .digest('hex')
    .slice(0, 10)
  const asset = (name) => `/assets/${hash}/${name}`
  const { version } = JSON.parse(read('plugin/plugin.json'))

  const files = new Map([
    ...pages.flatMap((page) => [
      [`${page.url}index.html`, pageHtml(page, { pages, version, asset })],
      [`${page.url}index.md`, `${page.markdown.trim()}\n`],
    ]),
    ['/404.html', notFoundHtml({ asset })],
    [asset('search.json'), search],
    ...Object.entries(assets).map(([name, bytes]) => [asset(name), bytes]),
    ...[...images].map((file) => [`/images/${path.basename(file)}`, readBytes(file)]),
  ])
  const broken = brokenLinks(files)
  if (broken.length) throw new Error(`Broken links:\n${broken.join('\n')}`)
  return { files, pages }
}
