/* bim.bin já vem em eixos three.js (x, z, y); as caixas bb estão em eixos de planta (x, y, z). */
/** Modelo BIM em GPU: um BatchedMesh por material (cor, visibilidade e posição por elemento) e um "fantasma" translúcido. Genérico: só depende dos dados. */
import * as THREE from 'three'
import { D, DISC, type Elem } from '../dados'
import { amostra, malha, declive, isolinhas, ALT0, type Malha, type Alt } from '../motor/terreno'
export const V3 = (x: number, y: number, z: number) => new THREE.Vector3(x, z, y)
export const planos = { h: new THREE.Plane(new THREE.Vector3(0, -1, 0), 100), x: new THREE.Plane(new THREE.Vector3(-1, 0, 0), 100), y: new THREE.Plane(new THREE.Vector3(0, 0, -1), 100) }
const PL = Object.values(planos)
/** as faces interiores de um sólido cortado são pintadas lisas: dá a leitura de "poché" das secções */
const poche = (m: THREE.Material) => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\n if (!gl_FrontFacing && corte > .5) gl_FragColor = vec4(mix(vec3(.05,.045,.04), diffuseColor.rgb, .35), 1.);').replace('void main() {', 'uniform float corte; void main() {'); s.uniforms.corte = uCorte }; return m }
export const uCorte = { value: 0 }
export class Modelo {
  g = new THREE.Group(); lotes: { m: THREE.BatchedMesh; e: number[] }[] = []; onde: { l: number; i: number }[] = []; fant!: THREE.BatchedMesh; fi: number[] = []; matFant: THREE.MeshBasicMaterial; arestas: THREE.LineSegments; cor0: THREE.Color[] = []; desl: THREE.Vector3[] = []; est: Uint8Array; centro: THREE.Vector3[] = []
  constructor() {
    const { E, bin, mat } = D, porMat = new Map<string, number[]>(); this.est = new Uint8Array(E.length).fill(1)
    E.forEach((e, i) => { if (e.g[3]) { const l = porMat.get(e.mat) ?? []; l.push(i); porMat.set(e.mat, l) } this.cor0.push(new THREE.Color(mat[e.mat]?.cor ?? '#bbb')); this.centro.push(e.bb ? V3((e.bb[0] + e.bb[3]) / 2, (e.bb[1] + e.bb[4]) / 2, (e.bb[2] + e.bb[5]) / 2) : new THREE.Vector3()) })
    const vira = this.sentido(), geo = (e: Elem) => { const [v0, vn, i0, n] = e.g, p = new Float32Array(vn * 3), q = new Int8Array(vn * 3), x = new Uint32Array(n); for (let k = 0; k < vn; k++) { const a = (v0 + k) * 3, b = (v0 + k) * 4; p[k * 3] = bin.pos[a]; p[k * 3 + 1] = bin.pos[a + 1]; p[k * 3 + 2] = bin.pos[a + 2]; q[k * 3] = bin.nor[b]; q[k * 3 + 1] = bin.nor[b + 1]; q[k * 3 + 2] = bin.nor[b + 2] } for (let k = 0; k < n; k += 3) { x[k] = bin.ind[i0 + k]; x[k + 1] = bin.ind[i0 + k + (vira ? 2 : 1)]; x[k + 2] = bin.ind[i0 + k + (vira ? 1 : 2)] } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('normal', new THREE.BufferAttribute(q, 3, true)); g.setIndex(new THREE.BufferAttribute(x, 1)); return g }
    const nv = E.reduce((s, e) => s + e.g[1], 0), ni = E.reduce((s, e) => s + e.g[3], 0); this.matFant = new THREE.MeshBasicMaterial({ transparent: true, opacity: .055, depthWrite: false, side: 2, clippingPlanes: PL }); this.fant = new THREE.BatchedMesh(E.length, nv, ni, this.matFant); this.fant.renderOrder = 5; this.fant.sortObjects = false; this.onde = E.map(() => ({ l: -1, i: -1 })); this.fi = E.map(() => -1); const id = new THREE.Matrix4()
    for (const [k, L] of porMat) {
      const c = mat[k] ?? { r: .8, cor: '#bbb' }, vid = (c.a ?? 1) < 1, m = poche(new THREE.MeshStandardMaterial({ roughness: c.r, metalness: c.m ?? 0, side: 2, transparent: vid, opacity: c.a ?? 1, depthWrite: !vid, clippingPlanes: PL, envMapIntensity: .8 }))
      const b = new THREE.BatchedMesh(L.length, L.reduce((s, i) => s + E[i].g[1], 0), L.reduce((s, i) => s + E[i].g[3], 0), m); b.castShadow = !vid; b.receiveShadow = true; b.sortObjects = vid; if (vid) b.renderOrder = 3
      for (const i of L) { const g = geo(E[i]), a = b.addInstance(b.addGeometry(g)), f = this.fant.addInstance(this.fant.addGeometry(g)); b.setMatrixAt(a, id); b.setColorAt(a, this.cor0[i]); this.fant.setMatrixAt(f, id); this.fant.setVisibleAt(f, false); this.fant.setColorAt(f, this.cor0[i]); this.onde[i] = { l: this.lotes.length, i: a }; this.fi[i] = f; g.dispose() }
      this.lotes.push({ m: b, e: L }); this.g.add(b)
    }
    this.g.add(this.fant); this.arestas = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: '#ff8a4c', depthTest: false, transparent: true, opacity: .95 })); this.arestas.renderOrder = 20; this.arestas.visible = false; this.g.add(this.arestas)
    const cx = 8, cy = 4.2; const ORD: Record<string, number> = { 'acabamento interior': -1.6, 'caixa técnica': -1.1, 'barreira de vapor': -.7, isolamento: -.3, 'paredes RC': 0, 'paredes P1': 0, contraventamento: .5, 'isolamento exterior': 1, 'acabamento exterior': 1.6 }
    this.desl = E.map((e, i) => { const c = this.centro[i], z = { FUN: -3.2, RC: 0, P1: 4.2, COB: 9.5, EXT: 0 }[e.piso] ?? 0, d = V3(0, 0, z + (e.cat === 'Tetos' ? 1 : e.cam === 'revestimento de piso' ? .9 : e.cam === 'betonilha' ? .5 : e.cat.startsWith('LSF cobertura') ? -2 : e.cam === 'chapa agrafada' ? 1.5 : 0)); if (e.cat === 'Paredes exteriores' && e.bb) { const o = (ORD[e.cam] ?? 0) * 1.1, lx = e.bb[3] - e.bb[0], ly = e.bb[4] - e.bb[1]; if (lx > ly) d.z += Math.sign(c.z - cy) * (o + 1.8); else d.x += Math.sign(c.x - cx) * (o + 1.8) } if (e.piso === 'EXT') d.set((c.x - cx) * .25, 0, (c.z - cy) * .25); return d })
  }
  sentido() { const { E, bin } = D; let s = 0; for (let q = 0; q < E.length; q += 25) { const e = E[q]; for (let k = 0; k < Math.min(e.g[3], 60); k += 3) { const t = [0, 1, 2].map(j => e.g[0] + bin.ind[e.g[2] + k + j]), P = t.map(a => new THREE.Vector3(bin.pos[a * 3], bin.pos[a * 3 + 1], bin.pos[a * 3 + 2])), n = P[1].clone().sub(P[0]).cross(P[2].clone().sub(P[0])); s += Math.sign(n.dot(new THREE.Vector3(bin.nor[t[0] * 4], bin.nor[t[0] * 4 + 1], bin.nor[t[0] * 4 + 2]))) } } return s < 0 }
  /** estado: 0 oculto, 1 sólido, 2 fantasma */
  aplica(f: (e: Elem, i: number) => { s: number; c?: THREE.Color | null }) {
    D.E.forEach((e, i) => { const o = this.onde[i]; if (o.l < 0) return; const r = f(e, i), b = this.lotes[o.l].m; if (this.est[i] !== r.s) { b.setVisibleAt(o.i, r.s === 1); this.fant.setVisibleAt(this.fi[i], r.s === 2); this.est[i] = r.s } b.setColorAt(o.i, r.c ?? this.cor0[i]) })
    this.fant.visible = this.est.includes(2)
  }
  explode(k: number) { const m = new THREE.Matrix4(); D.E.forEach((_, i) => { const o = this.onde[i]; if (o.l < 0) return; const d = this.desl[i]; m.makeTranslation(d.x * k, d.y * k, d.z * k); this.lotes[o.l].m.setMatrixAt(o.i, m); this.fant.setMatrixAt(this.fi[i], m) }); for (const l of [...this.lotes.map(l => l.m), this.fant]) { l.boundingSphere = null; l.boundingBox = null } }
  arame(v: boolean) { this.lotes.forEach(l => { (l.m.material as THREE.MeshStandardMaterial).wireframe = v }) }
  sombras(v: boolean) { this.lotes.forEach(l => { l.m.castShadow = v && !(l.m.material as THREE.Material).transparent }) }
  seleciona(i: number | null, k = 0) {
    this.arestas.visible = false; if (i === null || !D.E[i]?.g[3]) return
    const e = D.E[i], g = new THREE.BufferGeometry(), p = new Float32Array(e.g[1] * 3), d = this.desl[i]; for (let q = 0; q < e.g[1]; q++) { const a = (e.g[0] + q) * 3; p[q * 3] = D.bin.pos[a] + d.x * k; p[q * 3 + 1] = D.bin.pos[a + 1] + d.y * k; p[q * 3 + 2] = D.bin.pos[a + 2] + d.z * k } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setIndex(new THREE.BufferAttribute(D.bin.ind.slice(e.g[2], e.g[2] + e.g[3]), 1)); this.arestas.geometry.dispose(); this.arestas.geometry = new THREE.EdgesGeometry(g, 25); g.dispose(); this.arestas.visible = true
  }
  raio(rc: THREE.Raycaster) { let m: { i: number; p: THREE.Vector3; n: THREE.Vector3 } | null = null, dm = 1e9; for (const l of this.lotes) for (const h of rc.intersectObject(l.m, false)) { const i = l.e[h.batchId!]; if (h.distance >= dm || this.est[i] !== 1 || PL.some(q => q.distanceToPoint(h.point) < 0)) continue; dm = h.distance; m = { i, p: h.point.clone(), n: h.face!.normal.clone() } } return m }
}
/** terreno com quatro leituras (proposto, natural, escavação/aterro, declive) e fase de obra */
export class Terreno {
  g = new THREE.Group(); m!: THREE.Mesh; geo!: THREE.PlaneGeometry; M!: Malha; linhas: THREE.LineSegments; base: Float32Array; fino: { nx: number; ny: number; s: number }
  constructor() {
    const t = D.ter; this.fino = { nx: t.nx * 2 - 1, ny: t.ny * 2 - 1, s: t.s / 2 }; this.geo = new THREE.PlaneGeometry(1, 1, this.fino.nx - 1, this.fino.ny - 1); this.geo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(this.fino.nx * this.fino.ny * 3), 3)); this.base = new Float32Array(this.fino.nx * this.fino.ny).fill(9)
    this.m = new THREE.Mesh(this.geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, side: 2, clippingPlanes: PL })); this.m.receiveShadow = true; this.m.frustumCulled = false; this.g.add(this.m); this.linhas = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: '#2a2620', transparent: true, opacity: .38, clippingPlanes: PL })); this.g.add(this.linhas)
    const L = D.proj.lote.LOT.map((p: number[]) => p); this.lim = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineDashedMaterial({ color: '#c4532f', dashSize: .9, gapSize: .45 })); this.g.add(this.lim); this.L = [...L, L[0]]
    // caixas ocupadas por pavimentos e fundações: o terreno passa por baixo
    for (const e of D.E) { if (!e.bb || !(e.cat === 'Fundações' && e.cam === 'sob a laje' || e.cat === 'Exteriores' && e.cam === 'pavimentos' || e.cam === 'piscina' || e.cat === 'Fundações' && e.cam === 'laje')) continue; if (e.bb[3] - e.bb[0] > 60) continue; for (let j = 0, k = 0; j < this.fino.ny; j++) for (let i = 0; i < this.fino.nx; i++, k++) { const x = t.x0 + i * this.fino.s, y = t.y0 + j * this.fino.s; if (x > e.bb[0] && x < e.bb[3] && y > e.bb[1] && y < e.bb[4] && !/acesso/i.test(e.nome)) this.base[k] = Math.min(this.base[k], e.bb[2] - .04) } }
    this.faz(ALT0, 'prop', 1, 1, true)
  }
  lim: THREE.Line; L: number[][]
  faz(alt: Alt, modo: string, fe: number, fa: number, acabado: boolean, curvas = true) {
    const t = D.ter; this.M = malha(D.proj.lote, alt, t.ffl, t); const { nx, ny, s } = this.fino, P = this.geo.attributes.position as THREE.BufferAttribute, C = this.geo.attributes.color as THREE.BufferAttribute, c = new THREE.Color(), A = new THREE.Color('#6f7d4e'), B = new THREE.Color('#8b7355'), z = new Float32Array(nx * ny)
    for (let j = 0, k = 0; j < ny; j++) for (let i = 0; i < nx; i++, k++) {
      const x = t.x0 + i * s, y = t.y0 + j * s, n = amostra(this.M, this.M.nat, x, y), p = amostra(this.M, this.M.prop, x, y), d = p - n; let h = modo === 'nat' ? n : n + d * (d < 0 ? fe : fa); if (modo !== 'nat' && this.base[k] < 9) h = Math.min(h, n + (this.base[k] - n) * Math.max(fe, fa) ); z[k] = h; P.setXYZ(k, x, h, y)
      if (modo === 'dif') { const q = Math.min(1, Math.abs(d) / 2); c.set(Math.abs(d) < .05 ? '#b9b4a6' : d < 0 ? '#e3c9a8' : '#bcd2e0').lerp(new THREE.Color(d < 0 ? '#b4532a' : '#1f6da8'), q) }
      else if (modo === 'declive') { const u = declive(this.M, this.M.prop, Math.min(t.nx - 1, Math.round(i / 2)), Math.min(t.ny - 1, Math.round(j / 2))), F = ['#dfe8d0', '#bcd39a', '#e6c65a', '#d9853b', '#a8402c'], q = u < .05 ? 0 : u < .1 ? 1 : u < .2 ? 2 : u < .4 ? 3 : 4; c.set(F[q]) }
      else { const mexido = Math.abs(d) > .05 && (d < 0 ? fe : fa) > .01; c.copy(mexido && !acabado ? B : A); const r = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453; c.multiplyScalar(.93 + (r - Math.floor(r)) * .12) }
      C.setXYZ(k, c.r, c.g, c.b)
    }
    P.needsUpdate = C.needsUpdate = true; this.geo.computeVertexNormals(); this.geo.attributes.normal.needsUpdate = true; { const N = this.geo.attributes.normal as THREE.BufferAttribute; if (N.getY(nx * 3 + 3) < 0) { const x = this.geo.index!; for (let q = 0; q < x.count; q += 3) { const a = x.getX(q + 1); x.setX(q + 1, x.getX(q + 2)); x.setX(q + 2, a) } x.needsUpdate = true; this.geo.computeVertexNormals() } }
    const S = curvas ? isolinhas({ ...this.M, x0: t.x0, y0: t.y0, s, nx, ny } as Malha, z, Array.from({ length: 31 }, (_, i) => -8 + i * .5)) : [], v: number[] = []; for (const l of S) for (let q = 0; q < l.p.length; q += 2) v.push(l.p[q], l.z + .03, l.p[q + 1]); this.linhas.geometry.dispose(); this.linhas.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v, 3))
    const w: number[] = []; for (let q = 0; q < this.L.length - 1; q++) for (let r = 0; r <= 50; r++) { const x = this.L[q][0] + (this.L[q + 1][0] - this.L[q][0]) * r / 50, y = this.L[q][1] + (this.L[q + 1][1] - this.L[q][1]) * r / 50, i = Math.round((x - t.x0) / s), j = Math.round((y - t.y0) / s); w.push(x, z[j * nx + i] + .12, y) } this.lim.geometry.dispose(); this.lim.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(w, 3)); this.lim.computeLineDistances()
  }
}
export const corDisc = Object.fromEntries(Object.entries(DISC).map(([k, v]) => [k, new THREE.Color(v.cor)]))
