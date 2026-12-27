import { NAV } from './nav.mjs'
import { escapeHtml, plainText } from './markdown.mjs'
import { icon, LOGO } from './icons.mjs'

const SITE = 'BT stack docs'
const DESCRIPTION_LENGTH = 155

export const mainPages = (pages) => pages.filter((page) => page.kind === 'guide' || page.kind === 'index')

const current = (isCurrent) => (isCurrent ? ' aria-current="page"' : '')

function sidebar(page, pages) {
  const groups = NAV.map(({ group, pages: entries }) => {
    const links = entries.map(({ url }) => sidebarLink(pages.find((other) => other.url === url), page)).join('')
    return `<section><h2>${group}</h2><ul>${links}</ul></section>`
  })
  return groups.join('')
}

function sidebarLink(target, page) {
  const isParent = page.parent?.url === target.url
  const open = target.items && (isParent || target.url === page.url)
  const children = open
    ? `<ul class="tree">${target.items
        .map((item) => `<li><a href="${item.url}"${current(item.url === page.url)}>${escapeHtml(treeLabel(target, item))}</a></li>`)
        .join('')}</ul>`
    : ''
  return `<li><a href="${target.url}"${current(target.url === page.url)}${isParent ? ' class="parent"' : ''}>${icon(target.icon)}<span>${escapeHtml(target.title)}</span></a>${children}</li>`
}

const treeLabel = (target, item) => (target.index === 'skill' ? item.name : item.label)

function breadcrumb(page, pages) {
  const parent = page.parent && pages.find((other) => other.url === page.parent.url)
  const parts = [
    `<span>${escapeHtml(page.group)}</span>`,
    ...(parent ? [`<a href="${parent.url}">${escapeHtml(parent.title)}</a>`] : []),
    `<b>${escapeHtml(page.title)}</b>`,
  ]
  return `<p class="crumb">${parts.join('<i>/</i>')}</p>`
}

function outline(page) {
  const headings = page.headings.filter(({ depth }) => depth === 2 || depth === 3)
  if (headings.length < 2) return '<div class="toc"></div>'
  const links = headings.map(({ id, depth, text }) => `<li class="d${depth}"><a href="#${id}">${escapeHtml(text)}</a></li>`)
  return `<nav class="toc" aria-label="On this page"><ul>${links.join('')}</ul></nav>`
}

function indexList(page) {
  const label = `Filter ${page.title.toLowerCase()}`
  const rows = page.items.map(
    (item) => `<a class="item" href="${item.url}" data-more="${escapeHtml(item.more)}"><strong>${escapeHtml(item.label)}</strong><span>${escapeHtml(item.text)}</span></a>`,
  )
  return `<label class="filter" hidden>${icon('search')}<input type="search" placeholder="${label}" aria-label="${label}" autocomplete="off"></label>
<div class="index ${page.index}">${rows.join('')}</div><p class="none" role="status" hidden>Nothing matches. Try a shorter word.</p>`
}

function pager(page, pages) {
  const order = mainPages(pages)
  const at = order.findIndex((other) => other.url === page.url)
  if (at < 0) return ''
  const link = (target, label, className) =>
    target ? `<a class="${className}" href="${target.url}"><small>${label}</small><span>${escapeHtml(target.title)}</span></a>` : ''
  return `<nav class="pager" aria-label="Previous and next page">${link(order[at - 1], 'Previous', 'previous')}${link(order[at + 1], 'Next', 'next')}</nav>`
}

function description(page) {
  const text = plainText(page.lede ?? page.entry?.description ?? page.sections[0]?.text ?? '')
  return text.length > DESCRIPTION_LENGTH ? `${text.slice(0, DESCRIPTION_LENGTH).replace(/\s+\S*$/, '')}…` : text
}

const searchButton = `<button class="round" type="button" data-action="search" aria-label="Search docs" title="Search (⌘K)">${icon('search')}</button>`

function head(title, summary, asset) {
  return `<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="color-scheme" content="dark"><meta name="theme-color" content="#08090a">
<title>${escapeHtml(title)}</title><meta name="description" content="${escapeHtml(summary)}">
<link rel="icon" href="${asset('icon.svg')}" type="image/svg+xml">
<link rel="preload" href="${asset('inter.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="${asset('site.css')}"><script type="module" src="${asset('site.js')}"></script></head>`
}

export function pageHtml(page, { pages, version, asset }) {
  const title = page.url === '/' ? SITE : `${page.title} | ${SITE}`
  const body = page.items ? indexList(page) : page.html
  return `<!doctype html>
<html lang="en">${head(title, description(page), asset)}
<body><a class="skip" href="#main">Skip to content</a>
<aside class="side" id="menu"><header><a class="brand" href="/">${LOGO}<span>BT stack</span></a>${searchButton}</header>
<nav aria-label="Docs">${sidebar(page, pages)}</nav><p class="version">Version ${escapeHtml(version)}</p></aside>
<div class="column"><header class="top"><button class="round burger" type="button" data-action="menu" aria-label="Menu" aria-expanded="false" aria-controls="menu">${icon('menu')}</button>
${breadcrumb(page, pages)}${searchButton}<button class="pill" type="button" data-action="copy-page">${icon('copy')}<span>Copy page</span></button></header>
<div class="page"><main id="main" tabindex="-1"><h1>${escapeHtml(page.heading)}</h1>
${page.lede ? `<p class="lede">${escapeHtml(plainText(page.lede))}</p>` : ''}<div class="body">${body}</div>
${pager(page, pages)}<p class="source">Built from <code>${escapeHtml(page.file)}</code></p></main>${outline(page)}</div></div>
</body></html>
`
}

export const notFoundHtml = ({ asset }) => `<!doctype html>
<html lang="en">${head(`Page not found | ${SITE}`, 'This page does not exist.', asset)}
<body class="missing"><main id="main"><h1>Page not found</h1><p>The page may have moved when the plugin changed.</p>
<p><button class="pill" type="button" data-action="search">${icon('search')}<span>Search docs</span></button> <a class="pill" href="/">Go to the overview</a></p></main></body></html>
`
