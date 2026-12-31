import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { D, disco, temDisco } from './dados'
import { artigosAcab, limpaEsc, migra, type Pacote } from './motor/acabamentos'
import { cpm, nivela, aplica, diasUteis, type Ativ, type Calendario, type Cenario, type Dep, type Plano } from './motor/cpm'
import { linhas, curva, soma, PRESSUP, type Ajuste, type Pressup } from './motor/custos'
import { ALT0, type Alt } from './motor/terreno'
export type Vista = 'geral' | 'arq' | 'visita' | 'est' | 'esp' | '4d' | 'plan' | 'orc' | 'ter' | 'log' | 'sol' | 'mat' | 'doc' | 'rel' | 'vid' | 'def'
export interface Equip { id: string; tipo: string; nome: string; x: number; y: number; rot: number; raio: number; alt: number; larg: number; comp: number; zona: number }
export interface VistaG { id: string; nome: string; onde: 'visita' | 'bim'; d: number[] }
export interface Config { id: string; nome: string; esc: Record<string, string> }
interface Persist {
  tema: 'claro' | 'escuro'; quali: 'desempenho' | 'equilibrado' | 'ultra'; cal: Calendario; atv: Record<string, { dur?: number; eq?: number; deps?: Dep[]; minInicio?: number }>; cens: string[]; param: Record<string, number>; maxEq: number
  aj: Record<string, Ajuste>; prs: Pressup; alt: Alt; equip: Equip[]; vistas: VistaG[]; esc: Record<string, string>; configs: Config[]; olho: number; vel: number; fov: number; sens: number; autoPortas: boolean; difs: Record<string, number>; kelvin: number; escT: number
}
interface Est extends Persist {
  vista: Vista; pronto: boolean; intro: boolean; ui: boolean; nav: boolean; painel: boolean; sel: number | null; hover: number | null
  discOff: Record<string, boolean>; catOff: Record<string, boolean>; piso: string | null; sala: string | null; semCob: boolean; semExt: boolean; raioX: boolean; arame: boolean; orto: boolean; explode: number; corte: { h: number | null; x: number | null; y: number | null }; logFase: 'estrutura' | 'fachada' | 'pronta'; nomes: boolean; medir: boolean; pts: number[][]; cotas: boolean; planta: boolean; etiq: boolean; fundo: boolean; acab: number; corPor: 'material' | 'disciplina' | 'estado' | 'planta'
  t: number; toca: boolean; vel4d: number; passo: 'dia' | 'semana' | 'mes'; inter: string | null; terModo: 'prop' | 'nat' | 'dif' | 'declive'; perfil: { eixo: 'x' | 'y'; v: number }; dia: number; hora: number; solar: boolean; eqSel: string | null; docSel: string | null; docElem: string | null; cam: { p: number[]; a: number[]; n: number } | null
  set: (p: Partial<Est> | ((s: Est) => Partial<Est>)) => void; ir: (v: Vista) => void; camara: (p: number[], a: number[]) => void
}
export const CAL0: Calendario = { inicio: '2027-03-01', feriados: true, agosto: true, sabados: false }
const LIMPO = { discOff: {}, catOff: {}, piso: null, sala: null, semCob: false, semExt: false, raioX: false, arame: false, explode: 0, corte: { h: null, x: null, y: null }, medir: false, pts: [], cotas: false, planta: false, etiq: false, acab: 0, corPor: 'material' as const, inter: null, toca: false, solar: false, fundo: true, terModo: 'prop' as const, eqSel: null, logFase: 'fachada' as const, nomes: true }
/** predefinições de visibilidade ao entrar em cada vista */
const REDES = { ELE: true, ITE: true, AGU: true, ESG: true, PLU: true, AVC: true }
const ENTRA: Partial<Record<Vista, Partial<Est>>> = { est: { discOff: { ARQ: true, MOB: true, ELE: true, ITE: true, AGU: true, ESG: true, PLU: true, AVC: true, FV: true, EXT: true } }, esp: { raioX: true, discOff: { MOB: true, EXT: true, EST: true } }, '4d': { discOff: { MOB: true } }, geral: { discOff: REDES }, log: { discOff: REDES }, ter: { discOff: REDES }, sol: { solar: true, discOff: REDES }, arq: { discOff: REDES } }
export const useE = create<Est>()(persist((set, get) => ({
  tema: 'escuro', quali: 'equilibrado', cal: CAL0, atv: {}, cens: [], param: {}, maxEq: 0, aj: {}, prs: PRESSUP, alt: ALT0, equip: [], vistas: [], esc: {}, configs: [], olho: 1.65, vel: 1.55, fov: 58, sens: 1, autoPortas: true, difs: {}, kelvin: 3000, escT: 0,
  vista: 'geral', pronto: false, intro: true, ui: true, nav: true, painel: true, sel: null, hover: null, orto: false, ...LIMPO, discOff: REDES, t: 0, vel4d: 1, passo: 'semana', perfil: { eixo: 'y', v: 8 }, dia: 288, hora: 15, docSel: null, docElem: null, cam: null,
  set: p => set(p as any), ir: v => { if (v === get().vista) return set({ painel: true }); const perto = get().inter; set({ ...LIMPO, ...ENTRA[v], vista: v, painel: !(v === 'visita' && matchMedia('(pointer:coarse)').matches), sel: null, orto: false }); if (perto) get().camara([36, 41, 19], [12, 4, .5]) }, camara: (p, a) => set(s => ({ cam: { p, a, n: (s.cam?.n ?? 0) + 1 } }))
}), { name: 'prairie-gemeo', version: 3, migrate: (s: any, v) => ({ ...s, ...(v < 2 ? { equip: [] } : {}), esc: migra(s.esc), configs: (s.configs ?? []).map((c: any) => ({ ...c, esc: migra(c.esc) })), escT: Object.keys(s.esc ?? {}).length || s.configs?.length ? 1 : 0 }), partialize: s => Object.fromEntries((['tema', 'quali', 'cal', 'atv', 'cens', 'param', 'maxEq', 'aj', 'prs', 'alt', 'equip', 'vistas', 'esc', 'configs', 'olho', 'vel', 'fov', 'sens', 'autoPortas', 'difs', 'kelvin', 'escT'] as const).map(k => [k, s[k]])) as any }))

/* ---------- planeamento derivado (com memória) */
const EQ0: Record<string, number> = { est: 4, esc: 4, ate: 3, esp: 0, fab: 0, fun: 6, cur: 0, lsf: 6, cob: 5, cxf: 0, cxm: 4, ins: 8, mem: 4, eti: 5, bet: 4, gc: 5, aca: 7, ext: 5, com: 5, fim: 3, f2: 5 }
export const F2_DUR = 40
export const CENARIOS: (Cenario & { par?: { n: string; v: number; un: string; alvo: string[]; modo: 'somar' | 'fator' } })[] = [
  { id: 'jan', nome: 'Entrega tardia da caixilharia', nota: 'Fabrico da caixilharia demora mais', efeitos: [], par: { n: 'Atraso', v: 20, un: 'dias', alvo: ['cxf'], modo: 'somar' } },
  { id: 'aco', nome: 'Atraso dos materiais estruturais', nota: 'Fabrico do LSF e do aço laminado', efeitos: [], par: { n: 'Atraso', v: 30, un: 'dias', alvo: ['fab'], modo: 'somar' } },
  { id: 'chuva', nome: 'Mau tempo prolongado', nota: 'Terras, fundação, cobertura, fachadas e exteriores mais lentos', efeitos: [], par: { n: 'Duração', v: 25, un: '%', alvo: ['esc', 'ate', 'fun', 'cob', 'eti', 'ext'], modo: 'fator' } },
  { id: 'esc', nome: 'Imprevistos na escavação', nota: 'Rocha, água ou aterros antigos (não há estudo geotécnico)', efeitos: [], par: { n: 'Atraso', v: 15, un: 'dias', alvo: ['esc'], modo: 'somar' } },
  { id: 'fun', nome: 'Atraso na fundação', nota: 'Laje, vigas de bordadura e redes enterradas', efeitos: [], par: { n: 'Atraso', v: 10, un: 'dias', alvo: ['fun'], modo: 'somar' } },
  { id: 'menos', nome: 'Equipa reduzida', nota: 'Trabalhos de mão de obra intensiva mais lentos', efeitos: [], par: { n: 'Duração', v: 35, un: '%', alvo: ['ins', 'eti', 'bet', 'gc', 'aca'], modo: 'fator' } },
  { id: 'mais', nome: 'Equipas adicionais', nota: 'Reforço nos acabamentos e nas instalações', efeitos: [], par: { n: 'Duração', v: -25, un: '%', alvo: ['ins', 'gc', 'aca', 'eti'], modo: 'fator' } },
  { id: 'falta', nome: 'Rutura de materiais de acabamento', nota: 'Cerâmicos, soalho, cozinha', efeitos: [], par: { n: 'Atraso', v: 15, un: 'dias', alvo: ['aca'], modo: 'somar' } },
  { id: 'rev', nome: 'Revisão de projeto', nota: 'Alterações depois do início: fabrico e instalações param', efeitos: [], par: { n: 'Atraso', v: 10, un: 'dias', alvo: ['fab', 'ins'], modo: 'somar' } }]
export const cenario = (c: (typeof CENARIOS)[number], v: number): Cenario => ({ ...c, efeitos: c.par!.alvo.map(act => c.par!.modo === 'somar' ? { act, somar: v } : { act, fator: Math.max(.1, 1 + v / 100) }) })
export const atividades0 = (f2: boolean): Ativ[] => [...D.cal.map(([id, nome, s, d]) => ({ id, nome, dur: s * 5, eq: EQ0[id] ?? 4, deps: d.map(de => ({ de, tipo: 'FS' as const, lag: 0 })) })), ...(f2 ? [{ id: 'f2', nome: 'Fase 2: piscina, espaço dos cães, jardim e horta (opcional)', dur: F2_DUR, eq: EQ0.f2, deps: [{ de: 'ext', tipo: 'FS' as const, lag: 0 }] }] : [])]
type Ch = Pick<Est, 'atv' | 'cens' | 'param' | 'maxEq' | 'cal' | 'aj' | 'prs' | 'esc' | 'difs'>
export interface Prog { A0: Ativ[]; A: Ativ[]; base: Plano; rev: Plano; datas: Date[]; L: ReturnType<typeof linhas>; total: number; custo: number[]; custoBase: number[]; extra: number }
let mem: { k: unknown[]; v: Prog } | null = null
export function programa(s: Ch): Prog {
  const k = [s.atv, s.cens, s.param, s.maxEq, s.cal, s.aj, s.prs, s.esc, s.difs]; if (mem && k.every((x, i) => x === mem!.k[i])) return mem.v
  const A0 = atividades0(s.prs.fase2), ed = A0.map(a => ({ ...a, ...s.atv[a.id] })), A = aplica(ed, CENARIOS.filter(c => s.cens.includes(c.id)).map(c => cenario(c, s.param[c.id] ?? c.par!.v)))
  const base = cpm(A0); let rev: Plano; try { rev = s.maxEq ? nivela(A, Math.max(1, s.maxEq)) : cpm(A) } catch { rev = base }
  const L = linhas(s.prs.acab === false ? D.art : { ...D.art, ...artigosAcab(D.acab.grupos, D.art, s.esc, s.difs, z => D.postos.find(p => p.z === z)?.nome ?? z) }, s.aj, s.prs), total = soma(L, l => l.tot), extra = Math.max(0, rev.fim - base.fim) / 5 * s.prs.fixoSemana
  const v = { A0, A, base, rev, datas: diasUteis(s.cal, Math.ceil(Math.max(rev.fim, base.fim)) + 1), L, total: total + extra, extra, custo: curva(L, rev, extra), custoBase: curva(L, base) }; mem = { k, v }; return v
}
export const usePrograma = () => { const atv = useE(s => s.atv), cens = useE(s => s.cens), param = useE(s => s.param), maxEq = useE(s => s.maxEq), cal = useE(s => s.cal), aj = useE(s => s.aj), prs = useE(s => s.prs), esc = useE(s => s.esc), difs = useE(s => s.difs); return programa({ atv, cens, param, maxEq, cal, aj, prs, esc, difs }) }

/* ---------- memória das escolhas: no navegador e, pelo servidor local, num ficheiro do projeto */
export const pacote = (): Pacote => { const s = useE.getState(); return { tipo: 'prairie-escolhas', v: 2, t: s.escT, esc: s.esc, configs: s.configs, difs: s.difs, kelvin: s.kelvin } }
export const usaPacote = (p: Pacote, novo = false) => useE.setState({ esc: p.esc, configs: p.configs, difs: p.difs, kelvin: p.kelvin, ...(novo ? {} : { escT: p.t }) })
let relogio = 0
/** chamar depois de carregaDados: fica com as escolhas mais recentes (disco ou navegador) e grava cada mudança */
export function memoria() {
  const s = useE.getState(), G = D.acab.grupos; if (disco && disco.t >= s.escT) usaPacote(disco); else useE.setState({ esc: limpaEsc(G, s.esc), configs: s.configs.map(c => ({ ...c, esc: limpaEsc(G, c.esc) })) })
  const grava = async (vivo = false) => { clearTimeout(relogio); relogio = 0; if (!temDisco) return; try { const r = await fetch('api/escolhas', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(pacote()), keepalive: vivo }); useMem.setState({ e: r.ok ? 'ok' : 'erro' }) } catch { useMem.setState({ e: 'erro' }) } }
  useMem.setState({ e: temDisco ? 'ok' : 'so' })
  useE.subscribe((n, a) => { if (n.esc === a.esc && n.configs === a.configs && n.difs === a.difs && n.kelvin === a.kelvin || n.escT !== a.escT) return; useE.setState({ escT: Date.now() }); clearTimeout(relogio); relogio = window.setTimeout(grava, 500) })
  addEventListener('pagehide', () => { if (relogio) grava(true) }); if (temDisco && useE.getState().escT > (disco?.t ?? 0)) grava()
}
/** onde ficaram as escolhas: disco, só no navegador, ou falhou */
export const useMem = create<{ e: 'ok' | 'so' | 'erro' }>()(() => ({ e: 'so' }))
