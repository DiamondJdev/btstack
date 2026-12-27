import icons from './icons.js'
import { openPalette } from './palette.js'

const $ = (selector, root = document) => root.querySelector(selector)
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)]
const COPIED_MS = 1400

/** Takes a promise of text, because Safari only allows the clipboard inside the click itself. */
function writeClipboard(text) {
  if (window.ClipboardItem && navigator.clipboard?.write) {
    const blob = Promise.resolve(text).then((value) => new Blob([value], { type: 'text/plain' }))
    return navigator.clipboard.write([new ClipboardItem({ 'text/plain': blob })])
  }
  return Promise.resolve(text).then((value) => navigator.clipboard.writeText(value))
}

/** The older way to copy. It works in browsers and embedded views that block the clipboard API. */
function copyFromTextarea(text) {
  const focused = document.activeElement
  const area = Object.assign(document.createElement('textarea'), { value: text, readOnly: true, className: 'offscreen' })
  document.body.append(area)
  area.select()
  const copied = document.execCommand('copy')
  area.remove()
  focused?.focus({ preventScroll: true })
  if (!copied) throw new Error('The browser blocked copying')
}

/** With copying blocked, selected text is one ⌘C away. */
function selectCode(button) {
  const code = $('code', button.parentNode)
  if (button.classList.contains('copy') && code) getSelection().selectAllChildren(code)
}

async function copy(button, text) {
  if (button.dataset.busy) return
  button.dataset.busy = 'true'
  const label = $('span', button)
  const before = { image: $('svg', button).outerHTML, text: label?.textContent, name: button.getAttribute('aria-label') }
  const show = ({ image, text: words, name }, state) => {
    $('svg', button).outerHTML = image
    if (label) label.textContent = words
    else button.setAttribute('aria-label', name)
    button.classList.toggle('copied', state === 'copied')
    button.classList.toggle('failed', state === 'failed')
  }
  try {
    await writeClipboard(text).catch(async () => copyFromTextarea(await text))
    show({ image: icons.check, text: 'Copied', name: 'Copied' }, 'copied')
  } catch (error) {
    console.error(error)
    selectCode(button)
    show({ image: icons.x, text: 'Copy failed', name: 'Copy failed' }, 'failed')
  }
  setTimeout(() => {
    show(before)
    delete button.dataset.busy
  }, COPIED_MS)
}

const pageMarkdown = async () => {
  const response = await fetch(`${location.pathname.replace(/index\.html$/, '')}index.md`)
  if (!response.ok) throw new Error(`The Markdown for this page returned ${response.status}`)
  // The file has links like /setup/. Pasted elsewhere, they need this site's address.
  return (await response.text()).replaceAll('](/', `](${location.origin}/`)
}

function toggleMenu(open = !document.body.classList.contains('menu-open')) {
  document.body.classList.toggle('menu-open', open)
  $('.burger')?.setAttribute('aria-expanded', String(open))
}

const ACTIONS = {
  search: () => {
    toggleMenu(false)
    openPalette()
  },
  menu: () => toggleMenu(),
  'copy-page': (button) => copy(button, pageMarkdown()),
}

document.addEventListener('click', (event) => {
  const button = event.target.closest('[data-action], .copy')
  if (button?.classList.contains('copy')) copy(button, $('code', button.parentNode).textContent)
  else if (button) ACTIONS[button.dataset.action](button)
  else if (!event.target.closest('.side')) toggleMenu(false)
})

document.addEventListener('keydown', (event) => {
  const typing = event.target.closest?.('input, textarea')
  const shortcut = (event.metaKey || event.ctrlKey) && event.key.toLowerCase() === 'k'
  if (shortcut || (event.key === '/' && !typing && !event.metaKey && !event.ctrlKey && !event.altKey)) {
    event.preventDefault()
    ACTIONS.search()
  }
  if (event.key === 'Escape') toggleMenu(false)
})

/** A link into the folded source of a skill has to open the fold first. */
function openFoldAtHash() {
  // The browser has already decoded and matched a valid hash.
  const target = location.hash && document.querySelector(':target')
  const fold = target && target.closest('details')
  if (!fold || fold.open) return
  fold.open = true
  target.scrollIntoView()
}

function setUpFilter() {
  const filter = $('.filter')
  if (!filter) return
  filter.hidden = false
  const items = $$('.item')
  const apply = () => {
    const words = $('input', filter).value.toLowerCase().split(/\s+/).filter(Boolean)
    for (const item of items) {
      const text = `${item.textContent} ${item.dataset.more}`.toLowerCase()
      item.hidden = !words.every((word) => text.includes(word))
    }
    $('.none').hidden = items.some((item) => !item.hidden)
  }
  filter.addEventListener('input', apply)
  apply()
}

function setUpOutline() {
  const links = $$('.toc a')
  if (!links.length) return
  const headings = links.map((link) => document.getElementById(decodeURIComponent(link.hash.slice(1))))
  const update = () => {
    const atEnd = scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4
    const passed = headings.findLastIndex((heading) => heading.getBoundingClientRect().top < 140)
    const active = atEnd ? headings.length - 1 : Math.max(0, passed)
    links.forEach((link, i) => link.classList.toggle('on', i === active))
  }
  addEventListener('scroll', update, { passive: true })
  update()
}

/** Each page is a new document, so carry the sidebar's scroll position across. */
function keepSidebarScroll() {
  const nav = $('.side nav')
  if (!nav) return
  nav.scrollTop = Number(sessionStorage.getItem('sidebar') ?? 0)
  const active = $('[aria-current]', nav)
  if (active) {
    const [box, frame] = [active.getBoundingClientRect(), nav.getBoundingClientRect()]
    if (box.top < frame.top || box.bottom > frame.bottom) active.scrollIntoView({ block: 'center' })
  }
  addEventListener('pagehide', () => sessionStorage.setItem('sidebar', String(nav.scrollTop)))
}

async function drawDiagrams() {
  const nodes = $$('.diagram')
  if (!nodes.length) return
  await new Promise((resolve, reject) => {
    const script = Object.assign(document.createElement('script'), { src: new URL('mermaid.js', import.meta.url).href, onload: resolve, onerror: reject })
    document.head.append(script)
  })
  const style = getComputedStyle(document.documentElement)
  const color = (name) => style.getPropertyValue(`--${name}`).trim()
  window.mermaid.initialize({
    startOnLoad: false,
    theme: 'base',
    themeVariables: {
      darkMode: true,
      background: color('bg'),
      primaryColor: color('panel'),
      primaryBorderColor: color('line-strong'),
      primaryTextColor: color('text'),
      lineColor: color('muted'),
      edgeLabelBackground: color('bg'),
      fontFamily: color('sans'),
      fontSize: '14px',
    },
  })
  await document.fonts.ready
  await window.mermaid.run({ nodes })
}

for (const button of $$('.copy')) button.innerHTML = icons.copy
keepSidebarScroll()
setUpFilter()
setUpOutline()
openFoldAtHash()
addEventListener('hashchange', openFoldAtHash)
// Back can restore this page exactly as it was left.
addEventListener('pagehide', () => toggleMenu(false))
// Without the script the diagram's source text stays readable.
drawDiagrams().catch((error) => console.error('Could not draw the diagrams', error))
