// Todas as divisões, as quatro paredes e o teto: node TESTS/vistas_divisoes.mjs <prefixo> <parte 0|1>
import { abre } from './base.mjs'; const { p, nav, foto, fim } = await abre(), pre = process.argv[2] ?? 'dv', parte = +(process.argv[3] ?? 0)
await nav('Visita Virtual'); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 90000 }); await p.waitForTimeout(2500); await p.keyboard.press('h')
const Z = await p.evaluate(() => __visita.S.zonas.map(z => [z.n, z.min.x, z.min.z, z.min.y, z.max.x, z.max.z, z.max.y]))
for (const [i, [n, x0, y0, z0, x1, y1, z1]] of Z.entries()) { if (i % 2 !== parte || n === 'entrada') continue; const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, b = z0 > 2 ? 3 : 0, h = b + (z1 - b > 3.2 && b === 0 ? 2.6 : 1.7)
  for (const [q, x, y, a, c] of [['n', cx, y1 - .45, cx + .3, y0], ['s', cx, y0 + .45, cx - .3, y1], ['e', x0 + .45, cy, x1, cy + .3], ['o', x1 - .45, cy, x0, cy - .3]]) { await p.evaluate(v => __visita.poe(...v), [x, y, b, a, c, h]); await p.waitForTimeout(650); await foto(`${pre}_${n}_${q}`) } }
await fim()
