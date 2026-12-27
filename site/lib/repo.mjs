import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

export const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..')

export const read = (file) => fs.readFileSync(path.join(ROOT, file), 'utf8')
export const readBytes = (file) => fs.readFileSync(path.join(ROOT, file))
export const isFile = (file) => fs.statSync(path.join(ROOT, file), { throwIfNoEntry: false })?.isFile() ?? false
export const list = (dir) => fs.readdirSync(path.join(ROOT, dir)).filter((name) => !name.startsWith('.')).sort()
