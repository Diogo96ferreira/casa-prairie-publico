// Pontos elétricos e VMC à altura dos olhos: node TESTS/vistas_pontos.mjs <prefixo>
import { abre } from './base.mjs'; const { p, nav, foto, fim } = await abre(), pre = process.argv[2] ?? 'pt'
await nav('Visita Virtual'); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 90000 }); await p.waitForTimeout(2500); await p.keyboard.press('h')
for (const [n, ...v] of [['vidraca', 11.5, 4.6, 0, 6, 8.3, 1.6], ['courete', 2.8, 5.2, 0, 5.3, 8, 1], ['passadico', 6.2, 2.45, 3, 12, 2.2, 4.4], ['vmc_sala', 7, 7.2, 0, 7.2, 3.4, 2.8]]) { await p.evaluate(v => __visita.poe(...v), v); await p.waitForTimeout(900); await foto(`${pre}_${n}`) }
await fim()
