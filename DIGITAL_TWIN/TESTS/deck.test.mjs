import { abre } from './base.mjs'; const { p, nav, ver, foto, fim, tenta } = await abre(), V = (f, x) => p.evaluate(f, x), S = ms => p.waitForTimeout(ms)
await nav('Visita Virtual'); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 60000 }); await S(1500)
const est = () => V(() => { const T = __visita.S.telas; return T && { a: T.a, t: T.t, v: T.g.visible, teto: T.teto.visible } })
const vistas = { rel: [10, 21, 0, 9, 12, 1.4], dentro: [6, 12.6, 0, 12, 10.5, 1.3], churrasco: [4, 14.5, 0, 0.5, 10.5, 1] }
const fotos = async n => { for (const [k, v] of Object.entries(vistas)) { await V(v => __visita.poe(...v), v); await S(700); await p.screenshot({ path: `../SCREENSHOTS/deck_${n}_${k}.png` }).catch(() => p.screenshot({ path: `SCREENSHOTS/deck_${n}_${k}.png` })) } }
await tenta('telas', async () => {
  ver('abre no verão (telas recolhidas)', (await est())?.v === false, JSON.stringify(await est())); await fotos('aberto')
  const b = p.getByText('Fechar o deck (inverno)').first(); ver('interruptor existe', await b.count() > 0); await b.click(); await S(3500)
  let e = await est(); ver('fecha', e.a === 1 && e.t === 1 && e.v && e.teto, JSON.stringify(e)); await fotos('fechado')
  await V(() => __visita.dia?.(0)); await S(1200); await fotos('fechado_b'); await b.click(); await S(3500); e = await est(); ver('volta a recolher', e.t === 0 && !e.v, JSON.stringify(e)) })
await fim()
