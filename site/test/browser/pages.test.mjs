import assert from 'node:assert/strict'
import { after, before, test } from 'node:test'
import { DESKTOP, PHONE, startBrowser } from './chrome.mjs'

let chrome
before(async () => (chrome = await startBrowser()))
after(() => chrome?.close())

test('every page fits the screen on desktop and phone, with one heading and no errors', async () => {
  const jobs = [DESKTOP, PHONE].flatMap((viewport) => chrome.urls.map((url) => [url, viewport]))
  const bad = []
  const worker = async () => {
    const page = await chrome.open('/')
    for (let job = jobs.pop(); job; job = jobs.pop()) {
      const [url, viewport] = job
      await page.setViewport(viewport)
      await page.goto(chrome.site + url, { waitUntil: 'load' })
      const state = await page.evaluate(() => {
        for (const fold of document.querySelectorAll('details')) fold.open = true
        return { wide: document.documentElement.scrollWidth - innerWidth, titles: document.querySelectorAll('h1').length }
      })
      if (state.wide > 0 || state.titles !== 1) bad.push(`${url} at ${viewport.width}: ${JSON.stringify(state)}`)
    }
    await page.close()
  }
  await Promise.all(Array.from({ length: 5 }, worker))
  assert.deepEqual(bad, [])
  assert.deepEqual(chrome.problems, [])
})
