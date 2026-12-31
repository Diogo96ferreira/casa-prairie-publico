// Fotografias da cozinha, do jantar e da garagem na visita, para rever à vista
import { abre } from './base.mjs'; const { p, nav, foto, fim } = await abre()
await nav('Visita Virtual'); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 90000 }); await p.waitForTimeout(1500)
for (const [n, ...v] of [['v_cozinha', 2.1, 3.9, 0, .3, -1.0, 1.0], ['v_cozinha2', 2.0, -.3, 0, -.3, 3.6, 1.0], ['v_jantar', .3, 7.7, 0, 3.6, 4.6, .8], ['v_garagem', 1.2, -5.6, 0, 3.9, -.8, 1.0], ['v_recanto', 4.4, -2.9, 0, 4.0, -.3, .8], ['v_despensa', 3.5, .9, 0, 5, 3.1, 1.2], ['v_corredor', 13.4, 4.2, 0, 13.4, .3, 1.3], ['v_lavandaria', 14.8, 4.2, 0, 16.6, 2.9, 1.1], ['v_roupeiro', 5.2, 1.2, 3, 3.6, .3, 4.1]]) { await p.evaluate(v => __visita.poe(...v), v); await p.waitForTimeout(2200); console.log(n, await p.locator('.sala').innerText()); await foto(n) }
await fim()
