/* Servidor local (só 127.0.0.1): aplicação, documentos do inventário em leitura, vídeos e imagens geradas. */
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'
const AQUI = path.dirname(fileURLToPath(import.meta.url)), DT = path.dirname(AQUI), RAIZ = path.dirname(DT), DIST = path.join(AQUI, 'dist'), PORTA = +(process.env.PORTA || 5200)
const T = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', png: 'image/png', jpg: 'image/jpeg', webp: 'image/webp', svg: 'image/svg+xml', pdf: 'application/pdf', mp4: 'video/mp4', wasm: 'application/wasm', woff2: 'font/woff2', glb: 'model/gltf-binary', md: 'text/plain; charset=utf-8', csv: 'text/csv; charset=utf-8' }
const docs = new Set(JSON.parse(fs.readFileSync(path.join(DIST, 'dados/documentos.json'), 'utf8')).map(d => d.p))
const PASTAS = { videos: path.join(DT, 'VIDEOS'), imagens: path.join(DT, 'RENDERS/web'), modelos: path.join(DT, 'MODELS'), bim: path.join(DT, 'BIM'), relatorios: path.join(DT, 'REPORTS') }
const dentro = (base, p) => { const f = path.resolve(base, p); return f === base || f.startsWith(base + path.sep) ? f : null }
const lista = (d, re) => { try { return fs.readdirSync(d).filter(f => re.test(f)).map(f => { const s = fs.statSync(path.join(d, f)); return { f, kb: Math.round(s.size / 1024), data: s.mtime.toISOString() } }) } catch { return [] } }
const conta = d => { try { return fs.readdirSync(d).filter(f => /^\d{5}\.(png|jpg)$/.test(f)).length } catch { return 0 } }
function manda(req, res, f) {
  let s; try { s = fs.statSync(f) } catch { res.writeHead(404); return res.end('Não encontrado') } if (!s.isFile()) { res.writeHead(404); return res.end() }
  const h = { 'Content-Type': T[path.extname(f).slice(1).toLowerCase()] || 'application/octet-stream', 'Accept-Ranges': 'bytes', 'Cache-Control': f.includes(path.sep + 'assets' + path.sep) ? 'max-age=31536000,immutable' : 'no-cache', 'Last-Modified': s.mtime.toUTCString() }
  if (!req.headers.range && req.headers['if-modified-since'] && Math.floor(s.mtimeMs / 1000) <= Date.parse(req.headers['if-modified-since']) / 1000) { res.writeHead(304); return res.end() }
  const m = /^bytes=(\d*)-(\d*)$/.exec(req.headers.range || ''); let a = 0, b = s.size - 1, c = 200
  if (m && (m[1] || m[2])) { if (m[1]) { a = +m[1]; if (m[2]) b = Math.min(b, +m[2]) } else a = Math.max(0, s.size - +m[2]); if (a > b) { res.writeHead(416, { 'Content-Range': `bytes */${s.size}` }); return res.end() } c = 206; h['Content-Range'] = `bytes ${a}-${b}/${s.size}` }
  h['Content-Length'] = s.size ? b - a + 1 : 0; res.writeHead(c, h); if (req.method === 'HEAD' || !s.size) return res.end(); const st = fs.createReadStream(f, { start: a, end: b }); st.on('error', () => res.destroy()); res.on('close', () => st.destroy()); st.pipe(res)
}
// escolhas de acabamentos: um só ficheiro, com a versão anterior ao lado. Só aceita pedidos da própria página.
const ESC = process.env.ESCOLHAS || path.join(DT, 'PROJECT_DATABASE/escolhas.json')
function grava(req, res) {
  const fim = c => { res.writeHead(c, { 'Content-Type': T.json }); res.end('{}') }; if (req.headers.origin !== 'http://' + req.headers.host || !/^application\/json/.test(req.headers['content-type'] || '')) return fim(403)
  const B = []; let n = 0; req.on('data', b => { n += b.length; if (n <= 512e3) B.push(b) }); req.on('end', () => { if (n > 512e3) return fim(413); let j; try { j = JSON.parse(Buffer.concat(B).toString('utf8')) } catch { return fim(400) } if (j?.tipo !== 'prairie-escolhas') return fim(400)
    try { fs.mkdirSync(path.dirname(ESC), { recursive: true }); if (fs.existsSync(ESC)) fs.copyFileSync(ESC, ESC.replace(/\.json$/, '.anterior.json')); fs.writeFileSync(ESC + '.tmp', JSON.stringify(j, null, 1)); fs.renameSync(ESC + '.tmp', ESC); fim(200) } catch (e) { console.error(e.message); fim(500) } })
}
http.createServer((req, res) => {
  if (!/^(127\.0\.0\.1|localhost)(:\d+)?$/.test(req.headers.host || '')) { res.writeHead(403); return res.end() } if (req.method === 'POST' && req.url === '/api/escolhas') return grava(req, res); if (!['GET', 'HEAD'].includes(req.method)) { res.writeHead(405); return res.end() }
  let p; try { p = decodeURIComponent(new URL(req.url, 'http://x').pathname).slice(1) } catch { res.writeHead(400); return res.end() }
  if (p === 'api/escolhas') { let t = null; try { t = fs.readFileSync(ESC, 'utf8'); JSON.parse(t) } catch { t = null } res.writeHead(200, { 'Content-Type': T.json, 'Cache-Control': 'no-store' }); return res.end(t ?? '{}') }
  if (p === 'api/estado') { res.writeHead(200, { 'Content-Type': T.json, 'Cache-Control': 'no-store' }); return res.end(JSON.stringify({ videos: lista(PASTAS.videos, /\.mp4$/), imagens: lista(PASTAS.imagens, /\.webp$/), modelos: lista(PASTAS.modelos, /\.glb$/), bim: lista(PASTAS.bim, /\.ifc$/), relatorios: lista(PASTAS.relatorios, /\.(pdf|csv|xlsx)$/), fotogramas: { k4: conta(path.join(DT, 'RENDERS/filme/4k')), previa: conta(path.join(DT, 'RENDERS/filme/previa')), obra: conta(path.join(DT, 'RENDERS/obra')) } })) }
  if (p.startsWith('docs/')) { const d = p.slice(5); if (!docs.has(d)) { res.writeHead(404); return res.end('Documento fora do inventário') } return manda(req, res, dentro(RAIZ, d)) }
  const [k, ...r] = p.split('/'); if (PASTAS[k] && r.length) { const f = dentro(PASTAS[k], r.join('/')); if (f) return manda(req, res, f) }
  const f = dentro(DIST, p || 'index.html'); if (!f) { res.writeHead(403); return res.end() } manda(req, res, f)
}).listen(PORTA, '127.0.0.1', () => console.log(`Gémeo digital em http://127.0.0.1:${PORTA}`)).on('error', e => { console.error(e.code === 'EADDRINUSE' ? `A porta ${PORTA} já está em uso: a aplicação já deve estar aberta.` : e.message); process.exit(1) })
