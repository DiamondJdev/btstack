// The sidebar. A guide page that is missing here fails the build.
const GUIDE = 'plugin/docs/guide'

export const NAV = [
  {
    group: 'Get started',
    pages: [
      { url: '/', file: `${GUIDE}/README.md`, icon: 'book-open', title: 'Overview' },
      { url: '/setup/', file: `${GUIDE}/01-setup.md`, icon: 'download', title: 'Install and set up' },
      { url: '/route-work/', file: `${GUIDE}/02-poteto-mode.md`, icon: 'route' },
    ],
  },
  {
    group: 'Daily work',
    pages: [
      { url: '/understand/', file: `${GUIDE}/03-understand.md`, icon: 'search' },
      { url: '/design/', file: `${GUIDE}/04-design.md`, icon: 'pencil-ruler' },
      { url: '/build/', file: `${GUIDE}/05-build-and-clean.md`, icon: 'hammer' },
      { url: '/verify/', file: `${GUIDE}/06-verify-and-ship.md`, icon: 'shield-check' },
    ],
  },
  {
    group: 'Go further',
    pages: [
      { url: '/overnight/', file: `${GUIDE}/07-overnight.md`, icon: 'moon' },
      { url: '/steer/', file: `${GUIDE}/08-principles.md`, icon: 'compass' },
      { url: '/make-it-yours/', file: `${GUIDE}/09-make-it-yours.md`, icon: 'sliders-horizontal' },
    ],
  },
  {
    group: 'Prompts',
    pages: [
      { url: '/word-the-prompt/', file: 'help/prompting.md', icon: 'message-square' },
      { url: '/prompts/', file: 'help/recipes.md', icon: 'clipboard-list' },
      { url: '/recipes-and-pitfalls/', file: `${GUIDE}/10-recipes-and-pitfalls.md`, icon: 'triangle-alert' },
    ],
  },
  {
    group: 'Reference',
    pages: [
      { url: '/skills/', file: 'help/skills.md', icon: 'blocks', index: 'skill' },
      { url: '/playbooks/', file: 'help/playbooks.md', icon: 'list-checks', index: 'playbook' },
      { url: '/principles/', file: 'help/principles.md', icon: 'scale', index: 'principle' },
    ],
  },
]

export const REFERENCE = {
  skill: {
    source: (name) => `plugin/skills/${name}/SKILL.md`,
    heading: (name) => `/bt-stack:${name}`,
    when: 'When to use it',
    fold: 'Read the full skill',
  },
  principle: {
    source: (name) => `plugin/skills/principle-${name}/SKILL.md`,
    heading: (name) => sentenceCase(name),
    when: 'When it applies',
    fold: 'Read the full principle',
  },
  playbook: {
    source: (name) => `plugin/playbooks/${name}.md`,
    heading: (name) => sentenceCase(name),
    when: 'When it runs',
    fold: 'Read the full playbook',
  },
}

function sentenceCase(name) {
  const words = name.replaceAll('-', ' ')
  return words[0].toUpperCase() + words.slice(1)
}
