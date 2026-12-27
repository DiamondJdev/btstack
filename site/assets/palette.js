import icons from './icons.js'
import { escapeRegExp, excerpt, search, terms } from './search.js'

const START = ['/setup/', '/prompts/', '/skills/', '/overnight/']
let index

const loadIndex = () => {
  index ??= fetch(new URL('search.json', import.meta.url))
    .then((response) => {
      // Each build has its own asset folder, so an old tab asks for one that is gone.
      if (response.status === 404) throw new Error('These docs were updated. Reload the page to search.')
      if (!response.ok) throw new Error('Search could not load. Try again in a moment.')
      return response.json()
    })
    .catch((error) => {
      index = undefined
      throw error
    })
  return index
}

function element(tag, props = {}, ...children) {
  const node = Object.assign(document.createElement(tag), props)
  node.append(...children)
  return node
}

function marked(text, words) {
  if (!words.length) return [text]
  const pattern = new RegExp(`(${words.map(escapeRegExp).join('|')})`, 'gi')
  return text.split(pattern).map((part, i) => (i % 2 ? element('mark', { textContent: part }) : part))
}

function resultLink({ page, section }, words, position) {
  const hash = section.id ? `#${section.id}` : ''
  const title = element('strong', {}, page.title)
  if (section.heading) title.append(element('i', { textContent: '›' }), section.heading)
  const link = element('a', { href: page.url + hash, id: `result-${position}`, role: 'option', tabIndex: -1 }, title)
  const text = excerpt(section.text, words)
  if (words.length && text) link.append(element('span', {}, ...marked(text, words)))
  return link
}

export function openPalette() {
  if (document.querySelector('dialog')) return
  const input = element('input', { placeholder: 'Search guide, prompts and skills', autocomplete: 'off', spellcheck: false, role: 'combobox' })
  const results = element('div', { className: 'results', id: 'results', role: 'listbox' })
  results.setAttribute('aria-label', 'Results')
  for (const [name, value] of Object.entries({ 'aria-label': 'Search docs', 'aria-controls': 'results', 'aria-expanded': 'true' })) {
    input.setAttribute(name, value)
  }
  const label = element('label', { innerHTML: icons.search }, input, element('kbd', { textContent: 'esc' }))
  const dialog = element('dialog', {}, element('div', { className: 'palette' }, label, results))
  let selected = 0

  const select = (position) => {
    const links = [...results.querySelectorAll('a')]
    selected = Math.max(0, Math.min(position, links.length - 1))
    links.forEach((link, i) => link.setAttribute('aria-selected', String(i === selected)))
    links[selected]?.scrollIntoView({ block: 'nearest' })
    input.setAttribute('aria-activedescendant', links[selected]?.id ?? '')
  }
  const update = async () => {
    const query = input.value.trim()
    let pages
    try {
      pages = await loadIndex()
    } catch (error) {
      console.error(error)
      const offline = error instanceof TypeError
      results.replaceChildren(element('p', { textContent: offline ? 'Search could not load. Check your connection and type again.' : error.message }))
      return
    }
    if (input.value.trim() !== query) return
    const hits = query
      ? search(pages, query)
      : START.map((url) => pages.find((page) => page.url === url)).filter(Boolean).map((page) => ({ page, section: { id: '', heading: '', text: '' } }))
    const empty = element('p', { textContent: `No results for "${query}".` })
    results.replaceChildren(...(hits.length ? hits.map((hit, i) => resultLink(hit, query ? terms(query) : [], i)) : [empty]))
    select(0)
  }

  input.addEventListener('input', update)
  dialog.addEventListener('close', () => dialog.remove())
  dialog.addEventListener('click', (event) => {
    if (event.target === dialog || event.target.closest('a')) dialog.close()
  })
  dialog.addEventListener('keydown', (event) => {
    const move = { ArrowDown: 1, ArrowUp: -1 }[event.key]
    if (move) {
      event.preventDefault()
      select(selected + move)
    }
    if (event.key === 'Enter' && !event.isComposing) {
      event.preventDefault()
      results.querySelector('[aria-selected="true"]')?.click()
    }
  })
  document.body.append(dialog)
  dialog.showModal()
  update()
}
