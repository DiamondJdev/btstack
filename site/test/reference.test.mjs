import assert from 'node:assert/strict'
import { test } from 'node:test'
import { parseReference } from '../lib/reference.mjs'

const ENTRY = '## how\n\nTraces code.\n\nUse it when:\n\n- You are new to it.\n\n```text\n/bt-stack:how do refunds work\n```\n'

test('reads the description, the situations and the prompts', () => {
  assert.deepEqual(parseReference(`# Skills\n\nAll of them.\n\n${ENTRY}`, 'x.md'), {
    intro: 'All of them.',
    entries: [
      { name: 'how', description: 'Traces code.', when: ['You are new to it.'], prompts: ['/bt-stack:how do refunds work'] },
    ],
  })
})

test('names the entry that has no prompt', () => {
  assert.throws(() => parseReference(ENTRY.replace(/```[\s\S]*/, ''), 'x.md'), /x\.md: "how" needs/)
})

test('refuses two entries with one name', () => {
  assert.throws(() => parseReference(ENTRY + ENTRY, 'x.md'), /two entries for how/)
})
