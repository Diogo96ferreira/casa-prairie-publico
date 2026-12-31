// Percorre a pé o jardim plano e a casa: node TESTS/percurso_jardim.mjs
import { abre } from './base.mjs'; const { p, nav, foto, fim } = await abre()
await nav('Visita Virtual'); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 90000 }); await p.waitForTimeout(2000)
const pos = () => p.evaluate(() => [__visita.pes.x, __visita.pes.z, __visita.pes.y].map(v => +v.toFixed(2)))
for (const [n, v, t] of [['terraço -> portão -> piscina', [7.5, 11, 0, 7.5, 26, 0], 10000], ['piscina -> terraço', [7.5, 24.3, -.16, 7.5, 9, 0], 10000], ['acesso -> pátio', [33, -14, 0, 0, -14, 0], 8000], ['relvado -> pomar', [10, 17.5, -.2, 30, 18, 0], 8000], ['entrar no galinheiro', [28.2, 19.9, -.2, 33, 19.9, 0], 4000], ['vedação do galinheiro trava', [28.5, 24.5, -.2, 33, 24.5, 0], 4000], ['vedação da piscina trava', [12, 18.5, -.2, 12, 26, 0], 5000]]) { await p.evaluate(v => __visita.poe(...v), v); await p.waitForTimeout(600); const a = await pos(); await p.keyboard.down('KeyW'); await p.waitForTimeout(t); await p.keyboard.up('KeyW'); console.log(n, a, '->', await pos()) }
await p.evaluate(() => __visita.poe(2.33, 8.0, 0, -.5, 9, 2.4)); await p.waitForTimeout(1200); await foto('ex_jantar_canto')
await fim()
