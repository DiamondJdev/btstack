// Parses help/skills.md, help/principles.md and help/playbooks.md.
// Each entry is a "## name" heading, a description, a "Use it when:" list and one or more prompts.

export function parseReference(markdown, file) {
  const [head, ...blocks] = markdown.split(/^## /m)
  const intro = head.replace(/^# .*\n/, '').trim()
  const entries = blocks.map((block) => parseEntry(block, file))
  const names = entries.map((entry) => entry.name)
  const repeated = names.find((name, i) => names.indexOf(name) !== i)
  if (repeated) throw new Error(`${file}: two entries for ${repeated}`)
  return { intro, entries }
}

function parseEntry(block, file) {
  const name = block.slice(0, block.indexOf('\n')).trim()
  const [description, rest] = block.slice(name.length).split('Use it when:')
  const when = [...(rest ?? '').matchAll(/^- (.+)$/gm)].map((match) => match[1])
  const prompts = [...(rest ?? '').matchAll(/^```text\n([\s\S]+?)\n```$/gm)].map((match) => match[1])
  if (!description.trim() || !when.length || !prompts.length) {
    throw new Error(`${file}: "${name}" needs a description, a "Use it when:" list and a prompt`)
  }
  return { name, description: description.trim(), when, prompts }
}
