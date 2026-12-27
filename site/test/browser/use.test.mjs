import assert from 'node:assert/strict'
import { after, before, test } from 'node:test'
import { PHONE, startBrowser } from './chrome.mjs'

let chrome
let open
let shot
before(async () => {
  chrome = await startBrowser()
  ;({ open, shot } = chrome)
})
after(() => chrome?.close())

const settle = (page) => page.evaluate(() => new Promise((done) => setTimeout(done, 250)))
const visible = (page, selector) => page.$eval(selector, (node) => node.checkVisibility())

test('the keyboard opens search, and Enter opens the first result', async () => {
  const page = await open('/')
  await page.keyboard.down('Meta')
  await page.keyboard.press('k')
  await page.keyboard.up('Meta')
  await page.waitForSelector('dialog input')
  await page.keyboard.type('blast radius')
  await page.waitForFunction(() => document.querySelector('.results [aria-selected="true"]')?.pathname === '/skills/blast-radius/')
  await shot(page, 'search')
  await Promise.all([page.waitForNavigation(), page.keyboard.press('Enter')])
  assert.equal(new URL(page.url()).pathname, '/skills/blast-radius/')
})

test('a result inside a folded skill opens the fold', async () => {
  const page = await open('/skills/arena/#phase-d-pick-a-base')
  await settle(page)
  assert.equal(await page.$eval('.full', (fold) => fold.open), true)
  const top = await page.$eval('#phase-d-pick-a-base', (node) => node.getBoundingClientRect().top)
  assert.ok(top > 60 && top < 400, `heading is at ${top}`)
})

test('a skill page starts folded, and a click shows the full skill', async () => {
  const page = await open('/skills/how/')
  assert.equal(await page.$eval('.full-body', (node) => node.checkVisibility()), false)
  await shot(page, 'skill')
  await page.click('.full summary')
  assert.equal(await visible(page, '.full-body'), true)
  await settle(page)
  await shot(page, 'skill-open')
})

test('the copy buttons put the prompt and the page on the clipboard', async () => {
  const page = await open('/prompts/')
  const read = () => page.evaluate(() => navigator.clipboard.readText())
  await chrome.browser.defaultBrowserContext().overridePermissions(new URL(chrome.site).origin, ['clipboard-read', 'clipboard-write', 'clipboard-sanitized-write'])
  await page.bringToFront()
  await page.click('.copy')
  await page.waitForSelector('.copy.copied')
  assert.match(await read(), /^\/bt-stack read <thread>\. restate/)
  await page.click('[data-action="copy-page"]')
  await page.waitForSelector('.pill.copied')
  assert.match(await read(), /^# Prompts worth copying\n/)
})

test('the filter narrows the skill list and says when nothing matches', async () => {
  const page = await open('/skills/')
  await shot(page, 'skills')
  await page.type('.filter input', 'verif')
  const names = () => page.$$eval('.item', (items) => items.filter((item) => item.checkVisibility()).map((item) => item.querySelector('strong').textContent))
  assert.ok((await names()).includes('/bt-stack:create-verification-skill'))
  assert.ok(!(await names()).includes('/bt-stack:bro'))
  await page.$eval('.filter input', (input) => (input.value = ''))
  await page.type('.filter input', 'vague')
  assert.deepEqual(await names(), ['/bt-stack:reframe'])
  await page.type('.filter input', 'zzz')
  assert.equal(await visible(page, '.none'), true)
})

test('the phone menu opens, goes to a page and closes', async () => {
  const page = await open('/', PHONE)
  await shot(page, 'phone')
  await page.tap('.burger')
  await settle(page)
  assert.equal(await visible(page, '.side'), true)
  await shot(page, 'phone-menu')
  await Promise.all([page.waitForNavigation(), page.tap('.side a[href="/setup/"]')])
  assert.equal(new URL(page.url()).pathname, '/setup/')
  assert.equal(await page.$eval('body', (body) => body.classList.contains('menu-open')), false)
})

test('diagrams are drawn', async () => {
  const page = await open('/route-work/')
  await page.waitForSelector('.diagram svg')
  const height = await page.$eval('.diagram svg', (svg) => svg.getBoundingClientRect().height)
  assert.ok(height > 100, `the diagram is ${height}px tall`)
  await page.$eval('.diagram', (node) => node.scrollIntoView({ block: 'center' }))
  await settle(page)
  await shot(page, 'diagram')
})

test('the outline marks the section being read', async () => {
  const page = await open('/verify/#open-the-pr')
  await settle(page)
  assert.equal(await page.$eval('.toc .on', (link) => link.hash), '#open-the-pr')
  await shot(page, 'outline')
})

test('copying works in a browser that blocks the clipboard API', async () => {
  const page = await open('/prompts/')
  await page.bringToFront()
  await page.evaluate(() => {
    navigator.clipboard.write = () => Promise.reject(new Error('expected in this test'))
    document.addEventListener('copy', () => (window.copied = getSelection().toString() || document.activeElement.value))
  })
  await page.click('.copy')
  await page.waitForSelector('.copy.copied')
  assert.match(await page.evaluate(() => window.copied), /^\/bt-stack read <thread>\. restate/)
  assert.equal(await page.evaluate(() => document.activeElement.className.includes('copy')), true)
})

test('a failed copy says so, and the button recovers after a second try', async () => {
  const page = await open('/prompts/')
  await page.evaluate(() => {
    navigator.clipboard.write = () => Promise.reject(new Error('expected in this test'))
    document.execCommand = () => false
  })
  await page.click('.copy')
  assert.match(await page.evaluate(() => getSelection().toString()), /^\/bt-stack read <thread>/)
  assert.equal(await page.$eval('.copy', (button) => button.getAttribute('aria-label')), 'Copy failed')
  await page.click('[data-action="copy-page"]')
  await page.waitForFunction(() => document.querySelector('.pill span').textContent === 'Copy failed')
  await page.click('[data-action="copy-page"]')
  await page.waitForFunction(() => document.querySelector('.pill span').textContent === 'Copy page')
  await page.evaluate(() => new Promise((done) => setTimeout(done, 1600)))
  assert.equal(await page.$eval('.pill span', (node) => node.textContent), 'Copy page')
  assert.equal(await page.$eval('.copy', (button) => button.getAttribute('aria-label')), 'Copy prompt')
})

test('search in a tab from before a deploy asks for a reload', async () => {
  const page = await open('/')
  await page.evaluate(() => {
    const load = window.fetch
    window.fetch = (url, ...rest) => (String(url).endsWith('search.json') ? Promise.resolve(new Response('', { status: 404 })) : load(url, ...rest))
  })
  await page.click('.side [data-action="search"]')
  await page.waitForSelector('.results p')
  assert.match(await page.$eval('.results p', (node) => node.textContent), /Reload the page/)
})

test('a malformed hash does not stop the diagrams', async () => {
  const page = await open('/route-work/#100%')
  await page.waitForSelector('.diagram svg')
})

test('leaving through the phone menu closes it, so Back shows the page', async () => {
  const page = await open('/', PHONE)
  await page.tap('.burger')
  await settle(page)
  assert.equal(
    await page.evaluate(() => {
      dispatchEvent(new PageTransitionEvent('pagehide'))
      return document.body.classList.contains('menu-open')
    }),
    false,
  )
})

test('a page that does not exist returns 404 with a way back', async () => {
  const page = await chrome.browser.newPage()
  const response = await page.goto(`${chrome.site}/nope/`)
  assert.equal(response.status(), 404)
  assert.equal(await page.$eval('h1', (node) => node.textContent), 'Page not found')
  await page.goto(`${chrome.site}/`)
  await shot(page, 'overview')
})

test('no page logged an error', () => assert.deepEqual(chrome.problems.filter((problem) => !problem.includes('expected in this test') && !problem.includes('The browser blocked copying') && !problem.includes('These docs were updated')), []))
