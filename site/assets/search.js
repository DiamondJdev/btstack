// Ranks sections for a query. Has no DOM in it, so the tests run it in Node.

const WEIGHT = { title: 12, heading: 8, text: 2, phraseInHeading: 30, phraseInText: 5, exactTitle: 40 }
const MAX_REPEATS = 4
// Guide pages answer a reader. A folded skill body is written for an agent, so it ranks last.
const KIND = { guide: 1.5, index: 1.5, reference: 1.8, file: 0.6 }
const FOLDED = 0.25
const PER_PAGE = 2

const MIN_COVERAGE = 0.5
// Words that carry no meaning in a question. They still count in an exact phrase.
const FILLER = new Set(
  'a an and any are as at be been by can cant did didnt do does doesnt doing dont for from get had has have how i im in is it its like make me my of on or so some something that the their them then there these they thing this to up use was we were what when where which who why will with without wont you your'.split(' '),
)
const STEM_MIN = 4
const STEM_SCORE = 0.9

const split = (query) =>
  query
    .toLowerCase()
    .replace(/(\p{L})['’](?=\p{L})/gu, '$1')
    .split(/[^\p{L}\p{N}$/:.-]+/u)
    .map((word) => word.replace(/^[:.-]+|[:./-]+$/g, ''))
    .filter((word) => /[\p{L}\p{N}]/u.test(word))

/** "comments" also finds "comment", and "copies" finds "copy". */
function stem(word) {
  if (!/^\p{L}+$/u.test(word)) return word
  const short = word.endsWith('ies') ? `${word.slice(0, -3)}y` : word.replace(/(?:ing|ed|es|s)$/, '')
  return short.length >= STEM_MIN ? short : word
}

function usefulWords(query) {
  const words = split(query)
  const useful = words.filter((word) => !FILLER.has(word))
  return [...new Set(useful.length ? useful : words)]
}

/** What to highlight in a result. Longer words come first, so "comments" wins over "comment". */
export const terms = (query) => [...new Set(usefulWords(query).flatMap((word) => [word, stem(word)]))].sort((a, b) => b.length - a.length)

const LETTER = '[\\p{L}\\p{N}]'

/** A whole word counts in full, the start of a word less, and a match inside a word least. */
function hitsExactly(text, term) {
  const pattern = escapeRegExp(term)
  if (new RegExp(`(?<!${LETTER})${pattern}(?!${LETTER})`, 'u').test(text)) return 1
  if (new RegExp(`(?<!${LETTER})${pattern}`, 'u').test(text)) return 0.6
  return term.length >= STEM_MIN && text.includes(term) ? 0.3 : 0
}

const hits = (text, word) => Math.max(hitsExactly(text, word), stem(word) === word ? 0 : STEM_SCORE * hitsExactly(text, stem(word)))

const repeats = (text, phrase) =>
  Math.min(text.match(new RegExp(`(?<!${LETTER})${escapeRegExp(phrase)}(?!${LETTER})`, 'gu'))?.length ?? 0, MAX_REPEATS)

export const escapeRegExp = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

const bareName = (text) => text.replace(/^[/$]?bt-stack:/, '')

const lowered = ({ page, section }) => ({
  page,
  section,
  title: page.title.toLowerCase(),
  heading: section.heading.toLowerCase(),
  text: section.text.toLowerCase(),
})

const wordScore = ({ section, title, heading, text }, word) =>
  WEIGHT.title * hits(title, word) * (section.id ? 0.4 : 1) + WEIGHT.heading * hits(heading, word) + WEIGHT.text * hits(text, word)

const phraseScore = ({ section, title, heading, text }, phrase) =>
  (repeats(heading, phrase) || (!section.id && repeats(title, phrase)) ? WEIGHT.phraseInHeading : 0) +
  WEIGHT.phraseInText * repeats(text, phrase) +
  (!section.id && bareName(title) === bareName(phrase) ? WEIGHT.exactTitle : 0)

/** A section can miss some of the words. Rare words count for more, and each miss costs. */
export function search(pages, query, limit = 8) {
  const words = usefulWords(query)
  if (!words.length) return []
  const phrase = split(query).join(' ')
  const sections = pages.flatMap((page) => page.sections.map((section) => lowered({ page, section })))
  const scores = sections.map((entry) => words.map((word) => wordScore(entry, word)))
  const rarity = words.map((_, i) => {
    const found = scores.filter((row) => row[i] > 0).length
    return found ? Math.log(1 + sections.length / found) : 0
  })
  const allRarity = rarity.reduce((sum, value) => sum + value, 0)
  if (!allRarity) return []

  const ranked = sections
    .map((entry, at) => {
      const coverage = scores[at].reduce((sum, value, i) => sum + (value ? rarity[i] : 0), 0) / allRarity
      if (coverage < MIN_COVERAGE) return { score: 0 }
      const wordTotal = scores[at].reduce((sum, value, i) => sum + value * rarity[i], 0) / (allRarity / words.length)
      const { page, section } = entry
      return { page, section, score: (wordTotal + phraseScore(entry, phrase)) * coverage ** 2 * KIND[page.kind] * (section.folded ? FOLDED : 1) }
    })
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
