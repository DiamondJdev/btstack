// Ranks sections for a query. Has no DOM in it, so the tests run it in Node.

const WEIGHT = { title: 12, heading: 8, text: 2, phraseInHeading: 30, phraseInText: 5, exactTitle: 40 }
const MAX_REPEATS = 4
// Guide pages answer a reader. A folded skill body is written for an agent, so it ranks last.
const KIND = { guide: 1.5, index: 1.5, reference: 1.2, file: 0.6 }
const FOLDED = 0.4
const PER_PAGE = 2

export const terms = (query) =>
  query
    .toLowerCase()
    .split(/[^\p{L}\p{N}$/:.-]+/u)
    .map((word) => word.replace(/^[:.-]+|[:./-]+$/g, ''))
    .filter((word) => /[\p{L}\p{N}]/u.test(word))

const LETTER = '[\\p{L}\\p{N}]'

/** A whole word counts in full, the start of a word less, and a match inside a word least. */
function hits(text, term) {
  const pattern = escapeRegExp(term)
  if (new RegExp(`(?<!${LETTER})${pattern}(?!${LETTER})`, 'u').test(text)) return 1
  if (new RegExp(`(?<!${LETTER})${pattern}`, 'u').test(text)) return 0.6
  return text.includes(term) ? 0.3 : 0
}

const repeats = (text, phrase) =>
  Math.min(text.match(new RegExp(`(?<!${LETTER})${escapeRegExp(phrase)}(?!${LETTER})`, 'gu'))?.length ?? 0, MAX_REPEATS)

export const escapeRegExp = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

const bareName = (text) => text.replace(/^[/$]?bt-stack:/, '')

function score(page, section, words, phrase) {
  const title = page.title.toLowerCase()
  const heading = section.heading.toLowerCase()
  const text = section.text.toLowerCase()
  const perWord = words.map(
    (word) => WEIGHT.title * hits(title, word) * (section.id ? 0.4 : 1) + WEIGHT.heading * hits(heading, word) + WEIGHT.text * hits(text, word),
  )
  if (perWord.includes(0)) return 0
  const bonus =
    (repeats(heading, phrase) || (!section.id && repeats(title, phrase)) ? WEIGHT.phraseInHeading : 0) +
    WEIGHT.phraseInText * repeats(text, phrase) +
    (!section.id && bareName(title) === bareName(phrase) ? WEIGHT.exactTitle : 0)
  const total = perWord.reduce((sum, value) => sum + value, 0) + bonus
  return total * KIND[page.kind] * (section.folded ? FOLDED : 1)
}

export function search(pages, query, limit = 8) {
  const words = terms(query)
  if (!words.length) return []
  const phrase = words.join(' ')
  const ranked = pages
    .flatMap((page) => page.sections.map((section) => ({ page, section, score: score(page, section, words, phrase) })))
    .filter((hit) => hit.score > 0)
    .sort((a, b) => b.score - a.score)
  return ranked.filter((hit, i) => ranked.slice(0, i).filter((other) => other.page === hit.page).length < PER_PAGE).slice(0, limit)
}

/** The part of the text around the first match. */
export function excerpt(text, words, length = 130) {
  const lower = text.toLowerCase()
  const first = Math.min(...words.map((word) => lower.indexOf(word)).filter((at) => at >= 0), text.length)
  const start = first === text.length || first < 46 ? 0 : text.lastIndexOf(' ', first - 40) + 1
  return (start ? '… ' : '') + text.slice(start, start + length)
}
