import { useEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree, type ThreeEvent } from '@react-three/fiber'
import { CameraControls, GizmoHelper, GizmoViewport, Html, OrthographicCamera, PerspectiveCamera } from '@react-three/drei'
import * as THREE from 'three'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { D, DISC, num } from '../dados'
import { programa, useE, usePrograma } from '../store'
import { fracao } from '../motor/custos'
import { diaDoAno, horaLegal, nascerOcaso, posSol, vetor } from '../motor/sol'
import { Modelo, Terreno, V3, corDisc, planos, uCorte } from './modelo'
import { Logistica, naFase } from './Logistica'
export const alca: { gl?: THREE.WebGLRenderer; cena?: THREE.Scene; cam?: THREE.Camera; modelo?: Modelo; terreno?: Terreno; ctl?: CameraControls; quadros: number; ms: number } = { quadros: 0, ms: 0 }
const C = (s: string) => new THREE.Color(s), CE = { curso: C('#f08a3c'), critica: C('#d8412f'), atraso: C('#b03ad0'), Confirmado: C('#4f9d69'), Derivado: C('#4a86c8'), Estimado: C('#e0a32e'), Proposto: C('#a56bc4'), conf: C('#ff4d2e') }
const PLANTA: Record<string, THREE.Color> = { 'acabamento interior': C('#e8e2d6') }
/** ordem em que os acabamentos se retiram na vista de estrutura */
export const DESCASCA = [['mobiliário e equipamento', (e: any) => e.disc === 'MOB' || /Cozinha|Loiças|Portas|Carpint/.test(e.cat)], ['tetos e revestimentos interiores', (e: any) => e.cat === 'Tetos' || e.cam === 'acabamento interior' || e.cam === 'revestimento de piso'], ['fachada: tijolo, reboco e EPS', (e: any) => /acabamento exterior|isolamento exterior/.test(e.cam)], ['betonilhas, caixa técnica e barreira de vapor', (e: any) => /betonilha|caixa técnica|barreira/.test(e.cam)], ['isolamentos', (e: any) => e.cam === 'isolamento'], ['OSB, caixilharia e cobertura', (e: any) => /contraventamento|caixilharia|chapa agrafada|beirados|base da cobertura|diafragma|sombreamento/.test(e.cam)]] as [string, (e: any) => boolean][]
export function dentroSala(e: { bb: number[] | null; piso: string }, s: { r: number[]; fl: string; piso: string }) { if (!e.bb) return false; const z = s.piso === 'r/c' ? [-.1, 2.9] : [2.75, 7.7], cx = (e.bb[0] + e.bb[3]) / 2, cy = (e.bb[1] + e.bb[4]) / 2, cz = (e.bb[2] + e.bb[5]) / 2, m = .2; return cx > s.r[0] - m && cx < s.r[2] + m && cy > s.r[1] - m && cy < s.r[3] + m && cz > z[0] && cz < z[1] }

function Conteudo() {
  const { gl, scene, camera, invalidate, size } = useThree(), s = useE(), pr = usePrograma(), ctl = useRef<CameraControls>(null!), sol = useRef<THREE.DirectionalLight>(null!)
  const M = useMemo(() => new Modelo(), []), T = useMemo(() => new Terreno(), [])
  useEffect(() => { Object.assign(alca, { gl, cena: scene, cam: camera, modelo: M, terreno: T, ctl: ctl.current }); (window as any).__bim = alca }, [gl, scene, camera, M, T])
  useEffect(() => { gl.localClippingEnabled = true; const p = new THREE.PMREMGenerator(gl), r = p.fromScene(new RoomEnvironment(), .04); scene.environment = r.texture; scene.environmentIntensity = .42; invalidate(); return () => { r.dispose(); p.dispose() } }, [gl, scene, invalidate])
  const esc = s.tema === 'escuro', q4 = s.vista === '4d', inter = useMemo(() => D.interf.find(i => i.id === s.inter), [s.inter]), salaSel = useMemo(() => D.salas.find(x => x.n === s.sala), [s.sala])
  const noite = s.solar && posSol(horaLegal(+s.cal.inicio.slice(0, 4), s.dia, s.hora), ...(D.proj.lote.latlon as [number, number])).h
  /* visibilidade e cor de cada elemento */
  useEffect(() => {
    const crit = new Set(pr.rev.critico), cx = new THREE.Color()
    M.aplica((e, i) => {
      if (e.act === 'f2' && !s.prs.fase2 && s.vista !== 'geral' && s.vista !== 'arq' && s.vista !== 'ter' && s.vista !== 'sol' && s.vista !== 'mat' && s.vista !== 'log') return { s: 0 }
      if (s.vista === 'log' && !naFase(e.act, s.logFase)) return { s: 0 }
      if (s.discOff[e.disc] || s.catOff[e.disc + '|' + e.cat]) return { s: 0 }
      if (s.piso && e.piso !== s.piso && !(s.piso === 'RC' && e.piso === 'FUN' && e.cam === 'laje')) return { s: 0 }
      if (salaSel && !dentroSala(e, salaSel)) return { s: 0 }
      if (s.semCob && (e.piso === 'COB' || /cobertura/i.test(e.cat) || (e.piso === 'P1' && e.cat === 'Tetos'))) return { s: 0 }
      if (s.semExt && (e.cat === 'Paredes exteriores' || e.cat === 'Sombreamento')) return { s: 0 }
      if (s.acab && DESCASCA.slice(0, s.acab).some(d => d[1](e))) return { s: 0 }
      let c: THREE.Color | null = null
      if (s.corPor === 'disciplina') c = corDisc[e.disc]; else if (s.corPor === 'estado') c = (CE as any)[e.est] ?? null; else if (s.corPor === 'planta') c = PLANTA[e.cam] ?? null
      if (inter) return e.id === inter.a || e.id === inter.b ? { s: 1, c: e.id === inter.a ? CE.conf : C('#2f9be0') } : { s: 2 }
      if (q4) {
        const a = pr.rev.nos[e.act]; if (!a) return { s: 0 }
        const d = a.ef - a.es, x0 = a.es + d * (e.j?.[0] ?? 0), x1 = a.es + d * Math.max(e.j?.[1] ?? 1, (e.j?.[0] ?? 0) + .02), b = pr.base.nos[e.act]
        if (s.t >= x1) return { s: 1, c }
        if (s.t > x0) return { s: 1, c: cx.copy(crit.has(e.act) ? CE.critica : CE.curso) }
        if (b && s.t > b.es + (b.ef - b.es) * (e.j?.[1] ?? 1)) return { s: 1, c: cx.copy(CE.atraso) }
        return { s: s.raioX ? 2 : 0 }
      }
      if (s.raioX && !['ELE', 'ITE', 'AGU', 'ESG', 'PLU', 'AVC', 'FV'].includes(e.disc) && i !== s.sel) return { s: 2 }
      return { s: 1, c: s.vista === 'esp' ? (/Luminárias/.test(e.cat) ? null : null) : c }
    }); invalidate()
  }, [M, s.discOff, s.catOff, s.piso, salaSel, s.semCob, s.semExt, s.acab, s.corPor, inter, q4, q4 ? s.t : 0, s.raioX, s.sel, s.vista, s.logFase, s.prs.fase2, pr, invalidate])
  useEffect(() => { M.matFant.opacity = esc ? .05 : .06; M.arame(s.arame); invalidate() }, [M, s.arame, esc, invalidate])
  useEffect(() => { M.explode(s.explode); M.seleciona(s.sel, s.explode); invalidate() }, [M, s.explode, s.sel, invalidate])
  useEffect(() => { planos.h.constant = s.corte.h ?? 100; planos.x.constant = s.corte.x ?? 100; planos.y.constant = s.corte.y ?? 100; uCorte.value = s.corte.h !== null || s.corte.x !== null || s.corte.y !== null ? 1 : 0; gl.shadowMap.needsUpdate = true; invalidate() }, [s.corte, gl, invalidate])
  /* terreno: na obra, a escavação abre-se durante "esc" e o aterro sobe durante "ate" */
  const fe = q4 ? Math.round(fracao(pr.rev, 'esc', s.t) * 25) / 25 : 1, fa = q4 ? Math.round(fracao(pr.rev, 'ate', s.t) * 25) / 25 : 1, acabado = !q4 || s.t >= (pr.rev.nos.ext?.ef ?? 0)
  useEffect(() => { T.faz(s.alt, s.vista === 'ter' ? s.terModo : 'prop', fe, fa, acabado, s.vista === 'ter' || s.vista === 'geral' || q4); invalidate() }, [T, s.alt, s.vista, s.terModo, fe, fa, acabado, invalidate])
  useEffect(() => { T.g.visible = !['est', 'esp'].includes(s.vista) && !s.piso && !s.sala && !s.inter && s.explode < .02 || s.vista === 'ter'; T.linhas.visible = s.vista === 'ter' || s.vista === 'log'; T.lim.visible = s.vista === 'ter' || s.vista === 'log' || s.vista === 'geral'; invalidate() }, [T, s.vista, s.piso, s.sala, s.inter, s.explode, invalidate])
  /* sol */
  useEffect(() => {
    const l = sol.current; let d: number[] = [-.45, .72, .78], f = 2.6, cor = '#fff3e2', amb = .42
    if (s.solar) { const p = posSol(horaLegal(+s.cal.inicio.slice(0, 4), s.dia, s.hora), ...(D.proj.lote.latlon as [number, number])); d = vetor(p.az, Math.max(p.h, -2)); const k = THREE.MathUtils.clamp((p.h + .8) / 14, 0, 1); f = 3.6 * Math.sqrt(k); cor = '#' + C('#ff9a55').lerp(C('#fff6ea'), Math.min(1, p.h / 28)).getHexString(); amb = .05 + .36 * THREE.MathUtils.clamp((p.h + 7) / 20, 0, 1) }
    l.position.set(8 + d[0] * 70, d[2] * 70, 4 + d[1] * 70); l.target.position.set(8, 0, 4); l.target.updateMatrixWorld(); l.intensity = f; l.color.set(cor); scene.environmentIntensity = amb; gl.shadowMap.needsUpdate = true; invalidate()
  }, [s.solar, s.dia, s.hora, s.cal.inicio, scene, gl, invalidate])
  useEffect(() => { const c = sol.current.shadow, n = s.quali === 'ultra' ? 4096 : s.quali === 'equilibrado' ? 2048 : 1024; c.mapSize.set(n, n); c.map?.dispose(); c.map = null as any; sol.current.castShadow = s.quali !== 'desempenho' || s.vista === 'sol'; M.sombras(true); invalidate() }, [s.quali, s.vista, M, invalidate])
  /* câmara */
  useEffect(() => { alca.ctl = ctl.current; const c = ctl.current; c.minDistance = .5; c.maxDistance = 220; c.smoothTime = .45; c.mouseButtons.right = 2; if (!useE.getState().cam) { const k = Math.max(1, 1.15 / (size.width / size.height)) ; c.setLookAt(10 + 26 * k, 1 + 18 * k, 4 + 37 * k, k > 1 ? 9 : 12, k > 1 ? -6 : .5, 4, false) } }, [camera])
  useEffect(() => { if (!s.cam) return; const [p, a] = [V3(...(s.cam.p as [number, number, number])), V3(...(s.cam.a as [number, number, number]))]; ctl.current.setLookAt(p.x, p.y, p.z, a.x, a.y, a.z, true); if (camera instanceof THREE.OrthographicCamera) { const d = p.distanceTo(a); ctl.current.zoomTo(size.height / (d * .62), true) } }, [s.cam?.n]) // eslint-disable-line
  useEffect(() => { if (s.orto && s.cam) return; if (s.orto) useE.getState().camara([31, 34, 15], [8, 5, 1.5]) }, [s.orto])
  useEffect(() => { if (inter) { const p = inter.p; useE.getState().camara([p[0] + 2.4, p[1] + 3, p[2] + 2.2], p) } }, [inter])
  useFrame((_, dt) => { alca.quadros++; alca.ms = alca.ms * .9 + dt * 100; if (camera.type) alca.cam = camera })
  /* seleção e medição */
  const baixo = useRef([0, 0]); const rc = useMemo(() => new THREE.Raycaster(), [])
  useEffect(() => {
    const el = gl.domElement, d = (e: PointerEvent) => { baixo.current = [e.clientX, e.clientY] }, u = (e: PointerEvent) => {
      if (e.button || Math.hypot(e.clientX - baixo.current[0], e.clientY - baixo.current[1]) > 5) return
      const b = el.getBoundingClientRect(), st = useE.getState(); rc.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), alca.cam!); const h = M.raio(rc)
      if (st.medir) { const p = h?.p ?? rc.intersectObject(T.m)[0]?.point; if (p) st.set({ pts: st.pts.length >= 2 && st.pts.length % 2 === 0 ? [[p.x, p.z, p.y]] : [...st.pts, [p.x, p.z, p.y]] }); return }
      if (st.vista === 'log' && st.eqSel) { const p = rc.intersectObject(T.m)[0]?.point; if (p) { st.set({ equip: st.equip.map(q => q.id === st.eqSel ? { ...q, x: +p.x.toFixed(2), y: +p.z.toFixed(2) } : q) }); return } }
      st.set({ sel: h ? h.i : null })
    }; el.addEventListener('pointerdown', d); el.addEventListener('pointerup', u); return () => { el.removeEventListener('pointerdown', d); el.removeEventListener('pointerup', u) }
  }, [gl, M, T, rc])
  return <>
    {s.orto ? <OrthographicCamera makeDefault position={[31, 15, 34]} zoom={26} near={-200} far={600} /> : <PerspectiveCamera makeDefault fov={38} near={.15} far={900} position={[31, 15, 34]} />}
    <CameraControls ref={ctl} makeDefault />
    <color attach="background" args={[s.solar && noite !== false ? (noite < -4 ? '#11151f' : noite < 5 ? '#5a5a6b' : esc ? '#8fa6b8' : '#c8d8e2') : esc ? '#1d1c1b' : '#e9e8e5']} />
    <directionalLight ref={sol} castShadow shadow-bias={-.0004} shadow-normalBias={.025} shadow-camera-left={-34} shadow-camera-right={34} shadow-camera-top={34} shadow-camera-bottom={-34} shadow-camera-near={1} shadow-camera-far={160} />
    <hemisphereLight args={['#ffffff', '#8a8378', esc ? .35 : .5]} />
    <primitive object={M.g} /><primitive object={T.g} />
    <Planta /><Cotas /><Medidas /><Etiquetas /><Equipamentos />{s.vista === 'sol' && <CaminhoSol />}{s.vista === 'log' && <Logistica />}{s.vista === 'ter' && <LinhaPerfil />}
    {inter && <mesh position={V3(inter.p[0], inter.p[1], inter.p[2])} renderOrder={30}><sphereGeometry args={[.09, 24, 16]} /><meshBasicMaterial color="#ffb020" depthTest={false} transparent opacity={.9} /></mesh>}
    {s.ui && <GizmoHelper alignment="top-right" margin={[size.width > 900 && s.painel ? 430 : 62, 62]}><GizmoViewport axisColors={['#c4532f', '#6f8f5b', '#4a7fb0']} labels={['E', '▲', 'S']} labelColor="#fff" hideNegativeAxes scale={26} /></GizmoHelper>}
  </>
}
function Linhas({ p, cor, z = 0, op = 1, larg }: { p: number[]; cor: string; z?: number; op?: number; larg?: number }) { const g = useMemo(() => { const v: number[] = []; for (let i = 0; i < p.length; i += 2) v.push(p[i], z, p[i + 1]); return new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v, 3)) }, [p, z]); return <lineSegments geometry={g} renderOrder={12}><lineBasicMaterial color={cor} transparent opacity={op} depthTest={false} /></lineSegments> }
function Planta() {
  const v = useE(s => s.planta), p = useE(s => s.piso), h = useE(s => s.corte.h); if (!v) return null
  const k = p === 'P1' || (h ?? 0) > 3 ? 'P1' : 'RC', c = D.plantas[k].camadas, z = (h ?? (k === 'P1' ? 4.5 : 1.5)) + .02, cor: Record<string, string> = { 'A-PAREDE-EXT': '#ff4a1c', 'A-PAREDE-INT': '#ff8a3c', 'A-VAOS': '#19a7e0', 'A-PORTAS': '#19a7e0', 'A-ESCADA': '#e0b019', 'E-PILARES': '#d02fa8' }
  return <>{Object.entries(cor).map(([n, q]) => c[n] && <Linhas key={k + n} p={c[n]} cor={q} z={z} />)}</>
}
const Marca = ({ p, children, forte }: { p: THREE.Vector3; children: any; forte?: boolean }) => <Html position={p} center zIndexRange={[5, 0]} style={{ pointerEvents: 'none' }}><span className={'etiq' + (forte ? ' forte' : '')}>{children}</span></Html>
function Cotas() {
  const v = useE(s => s.cotas), h = useE(s => s.corte.h), p = useE(s => s.piso); if (!v) return null
  const c = D.proj.core, g = D.proj.gar, e = D.proj.ent, te = .15, z = (h ?? 0) + .03, k = D.proj.cotas, L: [number[], number[], string][] = p === 'P1' ? [[[c[0] - te, 10.2, z], [c[2] + te, 10.2, z], ''], [[18.4, c[1] - te, z], [18.4, c[3] + te, z], '']] : [[[c[0] - te, 14, z], [c[2] + te, 14, z], ''], [[18.4, c[1] - te, z], [18.4, c[3] + te, z], ''], [[g[0] - te, g[1] - 1.3, z], [g[2] + te, g[1] - 1.3, z], ''], [[g[0] - 1.3, g[1] - te, z], [g[0] - 1.3, g[3], z], ''], [[e[0], e[1] - 1.9, z], [e[2] + te, e[1] - 1.9, z], '']]
  if (h === null) L.push([[18.4, 9.4, 0], [18.4, 9.4, k.EAVE], 'beirado '], [[19.4, 9.4, 0], [19.4, 9.4, k.RIDGE], 'cumeeira '], [[17.8, 9.4, 0], [17.8, 9.4, k.Z_P1], 'piso 1 '])
  return <>{L.map(([a, b, t], i) => { const A = V3(a[0], a[1], a[2]), B = V3(b[0], b[1], b[2]), g = new THREE.BufferGeometry().setFromPoints([A, B]); return <group key={i}><lineSegments geometry={g} renderOrder={14}><lineBasicMaterial color="#c4532f" depthTest={false} /></lineSegments>{[A, B].map((q, j) => <mesh key={j} position={q} renderOrder={14}><sphereGeometry args={[.05, 10, 8]} /><meshBasicMaterial color="#c4532f" depthTest={false} /></mesh>)}<Marca p={A.clone().lerp(B, .5)} forte>{t}{num(A.distanceTo(B))} m</Marca></group> })}</>
}
function Medidas() {
  const pts = useE(s => s.pts), m = useE(s => s.medir); if (!m) return null; const P = pts.map(p => V3(p[0], p[1], p[2]))
  return <>{P.map((p, i) => <mesh key={i} position={p} renderOrder={16}><sphereGeometry args={[.045, 12, 10]} /><meshBasicMaterial color="#ffb020" depthTest={false} /></mesh>)}{P.length > 1 && P.slice(0, -1).filter((_, i) => i % 2 === 0).map((a, i) => { const b = P[i * 2 + 1]; if (!b) return null; const g = new THREE.BufferGeometry().setFromPoints([a, b]); return <group key={'l' + i}><lineSegments geometry={g} renderOrder={16}><lineBasicMaterial color="#ffb020" depthTest={false} /></lineSegments><Marca p={a.clone().lerp(b, .5)} forte>{num(a.distanceTo(b), 3)} m · Δh {num(Math.abs(b.y - a.y), 3)}</Marca></group> })}</>
}
function Etiquetas() { const v = useE(s => s.etiq), p = useE(s => s.piso), h = useE(s => s.corte.h), k = p ?? ((h ?? 0) > 3 ? 'P1' : 'RC'); if (!v) return null; return <>{D.salas.filter(s => (k === 'P1') === (s.piso !== 'r/c') && s.n !== 'vaz').map(s => <Marca key={s.n} p={V3((s.r[0] + s.r[2]) / 2, (s.r[1] + s.r[3]) / 2, k === 'P1' ? 3.1 : .1)}><b>{s.label}</b><br />{num(s.area, 1)} m²</Marca>)}</> }
/** nomes dos equipamentos principais nas especialidades */
const EQ: [RegExp, string][] = [[/^Ventiloconvector de consola/, 'Ventiloconvector da sala'], [/^Ventiloconvector de conduta/, 'Ventiloconvector da suite'], [/^Recuperador/, 'Lareira a lenha'], [/^Unidade VMC/, 'Ventilação (VMC)'], [/^Depósito AQS/, 'Água quente 300 L'], [/^Bomba de calor R290/, 'Bomba de calor'], [/^Coletor CR(\d)/, 'Coletor do piso radiante'], [/^Coletor CL(\d)/, 'Coletor de águas'], [/^Quadro elétrico/, 'Quadro elétrico'], [/^ATI/, 'Bastidor de dados'], [/^Portinhola/, 'Contador'], [/^Inversor/, 'Inversor solar'], [/^Reservatório enterrado/, 'Reservatório de água da chuva']]
const EQL = () => { const v = new Set<string>(); return D.E.flatMap(e => { const k = EQ.find(q => q[0].test(e.nome)); if (!k || !e.bb || v.has(e.nome)) return []; v.add(e.nome); return [{ e, n: k[1] }] }) }
function Equipamentos() { const s = useE(), L = useMemo(EQL, []); if (s.vista !== 'esp' || !s.nomes || s.inter) return null; return <>{L.filter(({ e }) => !s.discOff[e.disc] && !s.catOff[e.disc + '|' + e.cat] && (!s.piso || e.piso === s.piso)).map(({ e, n }) => { const b = e.bb!; return <Marca key={e.id} p={V3((b[0] + b[3]) / 2, (b[1] + b[4]) / 2, b[5] + .12)}>{n}</Marca> })}</> }
function LinhaPerfil() { const p = useE(s => s.perfil), g = useMemo(() => { const M = alca.terreno?.M, v: THREE.Vector3[] = []; for (let i = 0; i <= 100; i++) { const x = p.eixo === 'x' ? p.v : -14 + i * .5, y = p.eixo === 'x' ? -19 + i * .5 : p.v; v.push(new THREE.Vector3(x, 0, y)) } if (M) for (const q of v) { const i = Math.round((q.x - M.x0) / M.s), j = Math.round((q.z - M.y0) / M.s); q.y = Math.max(M.prop[j * M.nx + i], M.nat[j * M.nx + i]) + .08 } return new THREE.BufferGeometry().setFromPoints(v) }, [p]); return <lineSegments geometry={g} renderOrder={15}><lineBasicMaterial color="#d8412f" depthTest={false} /></lineSegments> }
function CaminhoSol() {
  const dia = useE(s => s.dia), hora = useE(s => s.hora), ano = +useE(s => s.cal.inicio).slice(0, 4), [la, lo] = D.proj.lote.latlon, R = 24, O = V3(8, 4.2, 0)
  const arco = (d: number) => { const [a, b] = nascerOcaso(ano, d, la, lo), v: THREE.Vector3[] = []; for (let i = 0; i <= 60; i++) { const p = posSol(horaLegal(ano, d, a + (b - a) * i / 60), la, lo), u = vetor(p.az, Math.max(0, p.h)); v.push(V3(u[0] * R, u[1] * R, u[2] * R).add(O)) } return new THREE.BufferGeometry().setFromPoints(v) }
  const F = useMemo(() => [['#5a8fc0', 355], ['#c9a24a', 172]].map(([c, d]) => [c, arco(d as number)] as const), [ano]), A = useMemo(() => arco(dia), [dia, ano]), p = posSol(horaLegal(ano, dia, hora), la, lo), u = vetor(p.az, p.h), S = V3(u[0] * R, u[1] * R, u[2] * R).add(O)
  const anel = useMemo(() => new THREE.BufferGeometry().setFromPoints(Array.from({ length: 97 }, (_, i) => V3(Math.sin(i / 48 * Math.PI) * R, -Math.cos(i / 48 * Math.PI) * R, .3).add(O))), [])
  const L = (g: THREE.BufferGeometry, c: string, o: number, k: string) => <primitive key={k} object={Object.assign(new THREE.Line(g, new THREE.LineBasicMaterial({ color: c, transparent: true, opacity: o })), {})} />
  return <group>{L(anel, '#888', .6, 'a')}{F.map(([c, g], i) => L(g, String(c), .7, 'f' + i))}{L(A, '#f08a3c', 1, 'd' + dia)}{p.h > -1 && <mesh position={S}><sphereGeometry args={[.7, 24, 16]} /><meshBasicMaterial color="#ffc15a" toneMapped={false} /></mesh>}{[['N', 0], ['E', 90], ['S', 180], ['O', 270]].map(([n, a]) => <Marca key={n} p={V3(Math.sin(+a * Math.PI / 180) * R, -Math.cos(+a * Math.PI / 180) * R, .3).add(O)} forte>{n}</Marca>)}</group>
}
export function Bim({ ativo }: { ativo: boolean }) {
  const q = useE(s => s.quali), toca = useE(s => s.toca)
  return <Canvas className="tela" style={{ visibility: ativo ? 'visible' : 'hidden' }} frameloop={ativo ? (toca ? 'always' : 'demand') : 'never'} shadows={{ type: THREE.PCFShadowMap }} dpr={q === 'desempenho' ? 1 : q === 'ultra' ? [1, 2] : [1, 1.5]} gl={{ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: true, toneMapping: THREE.AgXToneMapping, toneMappingExposure: 1.25, logarithmicDepthBuffer: false }}><Conteudo /></Canvas>
}
export { diaDoAno, programa }
