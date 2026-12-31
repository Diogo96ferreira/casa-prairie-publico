/** Terreno: porta de lote.py (plano natural hipotético + plataformas com taludes), volumes, declives e perfis. Cotas relativas ao piso do r/c. */
export interface Pad { n: string; r: number[]; z: number | 'rampa'; tal: number; sul?: number }
export interface Lote { PT: number[]; Z0: number; GX: number; GY: number; LOT: number[][]; PADS: Pad[] }
export interface Alt { dz0: number; gx: number; gy: number; pads: Record<string, number> }
export const ALT0: Alt = { dz0: 0, gx: 0, gy: 0, pads: {} }
export const nat = (L: Lote, A: Alt, ffl: number, x: number, y: number) => L.Z0 + A.dz0 + (L.GX + A.gx / 100) * (x - L.PT[0]) + (L.GY + A.gy / 100) * (y - L.PT[1]) - ffl
export function prop(L: Lote, A: Alt, ffl: number, x: number, y: number) {
  let z = nat(L, A, ffl, x, y)
  for (const p of L.PADS) {
    const [x0, y0, x1, y1] = p.r, d = Math.hypot(Math.max(x0 - x, 0, x - x1), Math.max(y0 - y, 0, y - y1)), cx = Math.min(Math.max(x, x0), x1), dz = A.pads[p.n] ?? 0
    const lv = (p.z === 'rampa' ? nat(L, A, ffl, x1, -13.5) * Math.max(0, Math.min(1, (cx - x0) / (x1 - x0))) ** 1.5 : p.z) + dz
    if (d === 0) z = lv; else { const w = Math.abs(z - lv) * (y > y1 ? p.sul ?? p.tal : p.tal) + .05; if (d < w) { let t = d / w; t = t * t * (3 - 2 * t); z = lv + (z - lv) * t } }
  }
  return z
}
export interface Malha { x0: number; y0: number; s: number; nx: number; ny: number; nat: Float32Array; prop: Float32Array }
export function malha(L: Lote, A: Alt, ffl: number, g: { x0: number; y0: number; s: number; nx: number; ny: number }): Malha {
  const n = new Float32Array(g.nx * g.ny), p = new Float32Array(g.nx * g.ny)
  for (let j = 0, k = 0; j < g.ny; j++) for (let i = 0; i < g.nx; i++, k++) { const x = g.x0 + i * g.s, y = g.y0 + j * g.s; n[k] = nat(L, A, ffl, x, y); p[k] = prop(L, A, ffl, x, y) }
  return { ...g, nat: n, prop: p }
}
/** volumes geométricos dentro do lote (sem empolamento), por célula */
export function volumes(m: Malha, lote = [-14, -16.6, 36, 33.4], caixa?: { r: number[][]; z: number }) {
  let esc = 0, ate = 0, aesc = 0, aate = 0, cx = 0
  for (let j = 0; j < m.ny - 1; j++) for (let i = 0; i < m.nx - 1; i++) {
    const x = m.x0 + (i + .5) * m.s, y = m.y0 + (j + .5) * m.s; if (x < lote[0] || x > lote[2] || y < lote[1] || y > lote[3]) continue
    const k = j * m.nx + i, q = [k, k + 1, k + m.nx, k + m.nx + 1], d = q.reduce((s, a) => s + m.prop[a] - m.nat[a], 0) / 4, a = m.s * m.s
    if (d > 0) { ate += d * a; if (d > .05) aate += a } else { esc -= d * a; if (d < -.05) aesc += a }
    if (caixa?.r.some(r => x > r[0] && x < r[2] && y > r[1] && y < r[3])) cx += Math.max(0, q.reduce((s, b) => s + m.prop[b], 0) / 4 - caixa.z) * a
  }
  return { esc, ate, aesc, aate, caixa: cx }
}
export function amostra(m: Malha, v: Float32Array, x: number, y: number) { const u = Math.max(0, Math.min(m.nx - 1.001, (x - m.x0) / m.s)), w = Math.max(0, Math.min(m.ny - 1.001, (y - m.y0) / m.s)), i = Math.floor(u), j = Math.floor(w), a = u - i, b = w - j, k = j * m.nx + i; return (v[k] * (1 - a) + v[k + 1] * a) * (1 - b) + (v[k + m.nx] * (1 - a) + v[k + m.nx + 1] * a) * b }
export const declive = (m: Malha, v: Float32Array, i: number, j: number) => { const a = Math.max(0, i - 1), b = Math.min(m.nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(m.ny - 1, j + 1); return Math.hypot((v[j * m.nx + b] - v[j * m.nx + a]) / ((b - a) * m.s), (v[d * m.nx + i] - v[c * m.nx + i]) / ((d - c) * m.s)) }
/** isolinhas por quadrados marchantes: devolve pares de pontos */
export function isolinhas(m: Malha, v: Float32Array, niveis: number[]) { const S: { z: number; p: number[] }[] = []; for (const z of niveis) { const p: number[] = []; for (let j = 0; j < m.ny - 1; j++) for (let i = 0; i < m.nx - 1; i++) { const k = j * m.nx + i, c = [v[k], v[k + 1], v[k + m.nx + 1], v[k + m.nx]], P = [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]], X: number[][] = []; for (let e = 0; e < 4; e++) { const a = c[e] - z, b = c[(e + 1) % 4] - z; if (a > 0 !== b > 0) { const t = a / (a - b), A = P[e], B = P[(e + 1) % 4]; X.push([m.x0 + (A[0] + (B[0] - A[0]) * t) * m.s, m.y0 + (A[1] + (B[1] - A[1]) * t) * m.s]) } } for (let q = 0; q + 1 < X.length; q += 2) p.push(...X[q], ...X[q + 1]) } S.push({ z, p }) } return S }
