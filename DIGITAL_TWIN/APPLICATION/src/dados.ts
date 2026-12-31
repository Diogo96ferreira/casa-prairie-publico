import type { Artigo } from './motor/custos.ts'
import { lePacote, type Estilo, type Grupo, type Pacote } from './motor/acabamentos.ts'
import type { Lote } from './motor/terreno.ts'
export interface Elem { id: string; nome: string; ifc: string; disc: string; cat: string; cam: string; mat: string; piso: string; div?: string; dim: number[] | null; vol: number | null; un: string; qty: number; custo: number | null; arts: string[]; act: string; j: [number, number]; fonte: string; est: string; obs?: string; g: [number, number, number, number]; bb: number[] | null }
export interface Sala { piso: string; n: string; r: number[]; t: string; area: number; label: string; fl: string }
export interface Doc { id: string; p: string; n: string; t: string; kb: number; data: string; proj: string; est: string; nota: string; disc: string }
export interface Interf { id: string; tipo: string; a: string; b: string; na: string; nb: string; da: string; db: string; piso: string; div: string; p: number[]; grav: string; rec: string; estA: string; estB: string }
export type { Opcao, Grupo } from './motor/acabamentos.ts'
export interface Dados { E: Elem[]; idx: Map<string, number>; bin: { pos: Float32Array; nor: Int8Array; ind: Uint32Array }; art: Record<string, Artigo>; salas: Sala[]; mat: Record<string, { n: string; cor: string; r: number; m?: number; a?: number }>; cal: [string, string, number, string[]][]; circ: any[]; camadas: Record<string, [number, string, string]>; proj: any & { lote: Lote }; ter: { x0: number; y0: number; s: number; nx: number; ny: number; ffl: number; nat: number[]; prop: number[]; curvas: { z: number; pts: number[][] }[]; estado: string }; interf: Interf[]; docs: Doc[]; valid: any[]; postos: { z: string; nome: string; sala: string | null; p: number[]; a: number[]; eq: string }[]; acab: { estilos?: Estilo[]; grupos: Grupo[]; luz: { k: number; nome: string; cor: number[] }[]; fontes?: string[]; data?: string }; plantas: Record<string, { ficheiro: string; camadas: Record<string, number[]> }> }
export let D: Dados = null as any
/** escolhas gravadas em disco pelo servidor local, e se há onde gravar */
export let disco: Pacote | null = null, temDisco = false
const J = async (n: string) => { const r = await fetch(`dados/${n}.json`); if (!r.ok) throw new Error(`Falta dados/${n}.json (${r.status})`); return r.json() }
export async function carregaDados(prog: (f: number) => void) {
  const N = ['elementos', 'artigos', 'salas', 'materiais_bim', 'calendario', 'circuitos', 'camadas', 'projeto', 'terreno', 'interferencias', 'documentos', 'validacao', 'plantas', 'postos', 'acabamentos']; let k = 0; const passo = <T,>(x: T) => (prog(++k / (N.length + 1)), x)
  const [bin, ...j] = await Promise.all([fetch('dados/bim.bin').then(r => { if (!r.ok) throw new Error('Falta dados/bim.bin'); return r.arrayBuffer() }).then(passo), ...N.map(n => J(n).then(passo))])
  const [nv, ni] = new Uint32Array(bin, 0, 2), E = j[0] as Elem[]
  D = { E, idx: new Map(E.map((e, i) => [e.id, i])), bin: { pos: new Float32Array(bin, 8, nv * 3), nor: new Int8Array(bin, 8 + nv * 12, nv * 4), ind: new Uint32Array(bin, 8 + nv * 16, ni) }, art: j[1], salas: j[2], mat: j[3], cal: j[4], circ: j[5], camadas: j[6], proj: j[7], ter: j[8], interf: j[9], docs: j[10], valid: j[11], plantas: j[12], postos: j[13], acab: j[14] }
  try { const r = await fetch('api/escolhas', { cache: 'no-store' }); if (r.ok) { disco = lePacote(D.acab.grupos, D.acab.luz.map(l => l.k), await r.json()); temDisco = true } } catch { /* sem servidor próprio: fica só no navegador */ }
  return D
}
export const DISC: Record<string, { n: string; cor: string }> = { ARQ: { n: 'Arquitetura', cor: '#b0896a' }, EST: { n: 'Estrutura', cor: '#8a96a3' }, ELE: { n: 'Eletricidade', cor: '#d9a514' }, ITE: { n: 'Dados, segurança e domótica', cor: '#1a9a83' }, AGU: { n: 'Águas', cor: '#2b7de0' }, ESG: { n: 'Esgotos', cor: '#8b5a2b' }, PLU: { n: 'Pluviais', cor: '#3c9a62' }, AVC: { n: 'AVAC e ventilação', cor: '#d8527c' }, FV: { n: 'Fotovoltaico', cor: '#3a4f9e' }, MOB: { n: 'Mobiliário', cor: '#c4ab8a' }, EXT: { n: 'Exteriores', cor: '#7f9a5b' } }
export const PISO: Record<string, string> = { FUN: 'Fundações', RC: 'Rés do chão', P1: 'Piso 1', COB: 'Cobertura', EXT: 'Exterior' }
export const eur = (v: number, d = 0) => (Number.isFinite(v) ? v : 0).toLocaleString('pt-PT', { minimumFractionDigits: d, maximumFractionDigits: d, useGrouping: true }) + ' €'
export const num = (v: number, d = 2) => v.toLocaleString('pt-PT', { minimumFractionDigits: 0, maximumFractionDigits: d })
export const dataPT = (d: Date) => d.toLocaleDateString('pt-PT', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' })
export const piso = (z: number) => z > 2.7 ? 'P1' : 'RC'
