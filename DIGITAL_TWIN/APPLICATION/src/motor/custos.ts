/** Custos: mapa de quantidades com ajustes do utilizador, repartição por natureza, fluxo de caixa e curva S. */
import type { Plano } from './cpm.ts'
export type Origem = 'referencia' | 'orcamento' | 'utilizador' | 'falta' | 'estimativa'
export interface Artigo { cap: number | string; capn: string; des: string; un: string; qty: number; pu: number; tot: number; org: string; act: string; n_el: number; qty_modelo: number | null }
export interface Ajuste { qty?: number; pu?: number; desp?: number; origem?: Origem; mat?: number; mo?: number; eq?: number; sub?: number; real?: number }
export interface Pressup { iva: number; imprevistos: number; mat: number; mo: number; eq: number; sub: number; fatorPreco: number; fase2: boolean; fixoSemana: number; acab?: boolean }
export interface Linha { cod: string; a: Artigo; qty: number; pu: number; desp: number; tot: number; mat: number; mo: number; eq: number; sub: number; origem: Origem; dif: number; real: number | null }
export const PRESSUP: Pressup = { iva: .23, imprevistos: 0, mat: 55, mo: 33, eq: 5, sub: 7, fatorPreco: 1, fase2: false, fixoSemana: 109, acab: true }
export function linhas(A: Record<string, Artigo>, J: Record<string, Ajuste>, P: Pressup): Linha[] {
  return Object.entries(A).filter(([, a]) => P.fase2 || a.cap !== 'F2').map(([cod, a]) => {
    const j = J[cod] ?? {}, qty = j.qty ?? a.qty, pu = (j.pu ?? a.pu) * (j.pu === undefined ? P.fatorPreco : 1), desp = j.desp ?? 0
    const tot = j.qty === undefined && j.pu === undefined && !desp ? a.tot * P.fatorPreco : qty * pu * (1 + desp / 100)
    const r = [j.mat ?? P.mat, j.mo ?? P.mo, j.eq ?? P.eq, j.sub ?? P.sub], s = r.reduce((x, y) => x + y, 0) || 1
    return { cod, a, qty, pu, desp, tot, mat: tot * r[0] / s, mo: tot * r[1] / s, eq: tot * r[2] / s, sub: tot * r[3] / s, origem: j.origem ?? (a.org === 'estimativa' || a.org === 'utilizador' ? a.org : j.pu !== undefined || j.qty !== undefined ? 'utilizador' : a.pu > 0 ? 'referencia' : 'falta'), dif: tot - a.tot, real: j.real ?? null }
  })
}
export const soma = <T,>(L: T[], f: (x: T) => number) => L.reduce((s, x) => s + f(x), 0)
export function agrupa(L: Linha[], f: (l: Linha) => string) { const m = new Map<string, number>(); for (const l of L) m.set(f(l), (m.get(f(l)) ?? 0) + l.tot); return [...m].map(([k, v]) => ({ k, v })) }
/** custo acumulado no fim de cada dia útil: cada atividade consome o seu custo de forma linear na duração */
export function curva(L: Linha[], P: Plano, extra = 0): number[] {
  const porAct = new Map<string, number>(); for (const l of L) porAct.set(l.a.act, (porAct.get(l.a.act) ?? 0) + l.tot)
  const n = Math.ceil(P.fim), d = Array(n + 1).fill(0) as number[]
  for (const [id, v] of porAct) { const x = P.nos[id]; if (!x) { d[n] += v; continue } const dur = Math.max(x.ef - x.es, 1e-6); for (let q = Math.floor(x.es); q < Math.ceil(x.ef); q++) d[Math.min(n, q + 1)] += v * (Math.min(x.ef, q + 1) - Math.max(x.es, q)) / dur }
  let s = 0; return d.map((v, i) => (s += v + (i ? extra / n : 0)))
}
/** fração executada de uma atividade no dia t */
export const fracao = (P: Plano, id: string, t: number) => { const x = P.nos[id]; return !x ? 0 : x.ef <= x.es ? +(t >= x.es) : Math.max(0, Math.min(1, (t - x.es) / (x.ef - x.es))) }
