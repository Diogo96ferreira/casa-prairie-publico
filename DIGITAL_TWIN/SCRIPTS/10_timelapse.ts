/* Linha de tempo do vídeo da obra, com os mesmos motores CPM e custos da aplicação. uso: node SCRIPTS/10_timelapse.ts */
import { readFileSync, writeFileSync } from 'node:fs'
import { cpm, diasUteis } from '../APPLICATION/src/motor/cpm.ts'; import { linhas, curva, PRESSUP } from '../APPLICATION/src/motor/custos.ts'
const J = (f: string) => JSON.parse(readFileSync(new URL(`../APPLICATION/public/dados/${f}.json`, import.meta.url), 'utf8')), N = 1680
const A = [...J('calendario').map(([id, nome, s, d]: any) => ({ id, nome, dur: s * 5, eq: 4, deps: d.map((de: string) => ({ de, tipo: 'FS', lag: 0 })) })), { id: 'f2', nome: 'Fase 2, opcional: piscina, jardim e horta', dur: 40, eq: 5, deps: [{ de: 'ext', tipo: 'FS', lag: 0 }] }]
A.at(-1).deps = [{ de: 'fim', tipo: 'FS', lag: 0 }] // no vídeo, a fase 2 vem depois da casa entregue
const p = cpm(A), L = linhas(J('artigos'), {}, { ...PRESSUP, fase2: true }), c = curva(L, p), D = diasUteis({ inicio: '2027-03-01', feriados: true, agosto: true, sabados: false }, Math.ceil(p.fim) + 2)
/* o tempo corre mais depressa na espera do aterro, em que nada se vê mudar */
const peso = (t: number) => t >= p.nos.esp.es && t < p.nos.esp.ef ? .3 : t >= p.nos.cur.es && t < p.nos.cur.ef ? .5 : 1, ac = [0]; for (let t = 0; t < p.fim; t += .1) ac.push(ac.at(-1)! + peso(t + .05)); const T = ac.at(-1)!
const quando = (t: number) => ac[Math.min(ac.length - 1, Math.max(0, Math.round(t * 10)))] / T * (N - 30)
const E = J('elementos').filter((e: any) => p.nos[e.act] && e.g[3]).map((e: any) => { const n = p.nos[e.act], d = n.ef - n.es; return [e.id, +quando(n.es + d * (e.j?.[0] ?? 0)).toFixed(1), +quando(n.es + d * Math.max(e.j?.[1] ?? 1, (e.j?.[0] ?? 0) + .02)).toFixed(1)] })
const Q: any[] = []; let k = 0; for (let f = 0; f < N; f++) { while (k < ac.length - 1 && ac[k + 1] / T * (N - 30) <= f) k++; const t = Math.min(p.fim, k / 10), i = Math.floor(t); let g = c[Math.min(c.length - 1, i)] ?? 0; if (t >= p.fim) g = c.at(-1)!; const v = A.filter((a: any) => t >= p.nos[a.id].es && t < p.nos[a.id].ef).sort((a: any, b: any) => +p.nos[b.id].critica - +p.nos[a.id].critica); Q.push({ s: Math.min(Math.ceil(p.fim / 5), Math.floor(t / 5) + 1), d: D[Math.min(D.length - 1, i)].toISOString().slice(0, 10), f: v.map((a: any) => a.nome).slice(0, 2), g: Math.round(g) }) }
const m = (id: string) => [quando(p.nos[id].es), quando(p.nos[id].ef)]
writeFileSync(new URL('../PROJECT_DATABASE/saida/timelapse.json', import.meta.url), JSON.stringify({ N, dias: p.fim, total: Math.round(c.at(-1)!), E, Q, esc: m('esc'), ate: m('ate'), ext: m('ext'), f2: m('f2') })); console.log(E.length, 'elementos', p.fim, 'dias', c.at(-1), Q[800], Q.at(-1))
