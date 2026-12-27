import { Marked, Renderer } from 'marked'

const LABELS = { text: 'Prompt', bash: 'Terminal', markdown: 'Markdown' }
const LONG_PROMPT = 38
const SHORT_CODE = 34

export const escapeHtml = (text) =>
  text.replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;')

export const plainText = (markdown) =>
  markdown
    .replace(/!\[[^\]]*\]\([^)]*\)/g, '')
    .replace(/\[([^\]]*)\]\([^)]*\)/g, '$1')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replaceAll('`', '')

export const slugify = (heading) =>
  plainText(heading).toLowerCase().replace(/[^\w\- ]/g, '').replaceAll(' ', '-')

export const stripFrontmatter = (markdown) => markdown.replace(/^---\n[\s\S]*?\n---\n/, '')

const uniqueSlugs = () => {
  const seen = new Map()
  return (heading) => {
    const slug = slugify(heading)
    const count = seen.get(slug) ?? 0
    seen.set(slug, count + 1)
    return count ? `${slug}-${count}` : slug
  }
}

function highlight(code, language) {
  const placeholders = escapeHtml(code)
    .replace(/&lt;([^&\n]+?)&gt;/g, '<span class="placeholder">&lt;$1&gt;</span>')
    .replace(/(^|[\s(])([/$]bt-stack(?::[\w-]+)?|\/loop)(?![\w-])/gm, '$1<span class="command">$2</span>')
  return language === 'bash'
    ? placeholders.replace(/^(git|cd|python3|codex|mkdir|cp|rm|ln|npm)\b/gm, '<span class="command">$1</span>')
    : placeholders
}

export function codeBlock(code, language = 'text', className = '') {
  const label = LABELS[language] ?? 'Code'
  const wraps = language === 'text'
  return `<div class="code${wraps ? ' wrap' : ''}${className}"><button class="copy" type="button" aria-label="Copy ${label.toLowerCase()}"></button><pre${wraps ? '' : ' tabindex="0"'}><code>${highlight(code, language)}</code></pre></div>`
}

const isPrompt = (code) => /^[/$]bt-stack/.test(code) && code.length > LONG_PROMPT

/**
 * Render one Markdown file.
 * `link(href)` returns { href, external } or null for a target that has no page.
 * `image(href)` returns the public path of a local image.
 */
export function renderMarkdown(markdown, { link, image }) {
  const headings = []
  const slug = uniqueSlugs()
  const renderer = new Renderer()

  renderer.heading = function ({ tokens, depth, text }) {
    const id = slug(text)
    headings.push({ id, depth, text: plainText(text) })
    return `<h${depth} id="${id}">${this.parser.parseInline(tokens)}<a class="anchor" href="#${id}" aria-label="Link to this section">#</a></h${depth}>\n`
  }
  renderer.code = ({ text, lang }) =>
    lang === 'mermaid' ? `<pre class="diagram" tabindex="0">${escapeHtml(text)}</pre>\n` : `${codeBlock(text, lang || 'code')}\n`
  renderer.codespan = ({ text }) =>
    isPrompt(text)
      ? codeBlock(text, 'text', ' from-list')
      : `<code${text.length < SHORT_CODE ? ' class="nowrap"' : ''}>${escapeHtml(text)}</code>`
  renderer.paragraph = function ({ tokens }) {
    const html = this.parser.parseInline(tokens)
    if (/^<img [^>]*>$/.test(html)) return `<figure>${html}</figure>\n`
    return html.includes('<div class="code') ? `<div class="mixed">${html}</div>\n` : `<p>${html}</p>\n`
  }
  renderer.list = function (token) {
    const tag = token.ordered ? 'ol' : 'ul'
    const start = token.ordered && token.start !== 1 ? ` start="${token.start}"` : ''
    const items = token.items.map((item) => this.listitem(item)).join('')
    return `<${tag}${start}${items.includes(' from-list"') ? ' class="prompts"' : ''}>${items}</${tag}>\n`
  }
  renderer.table = function ({ header, rows }) {
    const row = (cells, tag) =>
      `<tr>${cells.map((cell) => `<${tag}>${this.parser.parseInline(cell.tokens)}</${tag}>`).join('')}</tr>`
    return `<div class="table" tabindex="0"><table><thead>${row(header, 'th')}</thead><tbody>${rows.map((cells) => row(cells, 'td')).join('')}</tbody></table></div>\n`
  }
  renderer.link = function ({ href, tokens }) {
    const inner = this.parser.parseInline(tokens)
    const target = link(href)
    if (!target) return inner
    return `<a href="${escapeHtml(target.href)}"${target.external ? ' target="_blank" rel="noopener"' : ''}>${inner}</a>`
  }
  renderer.image = ({ href, text }) =>
    `<img src="${escapeHtml(image(href))}" alt="${escapeHtml(text)}" width="1200" height="800" loading="lazy">`
  // The docs hold no HTML, so a stray "<name>" in prose is a placeholder to show.
  renderer.html = ({ text }) => escapeHtml(text)

  const html = new Marked({ renderer }).parse(markdown)
  return { html, headings, sections: splitSections(markdown) }
}

/** Plain text per heading, for search. Slugs match the ones in the rendered page. */
export function splitSections(markdown) {
  const slug = uniqueSlugs()
  const sections = [{ id: '', heading: '', lines: [] }]
  let fence = false
  for (const line of markdown.split('\n')) {
    if (/^\s*```/.test(line)) {
      fence = !fence
      continue
    }
    const heading = !fence && line.match(/^#{1,6} (.*)/)
    if (heading) sections.push({ id: slug(heading[1]), heading: plainText(heading[1]), lines: [] })
    else sections.at(-1).lines.push(plainText(line).replace(/^\s*(?:[-*>]|\d+\.)\s+/, '').replaceAll('|', ' '))
  }
  return sections
    .map(({ id, heading, lines }) => ({ id, heading, text: lines.join(' ').replace(/\s+/g, ' ').trim() }))
    .filter(({ heading, text }) => heading || text)
}
