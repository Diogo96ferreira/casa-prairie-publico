// geometria crua do Blender -> .glb com Meshopt, em versão detalhada e leve
import fs from 'fs'; import { Document, NodeIO } from '@gltf-transform/core'; import { EXTMeshoptCompression, KHRMeshQuantization } from '@gltf-transform/extensions'; import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
await MeshoptEncoder.ready; await MeshoptSimplifier.ready; MeshoptSimplifier.useExperimentalFeatures = true;
const C = '../../cozido/', G = JSON.parse(fs.readFileSync(C + 'geo.json')), B = fs.readFileSync(C + 'geo.bin'), ES = 8; const buf = r => B.buffer.slice(B.byteOffset + r[0], B.byteOffset + r[0] + r[1]);
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
function simplifica(P, idx, alvo, erro, abre) { // P: n*13 floats
  const n = P.length / 13, pos = new Float32Array(n * 3), at = new Float32Array(n * 6);
  for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) { pos[i * 3 + k] = P[i * 13 + k]; at[i * 6 + k] = P[i * 13 + 3 + k]; at[i * 6 + 3 + k] = Math.sqrt(Math.min(4, P[i * 13 + 10 + k])) } }
  const [r] = MeshoptSimplifier.simplifyWithAttributes(idx, pos, 3, at, 6, [.5, .5, .5, .35, .35, .35], null, Math.floor(idx.length * alvo / 3) * 3, erro, ['ErrorAbsolute', ...(abre ? ['Permissive'] : [])]); return r }
function folhas(P, idx, passo, cresce, tri) { // guarda 1 folha em cada 'passo' e aumenta-a
  const nP = [], nI = []; for (let f = 0; f * tri * 3 < idx.length; f += passo) { const m = new Map(), S = idx.subarray(f * tri * 3, (f + 1) * tri * 3); let c = [0, 0, 0], k = 0; for (const v of S) if (!m.has(v)) { m.set(v, nP.length / 13 + k++); for (let j = 0; j < 3; j++) c[j] += P[v * 13 + j] }
    c = c.map(x => x / k); for (const v of m.keys()) { for (let j = 0; j < 13; j++) nP.push(j < 3 ? c[j] + (P[v * 13 + j] - c[j]) * cresce : P[v * 13 + j]) } for (const v of S) nI.push(m.get(v)) } return [new Float32Array(nP), new Uint32Array(nI)] }
function compacta(P, idx) { const m = new Int32Array(P.length / 13).fill(-1); let k = 0; const I = new Uint32Array(idx.length); for (let i = 0; i < idx.length; i++) { if (m[idx[i]] < 0) m[idx[i]] = k++; I[i] = m[idx[i]] } const Q = new Float32Array(k * 13); for (let v = 0; v < m.length; v++) if (m[v] >= 0) Q.set(P.subarray(v * 13, v * 13 + 13), m[v] * 13); return [Q, I] }
async function escreve(nome, L) {
  const d = new Document(), b = d.createBuffer(), s = d.createScene(); d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE }); d.createExtension(KHRMeshQuantization).setRequired(true); const mats = {}; let tri = 0, vs = 0;
  for (const j of L) {
    let P = new Float32Array(buf(j.v)), I = new Uint32Array(buf(j.i)); if (j.f) [P, I] = j.f(P, I, j); if (!I.length) continue;
    [P, I] = compacta(P, I); { const [re, u] = MeshoptEncoder.reorderMesh(I, true, true); const Q = new Float32Array(u * 13); for (let v = 0; v < P.length / 13; v++) if (re[v] !== 0xffffffff) Q.set(P.subarray(v * 13, v * 13 + 13), re[v] * 13); P = Q }
    const n = P.length / 13; tri += I.length / 3; vs += n; const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; let u0 = [1e9, 1e9], u1 = [-1e9, -1e9];
    for (let i = 0; i < n; i++) { const x = [P[i * 13], P[i * 13 + 2], -P[i * 13 + 1]]; for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], x[k]); hi[k] = Math.max(hi[k], x[k]) } for (let k = 0; k < 2; k++) { const w = k ? 1 - P[i * 13 + 7] : P[i * 13 + 6]; u0[k] = Math.min(u0[k], w); u1[k] = Math.max(u1[k], w) } }
    const ce = lo.map((a, k) => (a + hi[k]) / 2), es = Math.max(...lo.map((a, k) => (hi[k] - a) / 2), 1e-3); u0 = u0.map(Math.floor); const ue = Math.max(1, Math.ceil(Math.max(u1[0] - u0[0], u1[1] - u0[1])));
    const ap = new Int16Array(n * 4), an = new Int8Array(n * 4), au = new Uint16Array(n * 2), al = new Uint16Array(n * 2), ac = new Uint8Array(n * 4);
    for (let i = 0; i < n; i++) { const o = i * 13, x = [P[o], P[o + 2], -P[o + 1]], N = [P[o + 3], P[o + 5], -P[o + 4]]; for (let k = 0; k < 3; k++) { ap[i * 4 + k] = Math.round((x[k] - ce[k]) / es * 32767); an[i * 4 + k] = Math.round(clamp(N[k], -1, 1) * 127); ac[i * 4 + k] = Math.round(Math.sqrt(clamp(P[o + 10 + k] / ES, 0, 1)) * 255) } for (let k = 0; k < 2; k++) { au[i * 2 + k] = Math.round(((k ? 1 - P[o + 7] : P[o + 6]) - u0[k]) / ue * 65535); al[i * 2 + k] = Math.round(clamp(P[o + 8 + k], 0, 1) * 65535) } }
    const vec = (a, t, w, nrm = true) => d.createAccessor().setType(t).setNormalized(nrm).setArray(w ? (() => { const r = new a.constructor(n * 3); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) r[i * 3 + k] = a[i * 4 + k]; return r })() : a).setBuffer(b);
    const p = d.createPrimitive().setMaterial(mats[j.m] ??= d.createMaterial(j.m)).setIndices(d.createAccessor().setType('SCALAR').setArray(n < 65535 ? new Uint16Array(I) : I).setBuffer(b)).setAttribute('POSITION', vec(ap, 'VEC3', 1)).setAttribute('NORMAL', vec(an, 'VEC3', 1)).setAttribute('TEXCOORD_0', vec(au, 'VEC2'));
    if (['int1', 'int2', 'mob', 'ext', 'lote'].includes(j.c)) p.setAttribute('TEXCOORD_1', vec(al, 'VEC2')); else if (j.c !== 'livre') p.setAttribute('COLOR_0', vec(ac, 'VEC3', 1));
    const ex = { c: j.c, z: j.z, m: j.m, uv: [...u0, ue] }; if (j.porta) ex.porta = j.porta; if (j.modelo) { ex.modelo = j.modelo } s.addChild(d.createNode([j.modelo ?? j.c, j.z, j.m].join('|')).setMesh(d.createMesh(j.m).addPrimitive(p)).setTranslation(ce).setScale([es, es, es]).setExtras(ex));
  }
  const io = new NodeIO().registerExtensions([EXTMeshoptCompression, KHRMeshQuantization]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder }); const g = await io.writeBinary(d); fs.writeFileSync('../modelos/' + nome, g); console.log(nome, (g.length / 1048576).toFixed(1), 'MB', L.length, 'malhas', Math.round(tri), 'tri', vs, 'verts') }
fs.mkdirSync('../modelos', { recursive: true }); const M = G.malhas, sel = (...c) => M.filter(m => c.includes(m.c));
const eT = m => m === 'prado' || m === 'asfalto';
const alta = sel('vert', 'passa').map(j => ({ ...j, f: (P, I) => [P, j.t < 400 || eT(j.m) ? I : simplifica(P, I, .15, .0005)] })), leve = sel('vert', 'passa').map(j => ({ ...j, f: (P, I) => [P, j.t < 200 || eT(j.m) ? I : simplifica(P, I, .03, j.z === 'fora' ? .01 : .0035, true)] }));
const eF = m => /^(folha_(?!nucleo)|flor_)/.test(m), tF = m => m === 'folha_relva' ? 3 : 4;
const jA = sel('inst').map(j => ({ ...j, f: (P, I) => /bosque/.test(j.modelo) ? (eF(j.m) ? folhas(P, I, 2, 1.35, 4) : [P, simplifica(P, I, .2, .03)]) : eF(j.m) ? [P, I] : [P, simplifica(P, I, .3, .002)] }));
const jL = sel('inst').map(j => ({ ...j, f: (P, I) => eF(j.m) ? folhas(P, I, /bosque/.test(j.modelo) ? 14 : 5, /bosque/.test(j.modelo) ? 3.2 : 2.0, tF(j.m)) : [P, simplifica(P, I, .06, .03, true)] }));
await escreve('estrutura.glb', sel('int1', 'int2', 'mob', 'ext', 'lote', 'livre')); await escreve('macio_alta.glb', alta); await escreve('macio_leve.glb', leve); await escreve('jardim_alta.glb', jA); await escreve('jardim_leve.glb', jL);
const I = {}; for (const [n, L] of Object.entries(G.inst)) I[n] = L.map(m => m.map(x => +x.toFixed(3))); fs.writeFileSync('../modelos/instancias.json', JSON.stringify(I)); fs.writeFileSync('../modelos/materiais.json', JSON.stringify(JSON.parse(fs.readFileSync(C + 'materiais.json'))));
