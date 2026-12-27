// Turns the plugin's Markdown into a list of pages. Nothing here writes to disk.
import path from 'node:path'
import { isFile, list, read } from './repo.mjs'
import { NAV, REFERENCE } from './nav.mjs'
import { parseReference } from './reference.mjs'
import { codeBlock, plainText, renderMarkdown, stripFrontmatter } from './markdown.mjs'

const GUIDE_DIR = 'plugin/docs/guide'
// How this site is built and hosted is no use to a reader of the docs.
const UNPUBLISHED = 'site/'
const NAV_LINE = /\n(?:Next: |Back to the )\[[^\n]*\n*$/

const withoutTitle = (markdown) => markdown.replace(/^\s*#{1,3} .*\n/, '')
const firstSentence = (text) => text.split(/(?<=\.)\s/)[0]
const titleOf = (markdown) => plainText(markdown.match(/^#{1,3} (.*)$/m)?.[1] ?? '')

export function loadSite() {
  const listed = NAV.flatMap(({ group, pages }) => pages.map((page) => ({ ...page, group })))
  assertGuideListed(listed)

  const references = Object.fromEntries(
    listed.filter((page) => page.index).map((page) => [page.index, parseReference(read(page.file), page.file)]),
  )
  const stubs = [
    ...listed.map((page) => ({ ...page, kind: page.index ? 'index' : 'guide' })),
    ...listed.filter((page) => page.index).flatMap((page) => referenceStubs(page, references[page.index].entries)),
  ]
  const urls = new Map(stubs.map((stub) => [stub.file, stub.url]))
  urls.set('plugin/playbooks', '/playbooks/')
  const images = new Set()

  const pages = stubs.map((stub) => buildPage(stub, { references, urls, images }))
  return { pages: [...pages, ...linkedFilePages({ urls, images, references })], images }
}

function assertGuideListed(listed) {
  const files = new Set(listed.map((page) => page.file))
  const missing = list(GUIDE_DIR).filter((name) => name.endsWith('.md') && !files.has(`${GUIDE_DIR}/${name}`))
  if (missing.length) throw new Error(`Add ${missing.join(', ')} to site/lib/nav.mjs`)
}

const referenceStubs = (parent, entries) =>
  entries.map((entry) => ({
    kind: 'reference',
    type: parent.index,
    url: `${parent.url}${entry.name}/`,
    file: REFERENCE[parent.index].source(entry.name),
    parent: { url: parent.url },
    group: parent.group,
    entry,
  }))

const BUILDERS = { guide: guidePage, index: indexPage, reference: referencePage, file: filePage }

function buildPage(stub, context) {
  const source = stripFrontmatter(read(stub.file)).trim()
  const page = { ...stub, ...BUILDERS[stub.kind](stub, source, context) }
  return { ...page, markdown: withSiteLinks(page.markdown, stub.file, context.urls) }
}

function render(markdown, file, { urls, images }) {
  return renderMarkdown(markdown, {
    link: (href) => resolveLink(href, file, urls),
    image: (href) => {
      const target = path.posix.join(path.posix.dirname(file), href)
      images.add(target)
      return imageUrl(target)
    },
  })
}

const imageUrl = (file) => `/images/${path.posix.basename(file)}`

/** Rewrites relative links for the copy of a page that people paste elsewhere. Code blocks stay as they are. */
function withSiteLinks(markdown, file, urls) {
  return markdown.replace(/^```[\s\S]*?^```$|(!?)\[([^\]]*)\]\(([^)\s]+)\)/gm, (match, bang, text, href) => {
    if (!href) return match
    if (bang) return `![${text}](${imageUrl(href)})`
    const target = resolveLink(href, file, urls)
    return target ? `[${text}](${target.href})` : text
  })
}

/** A Markdown file that a page links to but the sidebar does not list still gets a page. */
export function resolveLink(href, file, urls) {
  if (/^https?:/.test(href)) return { href, external: true }
  const [target, anchor] = href.split('#')
  const hash = anchor ? `#${anchor}` : ''
  if (!target) return { href: hash }
  const full = path.posix.join(path.posix.dirname(file), target).replace(/\/$/, '')
  if (!urls.has(full)) {
    if (!full.endsWith('.md')) return null
    if (!isFile(full)) throw new Error(`${file} links to ${href}, which does not exist`)
    if (full.startsWith(UNPUBLISHED)) return null
    urls.set(full, `/files/${full.replace(/\.md$/, '')}/`)
  }
  return { href: urls.get(full) + hash }
}

function guidePage(stub, source, context) {
  const body = withoutTitle(source).replace(NAV_LINE, '\n')
  const { html, headings, sections } = render(body, stub.file, context)
  const heading = titleOf(source)
  return { title: stub.title ?? heading, heading, html, headings, sections, markdown: source }
}

function indexPage(stub, source, { references }) {
  const { intro, entries } = references[stub.index]
  const { source: _, heading } = REFERENCE[stub.index]
  const items = entries.map((entry) => ({
    url: `${stub.url}${entry.name}/`,
    name: entry.name,
    label: heading(entry.name),
    text: plainText(firstSentence(entry.description)),
    more: plainText([entry.description, ...entry.when].join(' ')),
  }))
  return {
    title: titleOf(source),
    heading: titleOf(source),
    lede: intro,
    items,
    html: '',
    headings: [],
    sections: [{ id: '', heading: '', text: plainText(intro) }],
    markdown: source,
  }
}

function referencePage(stub, source, context) {
  const { entry, type } = stub
  const { heading, when, fold } = REFERENCE[type]
  const label = heading(entry.name)
  const inline = (text) => render(text, stub.file, context).html
  const full = render(withoutTitle(source), stub.file, context)
  const prompts = entry.prompts.map((prompt) => codeBlock(prompt)).join('')
  const promptTitle = entry.prompts.length > 1 ? 'Example prompts' : 'Example prompt'
  const html = `${inline(entry.description)}
<h2 id="when">${when}</h2>
${inline(entry.when.map((line) => `- ${line}`).join('\n'))}
<h2 id="example">${promptTitle}</h2>
<div class="stack">${prompts}</div>
<details class="full" id="full"><summary><span>${fold}</span><small>The instructions the agent follows</small></summary><div class="full-body">${full.html}</div></details>`
  return {
    title: label,
    heading: label,
    html,
    headings: [],
    sections: [
      { id: '', heading: '', text: [entry.description, ...entry.when, ...entry.prompts].map(plainText).join(' ') },
      ...full.sections.map((section) => ({ ...section, id: section.id || 'full', heading: section.heading || fold, folded: true })),
    ],
    markdown: `# ${label}

${entry.description}

## ${when}

${entry.when.map((line) => `- ${line}`).join('\n')}

## ${promptTitle}

${entry.prompts.map((prompt) => `\`\`\`text\n${prompt}\n\`\`\``).join('\n\n')}

---

${source}`,
  }
}

function filePage(stub, source, context) {
  const { html, headings, sections } = render(withoutTitle(source), stub.file, context)
  return { title: stub.file, heading: titleOf(source) || stub.file, html, headings, sections, markdown: source }
}

/** Follows links into files such as code.md until every linked file has a page. */
function linkedFilePages(context, built = []) {
  const done = new Set(built.map((page) => page.file))
  const next = [...context.urls].filter(([file, url]) => url.startsWith('/files/') && !done.has(file))
  if (!next.length) return built
  const pages = next.map(([file, url]) => buildPage({ kind: 'file', url, file, group: 'Files' }, context))
  return linkedFilePages(context, [...built, ...pages])
}
