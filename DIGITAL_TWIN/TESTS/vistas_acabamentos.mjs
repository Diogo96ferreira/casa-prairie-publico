// Fotografias de combinações de acabamentos, para rever à vista escala, veio e cor: node TESTS/vistas_acabamentos.mjs (com BASE num servidor de testes)
import { abre } from './base.mjs'; const { p, nav, foto, fim } = await abre(); await nav('Materiais'); await p.waitForFunction(() => window.__visita?.S?.pronto, null, { timeout: 90000 }); await p.waitForTimeout(800)
const poe = e => p.evaluate(async e => { const s = JSON.stringify({ tipo: 'prairie-escolhas', t: 1, esc: e, configs: [], difs: {}, kelvin: 3000 }), i = document.querySelector('input[type=file]'), d = new DataTransfer(); d.items.add(new File([s], 'e.json', { type: 'application/json' })); i.files = d.files; i.dispatchEvent(new Event('change', { bubbles: true })) }, e)
const J = [
 ['coz1', { frentes: 'nogueira', bancada: 'calacatta', ceramico: 'pl_moleanos', 'parede@coz': 't_salva' }, [2.0, 3.6, 0, .3, -.6, 1.0]],
 ['coz2', { frentes: 'l_verde', bancada: 'carvalho_x', ceramico: 'xadrez', metais: 'cobre' }, [2.0, 3.6, 0, .3, -.6, 1.0]],
 ['sala1', { soalho: 'espinha', lareira: 'pedra_seca', sofas: 'boucle_cru', tapete: 'juta', lambril: 'nogueira' }, [6.0, 4.4, 0, 10.8, 6.6, 1.2]],
 ['sala2', { soalho: 'pl_trav_prata', lareira: 'pl_marquina', sofas: 'pele_conhaque', parede: 't_petroleo', cortinas: 'grafite' }, [6.4, 7.6, 0, 11.5, 3.4, 1.4]],
 ['is', { parede_is: 'zellige_verde', is_movel: 'nogueira', is_pedra: 'estremoz', metais: 'preto', ceramico: 'terracota' }, [15.1, 2.4, 3, 16.8, 1.4, 4]],
 ['fach1', { tijolo: 'xisto', reboco: 'r_branco', caixilho: 'bronze', porta_ent: 'l_verde', acesso: 'cubo_granito' }, [12.4, -12.5, 0, 8.8, -2.2, 1.8]],
 ['fach2', { tijolo: 'tabuas_queimadas', reboco: 'r_antracite', deck: 'ipe', piscina: 'pastilha_verde', muro: 'pedra_irregular' }, [2.4, 20.2, -1.2, 10, 9, 1.8]],
 ['quarto', { soalho: 'regua_nogueira', parede: 'cal_barro', portas: 'carvalho_preto', forro: 'ripado_nogueira', moveis: 'nogueira' }, [16.3, 6.4, 3, 12.9, 6.2, 4.1]]]
for (const [n, e, v] of J) { await poe(e); await p.waitForTimeout(1600); await p.evaluate(v => __visita.poe(...v), v); await p.waitForTimeout(700); await foto('ac_' + n) }
await p.locator('.gac-t', { hasText: 'Bancada e ilha' }).click(); await p.waitForTimeout(700); await foto('ac_painel'); await fim()
