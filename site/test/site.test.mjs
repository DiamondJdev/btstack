import assert from 'node:assert/strict'
import { before, test } from 'node:test'
import { search } from '../assets/search.js'
import { buildSite } from '../lib/build.mjs'
import { brokenLinks } from '../lib/links.mjs'
import { resolveLink } from '../lib/content.mjs'
import { list, read } from '../lib/repo.mjs'
import { startServer } from '../lib/serve.mjs'

let files
let find
before(() => {
  files = buildSite().files
  const index = JSON.parse(files.get([...files.keys()].find((name) => name.endsWith('/search.json'))))
  find = (query) => search(index, query).map(({ page }) => page.url)
})

const page = (url) => files.get(`${url}index.html`)

test('every skill, principle and playbook has a page', () => {
  const urls = [
    ...list('plugin/skills').map((name) =>
      name.startsWith('principle-') ? `/principles/${name.slice('principle-'.length)}/` : `/skills/${name}/`,
    ),
    ...list('plugin/playbooks').filter((name) => name.endsWith('.md')).map((name) => `/playbooks/${name.slice(0, -3)}/`),
  ]
  assert.deepEqual(urls.filter((url) => !page(url)), [])
})

test('a skill page shows what it does, when and an example, with the full skill in a closed fold', () => {
  const [shown, folded] = page('/skills/interrogate/').split('<details class="full" id="full">')
  assert.match(shown, /Sends several agents to break a change/)
  assert.match(shown, /When to use it/)
  assert.match(shown, /class="copy"/)
  assert.doesNotMatch(shown, /Fan out/)
  assert.match(folded, /Fan out/)
})

test('a guide link to a skill file opens that skill page', () => {
  assert.match(page('/understand/'), /href="\/skills\/how\/"/)
})

test('no page loads anything from another site', () => {
  const outside = [...files].filter(([name, body]) => name.endsWith('.html') && /<(?:script|link|img)[^>]+(?:src|href)="(?:https?:)?\/\//.test(body))
  assert.deepEqual(outside.map(([name]) => name), [])
})

test('the public site lets Cloudflare Web Analytics run, and no other outside script', () => {
  const policy = read('site/nginx.conf').match(/Content-Security-Policy "([^"]*)"/)[1]
  const scripts = policy.split('; ').find((rule) => rule.startsWith('script-src '))
  assert.equal(scripts, "script-src 'self' https://static.cloudflareinsights.com")
})

test('reports a link to a missing page and a missing heading', () => {
  const built = new Map([
    ['/index.html', '<a href="/gone/">x</a><a href="/a/#nope">x</a><a href="/a/#here">x</a>'],
    ['/a/index.html', '<h2 id="here">x</h2>'],
  ])
  assert.deepEqual(brokenLinks(built), ['/index.html -> /gone/', '/index.html -> /a/#nope'])
})

test('search puts the page that answers first', () => {
  const expected = {
    interrogate: '/skills/interrogate/',
    'bt-stack:how': '/skills/how/',
    'root cause': '/principles/fix-root-causes/',
    worktree: '/playbooks/worktree-cleanup/',
    babysit: '/playbooks/babysit/',
    'open a pr': '/verify/',
    models: '/setup/',
    tdd: '/skills/tdd/',
  }
  const actual = Object.fromEntries(Object.keys(expected).map((query) => [query, find(query)[0]]))
  assert.deepEqual(actual, expected)
})

test('search answers a question asked in the reader\'s own words', () => {
  const expected = {
    'make writing sound less like ai': '/skills/unslop/',
    'sounds like ai': '/skills/unslop/',
    'many agents same task pick the best': '/skills/arena/',
    mockup: '/playbooks/visual-parity/',
    'match a figma design': '/playbooks/visual-parity/',
    'messy diff': '/skills/deslop/',
    'useless comments': '/skills/no-comments/',
    'disk full': '/playbooks/worktree-cleanup/',
    'disk space': '/playbooks/worktree-cleanup/',
    'copies of the repo': '/playbooks/worktree-cleanup/',
    'remember what i was doing': '/skills/recall/',
    'page load is slow': '/playbooks/perf-issue/',
    'memory leak': '/playbooks/runtime-forensics/',
    'vague idea': '/skills/reframe/',
    'will this change break anything elsewhere': '/skills/blast-radius/',
    'find out why the code was done this way': '/skills/why/',
    'why is this old code written so weird': '/skills/why/',
    'i dont understand the answer': '/skills/bro/',
    'explain simpler': '/skills/bro/',
    'how do i split a giant PR into small ones': '/verify/',
    'page is slow to load': '/playbooks/perf-issue/',
    'figma mockup': '/playbooks/visual-parity/',
    'what is a playbook': '/',
    uninstall: '/setup/',
    unlink: '/setup/',
    update: '/setup/',
    install: '/setup/',
    'settings.json': '/setup/',
    'usage limit': '/overnight/',
    'decision log': '/overnight/',
    'laptop sleeps': '/overnight/',
    'merge without asking': '/route-work/',
    deploy: '/route-work/',
  }
  const missed = Object.entries(expected).filter(([query, url]) => !find(query).slice(0, 4).includes(url))
  assert.deepEqual(missed.map(([query, url]) => `${query} -> ${url}, got ${find(query).slice(0, 4)}`), [])
})

test('search skips a word no page has, and finds nothing for nonsense', () => {
  assert.equal(find('worktree zzzz')[0], '/playbooks/worktree-cleanup/')
  assert.deepEqual(find('zzzz'), [])
  assert.deepEqual(find('   '), [])
})

test('the docs leave out how this site is hosted', () => {
  assert.deepEqual([...files.keys()].filter((name) => name.startsWith('/files/site/')), [])
})

test('search ignores punctuation around words', () => {
  assert.equal(find('babysit:')[0], '/playbooks/babysit/')
  assert.equal(find('autopilot - full')[0], '/playbooks/autopilot-full/')
  assert.equal(find('/bt-stack:how')[0], '/skills/how/')
})

test('a link to a Markdown file that is gone stops the build', () => {
  const from = 'plugin/skills/how/SKILL.md'
  assert.throws(() => resolveLink('references/gone.md', from, new Map()), /plugin\/skills\/how\/SKILL\.md links to references\/gone\.md/)
  assert.equal(resolveLink('../../../LICENSE', from, new Map()), null)
})

test('the Markdown to copy links to pages of the site', () => {
  const markdown = files.get('/understand/index.md')
  assert.match(markdown, /\]\(\/skills\/how\/\)/)
  assert.match(markdown, /\]\(\/images\/understanding\.jpg\)/)
  assert.doesNotMatch(markdown, /\]\(\.\.?\//)
})

test('the local server survives an address it cannot read', async () => {
  const server = await startServer({ files: () => files })
  const get = async (path) => (await fetch(server.url + path)).status
  try {
    assert.deepEqual([await get('//'), await get('/%'), await get('/')], [404, 404, 200])
  } finally {
    server.close()
  }
})
