/** Checks every internal link, heading link and image in the built pages. */
export function brokenLinks(files) {
  const pages = [...files].filter(([name]) => name.endsWith('.html'))
  const ids = new Map(pages.map(([name, html]) => [name, new Set([...html.matchAll(/ id="([^"]+)"/g)].map((m) => m[1]))]))
  return pages.flatMap(([name, html]) =>
    [...html.matchAll(/ (?:href|src)="([/#][^"]*)"/g)]
      .map((match) => match[1])
      .filter((target) => {
        const [path, anchor] = target.split('#')
        const file = !path ? name : path.endsWith('/') ? `${path}index.html` : path
        return !files.has(file) || (anchor && !ids.get(file)?.has(anchor))
      })
      .map((target) => `${name} -> ${target}`),
  )
}
