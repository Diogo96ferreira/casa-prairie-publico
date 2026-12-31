/** Escolhas de acabamentos: quem manda em cada divisão, quanto muda no preço e o que se grava. Sem dependências do ecrã, para se poder testar. */
import type { Artigo } from './custos.ts'
export interface Opcao { id: string; nome: string; am: string; im?: string; cat?: string; cor?: number[]; tex?: string; s?: number; veio?: number; liso?: number; n?: number; rough?: number; metal?: number; dif?: number }
export interface Grupo { id: string; grupo: string; nome: string; alvo: string[]; art: string | null; un?: string; qtd?: number; nota?: string; vista: number[]; porDiv?: number; areas?: Record<string, number>; exceto?: string[]; so?: string[]; roda?: number | string[]; mob?: number; ops: Opcao[] }
/** chave: 'grupo' para a casa toda, 'grupo@divisão' para uma só divisão */
export type Escolhas = Record<string, string>
export interface LinhaAc { g: Grupo; o: Opcao; onde: string | null; muda: boolean; area: number | null; un: string; dif: number; estimada: boolean; tot: number; chave: string }
export const raiz = (z: string) => ({ garr: 'gar', janr: 'jan', entrada: 'hall' } as Record<string, string>)[z] ?? z
export const zonasDe = (g: Grupo) => { const m: Record<string, number> = {}; for (const [z, a] of Object.entries(g.areas ?? {})) if (z !== 'fora') m[raiz(z)] = (m[raiz(z)] ?? 0) + a; return m }
export const quantidade = (g: Grupo, A: Record<string, Artigo>) => g.un === 'vg' ? 1 : g.qtd ?? (g.art ? A[g.art]?.qty ?? null : null)
const op = (g: Grupo, id?: string) => g.ops.find(o => o.id === id) ?? g.ops[0]
/** opção a mostrar num material de uma zona: undefined = o grupo não manda aqui; null = projeto */
export function opcaoNaZona(g: Grupo, alvo: string, esc: Escolhas, z: string): Opcao | null | undefined {
  const za = alvo.split('@')[1]; if (za && za !== z || g.exceto?.includes(z) || g.so && !g.so.includes(z)) return undefined
  const o = op(g, (g.porDiv ? esc[g.id + '@' + raiz(z)] : undefined) ?? esc[g.id]); return o.id === 'p' ? null : o
}
export function escolhidas(G: Grupo[], A: Record<string, Artigo>, esc: Escolhas, difs: Record<string, number>): LinhaAc[] {
  return G.flatMap(g => {
    const q = quantidade(g, A), Z = zonasDe(g), T = Object.values(Z).reduce((s, x) => s + x, 0), un = g.un ?? (g.art ? A[g.art]?.un : '') ?? ''
    const faz = (id: string | undefined, onde: string | null, area: number | null): LinhaAc => { const o = op(g, id), k = g.id + '.' + o.id, muda = o.id !== 'p', dif = muda ? difs[k] ?? o.dif ?? 0 : 0; return { g, o, onde, muda, area, un, dif, estimada: muda && difs[k] === undefined, tot: dif * (area ?? 0), chave: g.id + (onde ? '@' + onde : '') } }
    const D = g.porDiv ? Object.keys(Z).filter(z => esc[g.id + '@' + z] !== undefined) : []; const usada = D.reduce((s, z) => s + Z[z], 0), p = (a: number) => q === null ? null : T ? q * a / T : q
    return [faz(esc[g.id], null, D.length ? p(T - usada) : q), ...D.map(z => faz(esc[g.id + '@' + z], z, p(Z[z])))]
  })
}
/** artigos sintéticos para o orçamento: só o que muda na obra (o mobiliário fica de fora) */
export function artigosAcab(G: Grupo[], A: Record<string, Artigo>, esc: Escolhas, difs: Record<string, number>, sala: (z: string) => string = z => z): Record<string, Artigo> {
  const R: Record<string, Artigo> = {}
  for (const x of escolhidas(G, A, esc, difs)) if (x.muda && !x.g.mob && x.area) R['A.' + x.chave] = { cap: 'A', capn: 'Acabamentos escolhidos', des: `${x.g.nome}${x.onde ? ' (' + sala(x.onde) + ')' : ''}: ${x.o.nome}. Diferença para o projeto`, un: x.un, qty: Math.round(x.area * 100) / 100, pu: x.dif, tot: x.tot, org: x.estimada ? 'estimativa' : 'utilizador', act: (x.g.art && A[x.g.art]?.act) || (['Fachada', 'Exterior'].includes(x.g.grupo) ? 'ext' : 'aca'), n_el: 0, qty_modelo: null }
  return R
}
export interface Estilo { id: string; nome: string; nota: string; esc: Escolhas }
/** aplica um estilo: manda nos grupos que define, em todas as divisões; o resto (fachada, exterior) fica como está */
export function comEstilo(e: Estilo, esc: Escolhas): Escolhas { const R: Escolhas = {}; for (const [k, v] of Object.entries(esc)) if (!(k.split('@')[0] in e.esc)) R[k] = v; for (const [k, v] of Object.entries(e.esc)) if (v !== 'p') R[k] = v; return R }
export const mesmas = (a: Escolhas, b: Escolhas) => { const K = Object.keys(a); return K.length === Object.keys(b).length && K.every(k => a[k] === b[k]) }
/** ids do catálogo anterior -> novo, para não perder escolhas já feitas */
const MIG: Record<string, Record<string, Escolhas>> = {
  reboco: { branco: { reboco: 'r_branco' }, cinza: { reboco: 'r_cinza' }, terra: { reboco: 'r_terra' } }, forro_ext: { escuro: { madeira_ext: 'escuro' }, cinza: { madeira_ext: 'cinza' } }, caixilho: { cinza: { caixilho: 'antracite' } },
  ceramico: { trav: { ceramico: 'pl_trav_prata' }, betao: { ceramico: 'mc_cinza' } }, parede: { areia: { parede: 't_areia' }, salva: { parede: 't_salva' }, barro: { parede: 't_barro' }, cinza: { parede: 't_cinza' } },
  carp: { claro: { frentes: 'carvalho_branco', lambril: 'carvalho_branco', portas: 'carvalho_branco' }, verde: { frentes: 'l_verde', lambril: 'l_verde', portas: 'l_verde' }, creme: { frentes: 'l_creme', lambril: 'l_creme', portas: 'l_creme' } },
  bancada: { betao: { bancada: 'mc_cinza' }, preto: { bancada: 'granito_preto' }, branco: { bancada: 'quartzo_branco' } }, tapete: { barro: { tapete: 'la_barro' } }, deck: { laje: { deck: 'pl_moleanos' } }, lajeta: { betao: { lajeta: 'mc_cinza' } } }
export const migra = (e: Escolhas = {}): Escolhas => Object.assign({}, ...Object.entries(e).map(([g, o]) => MIG[g]?.[o] ?? { [g]: o }))
/** só passa o que existe no catálogo: um ficheiro alheio ou antigo nunca estraga a casa */
export function limpaEsc(G: Grupo[], e: unknown): Escolhas { const R: Escolhas = {}; if (e && typeof e === 'object') for (const [k, v] of Object.entries(e)) { const [id, z] = k.split('@'), g = G.find(x => x.id === id); if (g && g.ops.some(o => o.id === v) && (z ? g.porDiv && zonasDe(g)[z] !== undefined : v !== 'p')) R[k] = v as string } return R }
/** antes de 30/12/2026 os frisos seguiam o lambrim: escolhas antigas ficam com a mesma madeira, ou com a do rodapé se o lambrim não for de madeira */
const comFrisos = (G: Grupo[], e: Escolhas): Escolhas => { const g = G.find(x => x.id === 'frisos'), v = [e.lambril, e.rodape].find(q => q && g?.ops.some(o => o.id === q)); return e.frisos || !v ? e : { ...e, frisos: v } }
export interface Pacote { tipo: 'prairie-escolhas'; v?: number; t: number; esc: Escolhas; configs: { id: string; nome: string; esc: Escolhas }[]; difs: Record<string, number>; kelvin: number }
export function lePacote(G: Grupo[], K: number[], x: any): Pacote | null {
  if (!x || typeof x !== 'object' || x.tipo !== 'prairie-escolhas') return null; const chaves = new Set(G.flatMap(g => g.ops.map(o => g.id + '.' + o.id)))
  const le = (e: unknown) => x.v >= 2 ? limpaEsc(G, e) : comFrisos(G, limpaEsc(G, e))
  return { tipo: 'prairie-escolhas', v: 2, t: Number.isFinite(x.t) ? x.t : 0, esc: le(x.esc), configs: (Array.isArray(x.configs) ? x.configs : []).filter((c: any) => c && typeof c.nome === 'string').slice(0, 200).map((c: any, i: number) => ({ id: String(c.id ?? 'c' + i), nome: c.nome.slice(0, 120), esc: le(c.esc) })), difs: Object.fromEntries(Object.entries(x.difs ?? {}).filter(([k, v]) => chaves.has(k) && Number.isFinite(v))) as Record<string, number>, kelvin: K.includes(x.kelvin) ? x.kelvin : 3000 }
}
