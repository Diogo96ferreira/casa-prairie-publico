import { useMemo } from 'react'
import * as THREE from 'three'
import { Html } from '@react-three/drei'
import { D, num } from '../dados'
import { useE, type Equip } from '../store'
import { amostra } from '../motor/terreno'
import { alca } from './Bim'
import { V3 } from './modelo'
/** catálogo de equipamento: dimensões geométricas típicas, editáveis. Sem capacidades de carga: exigem a tabela do fabricante. */
export const CATALOGO: Record<string, Omit<Equip, 'id' | 'x' | 'y' | 'rot'>> = {
  autogrua: { tipo: 'autogrua', nome: 'Autogrua', raio: 18, alt: 14, larg: 2.6, comp: 9, zona: 3 }, torre: { tipo: 'torre', nome: 'Grua-torre', raio: 26, alt: 18, larg: 4, comp: 4, zona: 2 }, escavadora: { tipo: 'escavadora', nome: 'Escavadora', raio: 9, alt: 3, larg: 2.5, comp: 7, zona: 3 }, bomba: { tipo: 'bomba', nome: 'Autobomba de betão', raio: 24, alt: 12, larg: 2.5, comp: 10, zona: 3 }, camiao: { tipo: 'camiao', nome: 'Camião de entrega', raio: 0, alt: 3.6, larg: 2.55, comp: 11, zona: 2 },
  deposito: { tipo: 'deposito', nome: 'Zona de armazenamento', raio: 0, alt: 1.4, larg: 5, comp: 12, zona: 1 }, contentor: { tipo: 'contentor', nome: 'Contentor de estaleiro', raio: 0, alt: 2.6, larg: 2.44, comp: 6.06, zona: 0 }, andaime: { tipo: 'andaime', nome: 'Andaime de fachada', raio: 0, alt: 6.4, larg: 1, comp: 18.4, zona: 1.5 } }
const chao = (x: number, y: number) => { const M = alca.terreno?.M; return M ? amostra(M, M.prop, x, y) : 0 }
/** análise geométrica: alcance horizontal, altura e obstáculo da casa entre a grua e a peça */
export function alcance(q: Equip) {
  const z0 = chao(q.x, q.y), L = D.E.filter(e => e.bb && (e.cat === 'Aço laminado' || e.cam === 'vigotas do piso 1' || e.cat === 'LSF cobertura' || e.cat === 'LSF paredes')), c = L.map(e => { const b = e.bb!, x = (b[0] + b[3]) / 2, y = (b[1] + b[4]) / 2, d = Math.hypot(x - q.x, y - q.y), h = b[5] - z0; return { e, d, h, ok: d <= q.raio && h + 2.5 <= q.alt } }); const fora = c.filter(x => !x.ok).sort((a, b) => b.d - a.d); return { total: c.length, ok: c.length - fora.length, fora, dmax: Math.max(...c.map(x => x.d)), hmax: Math.max(...c.map(x => x.h)) + 2.5 }
}
/** fases da obra em que o estaleiro existe; a casa pronta serve para confirmar que nada fica por cima da horta ou da piscina */
export type FaseObra = 'estrutura' | 'fachada' | 'pronta'
const ATE: Record<FaseObra, string[] | null> = { estrutura: ['fun', 'esc', 'lsf'], fachada: ['fun', 'esc', 'lsf', 'cob', 'mem', 'cxm', 'eti'], pronta: null }
export const naFase = (act: string, f: FaseObra) => !ATE[f] || ATE[f]!.includes(act)
/** faixa de acesso durante a obra, do portão ao pátio: 4,5 m; o pavimento final fica com 3,5 m */
export const FAIXA = [6, -15.8, 36, -11.3]
export const VEIC = ['autogrua', 'bomba', 'camiao', 'escavadora']
type P2 = [number, number]
/** retângulo ocupado no chão; nas autogruas e autobombas inclui os estabilizadores */
export const pe = (q: Equip): P2[] => { const c = Math.cos(q.rot * Math.PI / 180), s = Math.sin(q.rot * Math.PI / 180), l = q.larg + (q.tipo === 'autogrua' || q.tipo === 'bomba' ? 2.6 : 0); return ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as P2[]).map(([a, b]) => [q.x + a * q.comp / 2 * c - b * l / 2 * s, q.y + a * q.comp / 2 * s + b * l / 2 * c]) }
const ret = (x0: number, y0: number, x1: number, y1: number): P2[] => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
/** eixos separadores entre dois retângulos rodados */
const cruza = (A: P2[], B: P2[], folga = .03) => { for (const P of [A, B]) for (let i = 0; i < 2; i++) { const dx = P[i + 1][0] - P[i][0], dy = P[i + 1][1] - P[i][1], n = Math.hypot(dx, dy) || 1, ex = -dy / n, ey = dx / n, pr = (Q: P2[]) => Q.map(p => p[0] * ex + p[1] * ey), a = pr(A), b = pr(B); if (Math.max(...a) - folga <= Math.min(...b) || Math.max(...b) - folga <= Math.min(...a)) return false } return true }
const obst = new Map<FaseObra, { n: string; r: P2[]; z0: number; z1: number }[]>()
let obstM: unknown = null
function obstaculos(f: FaseObra) {
  const M = alca.terreno?.M; if (!M) return []; if (M !== obstM) { obst.clear(); obstM = M } const g = obst.get(f); if (g) return g
  const L = D.E.filter(e => e.bb && naFase(e.act, f) && (e.piso === 'EXT' || e.cat === 'Pérgola' || e.cat === 'Mobiliário exterior') && ['ARQ', 'EST', 'EXT', 'MOB'].includes(e.disc)).flatMap(e => { const b = e.bb!, r = [b[0], b[1], b[3], b[4]], n = e.nome.replace(/^Muro de suporte MS\d: /, '').replace(/, troço \d+$/, ''); return e.nome === 'Muro da rua' ? [[b[0], b[1], b[3], FAIXA[1]], [b[0], FAIXA[3], b[3], b[4]]].map(q => ({ n, r: ret(q[0], q[1], q[2], q[3]), z0: b[2], z1: b[5] })) : e.nome === 'Portão' ? [] : [{ n, r: ret(r[0], r[1], r[2], r[3]), z0: b[2], z1: b[5] }] })
  /* pavimentos e caminhos rentes ao chão não são obstáculo; plataformas, canteiros, muros e a piscina são */
  const R = L.filter(o => { const zs = o.r.map(p => chao(p[0], p[1])), m = zs.reduce((a, b) => a + b, 0) / 4; return /Piscina tanque|Canteiros|Deck/.test(o.n) || o.z1 - m > .45 }); obst.set(f, R); return R
}
export function choca(q: Equip, f: FaseObra, todos: Equip[]): string[] {
  const R: string[] = [], c = pe(q), z = c.map(p => chao(p[0], p[1])), zb = Math.max(...z)
  if (q.tipo !== 'andaime' && [D.proj.core, D.proj.gar, D.proj.ent].some((r: number[]) => cruza(c, ret(r[0] - .16, r[1] - .16, r[2] + .16, r[3] + .16)))) R.push('sobreposto à casa')
  const N = new Set(obstaculos(f).filter(o => o.z0 < zb + q.alt && cruza(c, o.r)).map(o => o.n.toLowerCase())); if (N.size) R.push('sobreposto a: ' + [...N].slice(0, 3).join(', '))
  const O = todos.filter(o => o.id !== q.id && cruza(c, pe(o))).map(o => o.nome.toLowerCase()); if (O.length) R.push('sobreposto a: ' + O.join(', '))
  if (c.some(p => p[0] < -14 || p[0] > 36 || p[1] < -16.6 || p[1] > 33.4)) R.push('fora do lote')
  if (!VEIC.includes(q.tipo) && cruza(c, ret(FAIXA[0], FAIXA[1], FAIXA[2], FAIXA[3]))) R.push('tapa a faixa de acesso')
  const d = zb - Math.min(...z); if (['autogrua', 'torre', 'bomba', 'contentor', 'deposito'].includes(q.tipo) && d > .35) R.push(`desnível de ${num(d)} m por baixo: exige plataforma`); if (q.tipo === 'camiao' && d / q.comp > .12) R.push(`rampa de ${num(d / q.comp * 100, 0)} %: demasiado inclinada para um camião`)
  return R
}
/** primeiro sítio sem conflitos: camiões e bombas na faixa de acesso, o resto o mais perto possível do pátio */
export function livre(q: Equip, f: FaseObra, todos: Equip[]): Equip {
  const L: Equip[] = []; if (q.tipo === 'camiao' || q.tipo === 'bomba') for (let x = 29; x >= 6; x--) L.push({ ...q, x, y: q.tipo === 'bomba' ? -13.15 : -13.55, rot: 180 }); if (q.tipo === 'andaime') L.push({ ...q, x: 8, y: 9.6, rot: 0 }, { ...q, x: 18.1, y: 4.2, rot: 90, comp: 8.7 }, { ...q, x: -2.1, y: 4.2, rot: 90, comp: 8.7 })
  const G: Equip[] = []; for (let x = -13; x <= 35; x += 1) for (let y = -10; y <= 30; y += 1) for (const rot of [90, 0]) G.push({ ...q, x, y, rot }); G.sort((a, b) => Math.hypot(a.x - 12, a.y + 7) - Math.hypot(b.x - 12, b.y + 7))
  const T = [...L, ...G], so = (e: Equip) => choca(e, f, todos).every(c => c.startsWith('desnível')); return T.find(e => !choca(e, f, todos).length) ?? T.find(so) ?? { ...q, x: 20, y: -13.5, rot: 180 }
}
/** faixa ou área assente no terreno */
const assente = (f: (u: number, v: number) => P2, nu: number, nv: number, h: number) => { const g = new THREE.BufferGeometry(), p: number[] = [], ix: number[] = []; for (let i = 0; i <= nu; i++) for (let j = 0; j <= nv; j++) { const [x, y] = f(i / nu, j / nv), v = V3(x, y, chao(x, y) + h); p.push(v.x, v.y, v.z) } for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) { const a = i * (nv + 1) + j; ix.push(a, a + 1, a + nv + 1, a + 1, a + nv + 2, a + nv + 1) } g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g }
function Peca({ q }: { q: Equip }) {
  const sel = useE(s => s.eqSel === q.id), fase = useE(s => s.logFase), todos = useE(s => s.equip), mau = choca(q, fase, todos).length > 0, cr = Math.cos(q.rot * Math.PI / 180), sr = Math.sin(q.rot * Math.PI / 180), em = (a: number, b: number) => chao(q.x + a * cr - b * sr, q.y + a * sr + b * cr), rola = ['camiao', 'escavadora'].includes(q.tipo), L2 = q.comp / 2 - 1, zf = em(L2, 0), zt = em(-L2, 0), zs = pe(q).map(p => chao(p[0], p[1])), z = rola ? (zf + zt) / 2 : Math.max(...zs), calco = rola ? 0 : z - Math.min(...zs), inc = rola ? Math.atan2(zf - zt, 2 * L2) : 0, lad = rola ? Math.atan2(em(0, q.larg / 2) - em(0, -q.larg / 2), q.larg) : 0, cor = { autogrua: '#e2a92b', torre: '#e2a92b', escavadora: '#d98a2b', bomba: '#c9c9c4', camiao: '#5d7f9e', deposito: '#a98a5e', contentor: '#7f8f8a', andaime: '#9aa3ab' }[q.tipo] ?? '#999', caixa = (p: [number, number, number], d: [number, number, number], c = cor, r?: [number, number, number]) => <mesh position={p} rotation={r} castShadow><boxGeometry args={d} /><meshStandardMaterial color={c} roughness={.65} /></mesh>
  const rodas = (n: number) => Array.from({ length: n }, (_, i) => [-1, 1].map(l => <mesh key={i + '' + l} position={[-q.comp / 2 + 1 + i * (q.comp - 2) / (n - 1), .5, l * (q.larg / 2 - .15)]} rotation={[Math.PI / 2, 0, 0]}><cylinderGeometry args={[.5, .5, .32, 24]} /><meshStandardMaterial color="#26272a" roughness={.9} /></mesh>))
  const M = alca.terreno?.M, anel = useMemo(() => q.raio > 0 ? assente((u, v) => { const a = u * Math.PI * 2, r = q.raio - .12 + v * .12; return [q.x + Math.cos(a) * r, q.y + Math.sin(a) * r] }, 160, 1, .12) : null, [q.raio, q.x, q.y, M]), area = useMemo(() => q.zona > 0 ? assente((u, v) => { const a = (u - .5) * (q.comp + q.zona * 2), b = (v - .5) * (q.larg + q.zona * 2); return [q.x + a * cr - b * sr, q.y + a * sr + b * cr] }, 24, 12, .06) : null, [q.x, q.y, q.rot, q.comp, q.larg, q.zona, M]), incl = Math.acos(Math.min(.97, q.raio / Math.hypot(q.raio, q.alt)))
  return <><group position={V3(q.x, q.y, z)} rotation={[0, -q.rot * Math.PI / 180, 0]}><group rotation={[-lad, 0, inc]}>
    {calco > .06 && caixa([0, -calco / 2, 0], [q.comp, calco, q.larg], '#6d675d')}
    {(q.tipo === 'autogrua' || q.tipo === 'bomba') && <>{rodas(4)}{caixa([0, 1.05, 0], [q.comp, .7, q.larg])}{caixa([q.comp / 2 - .9, 1.9, 0], [1.7, 1.5, q.larg - .1], '#dedcd4')}<group position={[-q.comp / 2 + 2, 1.7, 0]} rotation={[0, 0, incl]}>{caixa([Math.hypot(q.raio, q.alt - 1.7) / 2, 0, 0], [Math.hypot(q.raio, q.alt - 1.7), .42, .42])}</group>{[-1, 1].flatMap(a => [-1, 1].map(b => <mesh key={a + '' + b} position={[a * (q.comp / 2 - 1.6), .1, b * (q.larg / 2 + 1.3)]}><boxGeometry args={[.7, .16, .7]} /><meshStandardMaterial color="#444" /></mesh>))}</>}
    {q.tipo === 'torre' && <>{caixa([0, .5, 0], [4, 1, 4], '#8d8a84')}{caixa([0, q.alt / 2, 0], [1.2, q.alt, 1.2])}{caixa([q.raio / 2 - 3, q.alt + .5, 0], [q.raio + 6, .9, .9])}{caixa([-5, q.alt, 0], [1.6, 1.6, 1.4], '#777')}</>}
    {q.tipo === 'escavadora' && <>{[-1, 1].map(l => <group key={l}>{caixa([0, .45, l * .95], [3.6, .9, .55], '#2b2b2c')}</group>)}{caixa([-.3, 1.6, 0], [2.8, 1.3, 2.3])}{caixa([.6, 2.3, -.6], [1.2, 1.4, .95], '#33383c')}{caixa([2.6, 2.6, .3], [3.6, .4, .4], cor, [0, 0, .5])}{caixa([4.6, 2.2, .3], [2.6, .3, .3], cor, [0, 0, -1.0])}{caixa([5.2, .9, .3], [.9, .8, 1.1], '#4a4640')}</>}
    {q.tipo === 'camiao' && <>{rodas(4)}{caixa([0, 1.05, 0], [q.comp, .3, 2.2], '#33363a')}{caixa([q.comp / 2 - 1, 2.1, 0], [1.9, 2.1, 2.45])}{caixa([-1.1, 1.6, 0], [q.comp - 2.6, .7, 2.5], '#b9b3a6')}</>}
    {q.tipo === 'contentor' && <>{caixa([0, 1.3, 0], [q.comp, q.alt, q.larg])}{caixa([1.4, 1.5, q.larg / 2], [1.1, .9, .06], '#223')}{caixa([-1.4, 1.1, q.larg / 2], [.9, 2, .06], '#ddd')}</>}
    {q.tipo === 'deposito' && <>{[-3, 0, 3].map(i => <group key={i}>{caixa([i * q.comp / 12, .5, -q.larg / 5], [q.comp / 4.5, .9, q.larg / 2.6], '#b99a6a')}{caixa([i * q.comp / 12, .35, q.larg / 4], [q.comp / 4.5, .6, q.larg / 3], '#9ba3a8')}</group>)}</>}
    {q.tipo === 'andaime' && <>{Array.from({ length: Math.round(q.comp / 2.5) + 1 }, (_, i) => [-.5, .5].map(l => <mesh key={i + '' + l} position={[-q.comp / 2 + i * q.comp / Math.round(q.comp / 2.5), q.alt / 2, l]}><cylinderGeometry args={[.025, .025, q.alt, 8]} /><meshStandardMaterial color="#aab1b7" metalness={.7} roughness={.4} /></mesh>))}{[2, 4, 6].filter(h => h < q.alt).map(h => <group key={h}>{caixa([0, h, 0], [q.comp, .05, .9], '#b08d57')}{caixa([0, h + 1, .5], [q.comp, .04, .04])}</group>)}</>}
    </group><Html position={[0, Math.min(q.alt, 5) + 1, 0]} center zIndexRange={[5, 0]} style={{ pointerEvents: 'none' }}><span className={'etiq' + (sel ? ' forte' : '')}>{q.nome}{mau && ' · rever'}</span></Html></group>
    {anel && <mesh geometry={anel}><meshBasicMaterial color="#e2a92b" transparent opacity={.9} side={2} depthWrite={false} /></mesh>}
    {area && <mesh geometry={area}><meshBasicMaterial color={mau ? '#d8412f' : '#e2a92b'} transparent opacity={mau ? .5 : sel ? .34 : .2} side={2} depthWrite={false} polygonOffset polygonOffsetFactor={-2} /></mesh>}</>
}
export function Logistica() {
  const M = alca.terreno?.M, faixa = useMemo(() => assente((u, v) => [FAIXA[0] + u * (FAIXA[2] - FAIXA[0]), FAIXA[1] + .15 + v * (FAIXA[3] - FAIXA[1] - .15)], 60, 4, .05), [M])
  const E = useE(s => s.equip), via = useMemo(() => { const g = new THREE.BufferGeometry(), v: THREE.Vector3[] = []; for (let i = 0; i <= 60; i++) { const x = 38 - i / 60 * 37; v.push(new THREE.Vector3(x, chao(x, -13.5) + .35, -13.5)) } return g.setFromPoints(v) }, [])
  return <group><mesh geometry={faixa}><meshBasicMaterial color="#2f9be0" transparent opacity={.22} side={2} depthWrite={false} /></mesh><lineSegments geometry={via} renderOrder={9}><lineBasicMaterial color="#2f9be0" depthTest={false} /></lineSegments><Html position={V3(30, -13.5, chao(30, -13.5) + 1.2)} center style={{ pointerEvents: 'none' }}><span className="etiq">Acesso de obra · 4,5 m</span></Html>{E.map(q => <Peca key={q.id} q={q} />)}</group>
}
