import assert from 'node:assert/strict'
import { test } from 'node:test'
import { renderMarkdown } from '../lib/markdown.mjs'

const render = (markdown, link = (href) => ({ href })) => renderMarkdown(markdown, { link, image: (href) => href })

test('shows a placeholder in prose instead of dropping it as an unknown tag', () => {
  assert.match(render('Read <thread> first.').html, /Read &lt;thread&gt; first\./)
})

test('escapes HTML in code', () => {
  const { html } = render('```text\n<script>alert(1)</script>\n```\n\nand `<img src=x>`')
  assert.doesNotMatch(html, /<script|<img/)
})

test('turns a long prompt in a list into a block to copy, and leaves a short command inline', () => {
  const { html } = render('- Bug: `/bt-stack <symptom>. repro first, then fix and verify.`\n- `/bt-stack:bro` restates it.')
  assert.match(html, /<ul class="prompts">/)
  assert.equal(html.match(/class="copy"/g).length, 1)
  assert.match(html, /<code class="nowrap">\/bt-stack:bro<\/code>/)
})

test('keeps the text and drops the link when a target has no page', () => {
  assert.match(render('See [the script](x.sh).', () => null).html, /<p>See the script\.<\/p>/)
})

test('gives repeated headings different ids, and search sections the same ids', () => {
  const { headings, sections } = render('## Steps\n\none\n\n## Steps\n\ntwo')
  assert.deepEqual(headings.map(({ id }) => id), ['steps', 'steps-1'])
  assert.deepEqual(sections, [
    { id: 'steps', heading: 'Steps', text: 'one' },
    { id: 'steps-1', heading: 'Steps', text: 'two' },
  ])
})

test('does not read a shell comment as a heading', () => {
  const { sections } = render('```bash\n# not a heading\n```')
  assert.deepEqual(sections.map(({ heading }) => heading), [''])
})
