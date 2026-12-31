// Fotografias das paredes de perto e a meia distância, para rever à vista: node TESTS/vistas_paredes.mjs [prefixo]
import { abre } from './base.mjs'; const { p, nav, foto, fim } = await abre(), pre = process.argv[2] ?? 'pa'
await nav('Visita Virtual'); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 90000 }); await p.waitForTimeout(1200); await p.keyboard.press('h')
for (const [n, ...v] of [['sala', 6.4, 7.6, 0, 11.5, 3.4, 1.7], ['perto', 13.6, 7.0, 0, 13.0, 5.2, 1.5], ['jantar', 4.8, 5.2, 0, -.8, 6.4, 1.4], ['suite', 16.3, 6.4, 3, 12.9, 6.2, 4.3], ['quarto', 2.2, 4.6, 3, -.6, 7.6, 4.2], ['corredor', 13.4, 4.2, 0, 13.4, .3, 1.3], ['hall', 7.6, 1.6, 0, 5.6, 3.4, 1.7], ['cozinha', 2.0, -.3, 0, 2.6, 4.0, 1.5]]) { await p.evaluate(v => __visita.poe(...v), v); await p.waitForTimeout(1300); await foto(pre + '_' + n) }
await fim()
