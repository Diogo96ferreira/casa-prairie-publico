/** Motor CPM: FS, SS, FF, SF com avanço/atraso, folgas, calendário de obra, nivelamento de equipas e cenários de atraso. Unidade: dia útil. */
export type Tipo = 'FS' | 'SS' | 'FF' | 'SF'
export interface Dep { de: string; tipo: Tipo; lag: number }
export interface Ativ { id: string; nome: string; dur: number; deps: Dep[]; eq: number; minInicio?: number }
export interface No { id: string; es: number; ef: number; ls: number; lf: number; ft: number; fl: number; critica: boolean }
export interface Plano { nos: Record<string, No>; fim: number; ordem: string[]; critico: string[] }

export function ordena(A: Ativ[]): string[] {
  const m = new Map(A.map(a => [a.id, a])), est = new Map<string, number>(), out: string[] = []
  const v = (id: string, pilha: string[]) => {
    if (est.get(id) === 2) return
    if (est.get(id) === 1) throw new Error('Dependência circular: ' + [...pilha, id].join(' → '))
    est.set(id, 1)
    for (const d of m.get(id)?.deps ?? []) if (m.has(d.de)) v(d.de, [...pilha, id])
    est.set(id, 2); out.push(id)
  }
  A.forEach(a => v(a.id, [])); return out
}
/** limite inferior do início de b imposto por uma dependência */
const arranque = (d: Dep, p: { es: number; ef: number }, dur: number) => d.tipo === 'FS' ? p.ef + d.lag : d.tipo === 'SS' ? p.es + d.lag : d.tipo === 'FF' ? p.ef + d.lag - dur : p.es + d.lag - dur

export function cpm(A: Ativ[], inicios?: Record<string, number>): Plano {
  const m = new Map(A.map(a => [a.id, a])), ordem = ordena(A), n: Record<string, No> = {}
  for (const id of ordem) {
    const a = m.get(id)!; let es = Math.max(0, a.minInicio ?? 0, inicios?.[id] ?? 0)
    for (const d of a.deps) if (n[d.de]) es = Math.max(es, arranque(d, n[d.de], a.dur))
    n[id] = { id, es, ef: es + a.dur, ls: 0, lf: 0, ft: 0, fl: 0, critica: false }
  }
  const fim = Math.max(0, ...Object.values(n).map(x => x.ef))
  const suc = new Map<string, { id: string; d: Dep }[]>()
  for (const a of A) for (const d of a.deps) if (m.has(d.de)) suc.set(d.de, [...(suc.get(d.de) ?? []), { id: a.id, d }])
  for (const id of [...ordem].reverse()) {
    const a = m.get(id)!, x = n[id]; let lf = fim, livre = fim - x.ef
    for (const { id: s, d } of suc.get(id) ?? []) {
      const y = n[s], ds = m.get(s)!.dur
      lf = Math.min(lf, d.tipo === 'FS' ? y.ls - d.lag : d.tipo === 'SS' ? y.ls - d.lag + a.dur : d.tipo === 'FF' ? y.lf - d.lag : y.lf - d.lag + a.dur)
      livre = Math.min(livre, y.es - arranque(d, x, ds))
    }
    x.lf = lf; x.ls = lf - a.dur; x.ft = x.ls - x.es; x.fl = Math.max(0, Math.min(livre, x.ft)); x.critica = x.ft < 1e-6 && a.dur > 0
  }
  return { nos: n, fim, ordem, critico: ordem.filter(i => n[i].critica) }
}
/** Nivelamento em série: respeita precedências e um máximo de trabalhadores em simultâneo (prioridade: menor início tardio). */
export function nivela(A: Ativ[], max: number): Plano {
  const base = cpm(A), m = new Map(A.map(a => [a.id, a])), uso: number[] = [], ini: Record<string, number> = {}, fila = new Set(A.map(a => a.id))
  while (fila.size) {
    const id = [...fila].filter(i => m.get(i)!.deps.every(d => !fila.has(d.de))).sort((a, b) => base.nos[a].ls - base.nos[b].ls || base.nos[a].es - base.nos[b].es)[0]
    const a = m.get(id)!; let t = Math.max(0, a.minInicio ?? 0)
    for (const d of a.deps) if (d.de in ini) t = Math.max(t, arranque(d, { es: ini[d.de], ef: ini[d.de] + m.get(d.de)!.dur }, a.dur))
    t = Math.ceil(t - 1e-9)
    const k = Math.min(a.eq, max); for (let ok = false; !ok;) { ok = true; for (let q = t; q < t + a.dur; q++) if ((uso[q] ?? 0) + k > max) { t = q + 1; ok = false; break } }
    for (let q = t; q < t + a.dur; q++) uso[q] = (uso[q] ?? 0) + k
    ini[id] = t; fila.delete(id)
  }
  return cpm(A, ini)
}
export const carga = (A: Ativ[], p: Plano) => { const u = Array(Math.ceil(p.fim)).fill(0); for (const a of A) for (let q = Math.floor(p.nos[a.id].es); q < p.nos[a.id].ef; q++) u[q] += a.eq; return u as number[] }

/* ------------------------------------------------ calendário */
export interface Calendario { inicio: string; feriados: boolean; agosto: boolean; sabados: boolean }
const iso = (d: Date) => d.toISOString().slice(0, 10)
export function pascoa(a: number) { const g = a % 19, c = Math.floor(a / 100), h = (c - Math.floor(c / 4) - Math.floor((8 * c + 13) / 25) + 19 * g + 15) % 30, i = h - Math.floor(h / 28) * (1 - Math.floor(29 / (h + 1)) * Math.floor((21 - g) / 11)), j = (a + Math.floor(a / 4) + i + 2 - c + Math.floor(c / 4)) % 7, l = i - j, mes = 3 + Math.floor((l + 40) / 44); return new Date(Date.UTC(a, mes - 1, l + 28 - 31 * Math.floor(mes / 4))) }
export function feriados(a: number) { const p = pascoa(a), o = (n: number) => iso(new Date(+p + n * 864e5)); return new Set([`${a}-01-01`, o(-2), o(0), `${a}-04-25`, `${a}-05-01`, o(60), `${a}-06-10`, `${a}-07-04`, `${a}-08-15`, `${a}-10-05`, `${a}-11-01`, `${a}-12-01`, `${a}-12-08`, `${a}-12-25`]) }
/** datas dos dias úteis 0..n (4 de julho: feriado municipal de Coimbra) */
export function diasUteis(c: Calendario, n: number): Date[] {
  const out: Date[] = [], F = new Map<number, Set<string>>(); let d = new Date(c.inicio + 'T00:00:00Z'); if (isNaN(+d)) d = new Date('2027-03-01T00:00:00Z')
  while (out.length <= n && out.length < 20000) { const a = d.getUTCFullYear(), s = d.getUTCDay(); if (!F.has(a)) F.set(a, feriados(a)); if (s !== 0 && (c.sabados || s !== 6) && !(c.feriados && F.get(a)!.has(iso(d))) && !(c.agosto && d.getUTCMonth() === 7 && d.getUTCDate() >= 9 && d.getUTCDate() <= 22)) out.push(new Date(d)); d = new Date(+d + 864e5) }
  return out
}
/* ------------------------------------------------ cenários */
export interface Efeito { act: string; somar?: number; fator?: number }
export interface Cenario { id: string; nome: string; nota: string; efeitos: Efeito[]; custo?: number }
export function aplica(A: Ativ[], C: Cenario[]): Ativ[] {
  return A.map(a => { let dur = a.dur; for (const c of C) for (const e of c.efeitos) if (e.act === a.id || e.act === '*') dur = dur * (e.fator ?? 1) + (e.somar ?? 0); return { ...a, dur: Math.max(0, Math.round(dur * 10) / 10) } })
}
