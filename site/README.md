# Docs site

A website built from the Markdown in `plugin/` and `help/`. Those files stay where they are, because agents read them too. Edit one, and both the agents and the site have the change.

## Read it on this computer

You need Node 22 or later.

```bash
cd site
npm ci
npm run dev
```

Open <http://localhost:4321>. The page reloads when you save a file in `plugin/` or `help/`.

## Where a page comes from

| Page | Source |
|---|---|
| Guide | `plugin/docs/guide/` |
| Prompts | `help/prompting.md`, `help/recipes.md` |
| What a skill, playbook or principle does, when to use it, and its prompts | `help/skills.md`, `help/playbooks.md`, `help/principles.md` |
| The folded full text on those pages | `plugin/skills/`, `plugin/playbooks/` |
| The sidebar's order and icons | `site/lib/nav.mjs` |

A file that a page links to, such as `code.md`, gets its own page.

When you add a skill, playbook or principle, add its entry to the matching file in `help/`. `python3 scripts/check.py` fails until you do. When you add a guide page, add it to `site/lib/nav.mjs`. The build fails on a missing entry, a broken link or a link to a heading that is gone.

## Check a change

```bash
npm test
npm run test:browser
```

The browser tests open every page in Chrome at desktop and phone width. Set `SHOTS=<folder>` to save screenshots, or `SITE_URL=<address>` to test a running copy.

## Deploy to Firefly

This makes the docs public at `https://bt-stack.diamondjdev.me`. From the repository root, with Docker running and this computer on the tailnet:

```bash
~/Documents/firefly/deploy/ship.sh bt-stack-docs . site/deploy/firefly.yaml
```

The public site does not update by itself. A merge or a push changes nothing there until someone runs this command again. Firefly's rules ask for the owner's approval on each run.
