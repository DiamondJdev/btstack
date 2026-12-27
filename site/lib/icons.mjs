import fs from 'node:fs'
import { createRequire } from 'node:module'
import path from 'node:path'

const ICON_DIR = path.join(path.dirname(createRequire(import.meta.url).resolve('lucide-static/package.json')), 'icons')

export const icon = (name) =>
  fs
    .readFileSync(path.join(ICON_DIR, `${name}.svg`), 'utf8')
    .replace(/<!--[\s\S]*?-->/, '')
    .replace(/\s+class="[^"]*"/, '')
    .replace(/\s*\n\s*/g, ' ')
    .replace('<svg', '<svg aria-hidden="true"')
    .trim()

export const LOGO =
  '<svg class="logo" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 2 22 7.2 12 12.4 2 7.2z"/><path d="m4.6 10.9 7.4 3.9 7.4-3.9L22 12.3 12 17.5 2 12.3z" opacity=".62"/><path d="m4.6 16 7.4 3.9 7.4-3.9 2.6 1.4L12 22.6 2 17.4z" opacity=".32"/></svg>'
