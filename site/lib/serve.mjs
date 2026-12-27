import http from 'node:http'
import path from 'node:path'

const TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.md': 'text/markdown; charset=utf-8',
  '.css': 'text/css',
  '.js': 'text/javascript',
  '.json': 'application/json',
  '.svg': 'image/svg+xml',
  '.jpg': 'image/jpeg',
  '.woff2': 'font/woff2',
}

/**
 * A local server for previews and tests. Firefly uses nginx.
 * `files()` returns the built site, and `inject` adds markup to each page.
 */
export function startServer({ files, port = 0, inject = '', routes = {} }) {
  const server = http.createServer((request, response) => {
    const { pathname } = new URL(request.url, 'http://localhost')
    if (routes[pathname]) return response.end(routes[pathname]())
    const site = files()
    const wanted = pathname.endsWith('/') ? `${pathname}index.html` : pathname
    const name = site.has(wanted) ? wanted : '/404.html'
    const body = site.get(name)
    response.writeHead(name === wanted ? 200 : 404, { 'content-type': TYPES[path.extname(name)], 'cache-control': 'no-store' })
    response.end(name.endsWith('.html') ? body.replace('</body>', `${inject}</body>`) : body)
  })
  return new Promise((resolve, reject) => {
    server.once('error', reject)
    server.listen(port, '127.0.0.1', () => resolve({ url: `http://localhost:${server.address().port}`, close: () => server.close() }))
  })
}
