// Os mesmos pontos de vista antes e depois de uma alteração de qualidade: node TESTS/antes_depois.mjs <prefixo>
import { abre } from './base.mjs'; const { p, nav, foto, fim } = await abre(), pre = process.argv[2] ?? 'ad'
await nav('Visita Virtual'); const t = Date.now(); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 120000 }); console.log('carregou em', Date.now() - t, 'ms'); await p.waitForTimeout(2500); await p.keyboard.press('h')
const Z = Object.fromEntries((await p.evaluate(() => __visita.S.zonas.map(z => [z.n, z.min.x, z.min.z, z.min.y, z.max.x, z.max.z, z.max.y]))).map(z => [z[0], z.slice(1)]))
const canto = (n, a, b, c, d) => { const [x0, y0, z0, x1, y1] = Z[n], X = f => x0 + (x1 - x0) * f, Y = f => y0 + (y1 - y0) * f, k = z0 > 2 ? 3 : 0; return [X(a), Y(b), k, X(c), Y(d), k + 1.25] }
const L = { sala: canto('sala', .1, .9, .8, .1), sala2: canto('sala', .9, .9, .1, .2), cozinha: canto('coz', .1, .9, .9, .1), jantar: canto('jan', .1, .1, .9, .9), hall: canto('hall', .2, .9, .8, 0), suite: canto('mst', .1, .9, .9, .1), banho: canto('ism', .15, .85, .9, .1), escritorio: canto('esc', .5, .9, .5, 0), terraco: [2, 12, 0, 10, 3, 1.5], fachada: [22, -8, 0, 8, 1, 2.5], piscina: [16, 16, 0, 5, 25, .5], entrada: [17, -14, 0, 0, -8, 1.5] }
for (const [n, v] of Object.entries(L)) { await p.evaluate(v => __visita.poe(...v), v); await p.waitForTimeout(1300); await foto(`${pre}_${n}`) }
await fim()
