// Opens the built site in Chrome. Set SITE_URL to check a running copy, such as the container.
import { existsSync, mkdirSync } from 'node:fs'
import puppeteer from 'puppeteer-core'
import { buildSite } from '../../lib/build.mjs'
import { startServer } from '../../lib/serve.mjs'

const CHROME =
  process.env.CHROME ??
  ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/usr/bin/google-chrome', '/usr/bin/chromium'].find(existsSync)
const TIMEOUT_MS = 10_000
export const DESKTOP = { width: 1440, height: 900, deviceScaleFactor: 2 }
export const PHONE = { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true }

export async function startBrowser() {
  const { files } = buildSite()
  const server = process.env.SITE_URL ? null : await startServer({ files: () => files })
  const site = process.env.SITE_URL ?? server.url
  const browser = await puppeteer.launch({ executablePath: CHROME, headless: true })
  const problems = []
  const shots = process.env.SHOTS
  if (shots) mkdirSync(shots, { recursive: true })

  return {
    site,
    browser,
    problems,
    urls: [...files.keys()].filter((name) => name.endsWith('/index.html')).map((name) => name.slice(0, -'index.html'.length)),
    shot: (page, name) => shots && page.screenshot({ path: `${shots}/${name}.png` }),
    async open(url, viewport = DESKTOP) {
      const page = await browser.newPage()
      page.setDefaultTimeout(TIMEOUT_MS)
      await page.setViewport(viewport)
      page.on('pageerror', (error) => problems.push(`${page.url()} ${error.message}`))
      page.on('console', (message) => message.type() === 'error' && problems.push(`${page.url()} ${message.text()}`))
      await page.goto(site + url, { waitUntil: 'load' })
      await page.evaluate(() => document.fonts.ready)
      return page
    },
    async close() {
      await browser.close()
      server?.close()
    },
  }
}
