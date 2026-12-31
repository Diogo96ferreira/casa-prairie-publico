import * as THREE from 'three';
const CH = THREE.ShaderChunk;
export const VC = { a: { value: new THREE.Vector3() }, b: { value: new THREE.Vector3() }, p: { value: new THREE.Vector3() }, o: { value: 0 } };
export const U = { tempo: { value: 0 }, fogo: { value: 1 }, solDir: { value: new THREE.Vector3() }, solCor: { value: new THREE.Color() }, dia: { value: 1 }, lzC: { value: new THREE.Color(1, .71, .42) }, lzP: { value: Array.from({ length: 24 }, () => new THREE.Vector4()) }, lmp: { value: Array.from({ length: 112 }, () => new THREE.Vector4()) }, lzA: { value: Array.from({ length: 24 }, () => new THREE.Vector3()) }, lzB: { value: Array.from({ length: 24 }, () => new THREE.Vector3()) }, abA: { value: new THREE.Vector3() }, abB: { value: new THREE.Vector3() } };
const semDirectas = CH.lights_fragment_begin.replaceAll('NUM_DIR_LIGHTS', '0');
const envPars = CH.envmap_physical_pars_fragment.replace('reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );', `reflectVec = transformDirectionByInverseViewMatrix( reflectVec, viewMatrix );
#ifdef CAIXA
  { vec3 a = (cxMax - vWP) / reflectVec, b = (cxMin - vWP) / reflectVec; vec3 m = max(a, b); float t = max(min(min(m.x, m.y), m.z), 0.0); reflectVec = mix(normalize(vWP + reflectVec * t - cxPos), reflectVec, roughness * roughness); }
#endif`);
const luzBase = `
  vec3 LZ = LUZ_AQUI; { float mL = max(LZ.r, max(LZ.g, LZ.b)); LZ *= 1.0 / (1.0 + max(mL - 2.6, 0.0) * .22); }
  LZ *= dia; float df = distance(vWP, vec3(9.45, .75, -3.6)); LZ *= 1.0 + (fogo - 1.0) * exp(-df * .9);
  vec3 nG = normalize(vNormal);
  #ifdef DOUBLE_SIDED
    nG *= faceDirection;
  #endif
  float lG = dot(getIBLIrradiance(nG), vec3(.3, .6, .1));
  float amb = 0.; vec3 LA = vec3(0.), nW = transformDirectionByInverseViewMatrix(nG, viewMatrix), qW = vWP + nW * .1; vec3 ab_ = step(abA, qW) * step(qW, abB); float aber = ab_.x * ab_.y * ab_.z * (qW.y > 2.9 && qW.z > 0. && qW.z < 3.4 ? step(5.6, qW.x) : 1.); /* 5,60: limite com o corredor de cima, senão a soleira fica iluminada duas vezes */ /* a luz de cada divisão mede-se 10 cm à frente da superfície, para não atravessar paredes; no espaço aberto esbate-se */ for (int i = 0; i < 24; i++) { if (lzP[i].w < .5) continue; vec3 fo = max(max(lzA[i] - qW, qW - lzB[i]), 0.); float in_ = lzP[i].w > 1.5 ? (1. - smoothstep(0., 1.4, length(fo))) * aber : float(all(greaterThanEqual(qW, lzA[i])) && all(lessThan(qW, lzB[i]))); if (in_ < .004) continue; vec3 s = vec3(0.); for (int k = int(lzP[i].x); k < int(lzP[i].y); k++) { vec3 l = lmp[k].xyz - vWP; float d2 = dot(l, l), r = inversesqrt(d2 + .01), f = lmp[k].w; s += abs(f) * max(dot(nW, l) * r * .92 + .08, 0.) * (f > 0. ? max(l.y * r, 0.) / (d2 + .5) : .5 / (d2 + 1.2)); } LA += lzC * in_ * s; amb = max(amb, in_ * lzP[i].z); } LA += lzC * amb * (1. - .3 * nW.y); /* cada foco no sítio do projeto: w > 0 aponta para baixo, w < 0 é lanterna; mais a luz que as paredes devolvem */
  #ifdef RELEVO
    float lN = dot(getIBLIrradiance(geometryNormal), vec3(.3, .6, .1)); 
    LZ *= clamp(mix(1.0, lN / max(lG, 1e-4), .8), .6, 1.5);
  #endif
  irradiance += (LZ + LA) * PI;
  float ocl = clamp(dot(LZ + LA * .5, vec3(.3, .6, .1)) * PI / max(lG, 1e-4), 0.0, 1.0); ocl = mix(1.0, ocl, .85); ocl = max(ocl, min(dot(LA, vec3(.3, .6, .1)) * PI * .6 / max(lG, 1e-4), 14.)); /* divisões sem janela: com a luz acesa o panorama escuro acompanha, senão espelhos e torneiras ficam pretos */
  radiance += getIBLRadiance(geometryViewDir, geometryNormal, material.roughness) * ocl;
`;
/** material cozido: a luz vem do lightmap (tipo 'mapa') ou dos vértices ('vert'); reflexos do panorama da divisão, corrigidos pela caixa */
export function cozido(p, o) {
  const m = new THREE.MeshStandardMaterial(p); const D = m.defines = { ...(m.defines || {}) }; if (o.caixa) D.CAIXA = 1; if (p.normalMap) D.RELEVO = 1; D['Z_' + o.tipo] = 1; if (o.agua) D.AGUA = 1;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { fogo: U.fogo, tempo: U.tempo, dia: U.dia, lzC: U.lzC, lzP: U.lzP, lmp: U.lmp, lzA: U.lzA, lzB: U.lzB, abA: U.abA, abB: U.abB, luzMapa: { value: o.luz || null }, cxMin: { value: o.caixa?.min }, cxMax: { value: o.caixa?.max }, cxPos: { value: o.caixa?.pos } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP;\n#ifdef Z_vert\nattribute vec3 luz; varying vec3 vLz;\n#else\nattribute vec2 uvl; varying vec2 vUl;\n#endif`).replace('#include <project_vertex>', `#include <project_vertex>\nvWP = (modelMatrix * vec4(transformed, 1.0)).xyz;\n#ifdef Z_vert\nvLz = luz;\n#else\nvUl = uvl;\n#endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWP; uniform vec3 cxMin, cxMax, cxPos; uniform float fogo, tempo, dia; uniform vec3 lzC; uniform vec4 lzP[24], lmp[112]; uniform vec3 lzA[24], lzB[24], abA, abB;\n#ifdef Z_vert\nvarying vec3 vLz;\n#else\nvarying vec2 vUl; uniform sampler2D luzMapa;\n#endif
      float ondas(vec2 p){ float a = 0.; vec2 q = p; for (int i = 0; i < 3; i++) { q += vec2(sin(q.y * 1.7 + tempo * .9 + float(i)), cos(q.x * 1.5 - tempo * .7)) * .45; a += abs(sin(q.x + q.y * .6)); } return pow(1. - a / 3., 3.) * 3.; }`)
      .replace('#include <envmap_physical_pars_fragment>', envPars).replace('#include <lights_fragment_begin>', semDirectas)
      .replace('#include <lights_fragment_maps>', luzBase.replace('LUZ_AQUI', o.tipo === 'vert' ? 'vLz * vLz * 8.0' : 'max(texture2D(luzMapa, vUl).rgb, 0.0)') + (o.agua ? '\n if (vWP.y < -.22) irradiance *= .75 + ondas(vWP.xz * 2.6 + vWP.y) * .8;' : ''));
  };
  m.customProgramCacheKey = () => 'cz' + Object.keys(D).sort().join() + (p.vertexColors ? 'c' : ''); return m;
}
/** folhas e relva: sol em tempo real com sombra, luz que atravessa a folha e oclusão por vértice */
export function folhagem(p, f) {
  const m = new THREE.MeshStandardMaterial(p); m.defines = { ...(m.defines || {}) }; if (f.cor2) m.defines.RAMPA = 1;
  m.onBeforeCompile = s => {
    s.uniforms.corB = { value: new THREE.Color(...(f.cor2 || f.cor || [1, 1, 1])) }; s.uniforms.passa = { value: f.passa || 0 }; s.uniforms.tempo = U.tempo; s.uniforms.dia = U.dia; s.uniforms.vento = { value: f.vento || 0 };
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 luz; varying float vAo; varying float vT; uniform float tempo, vento; attribute vec2 uvf;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvAo = luz.x * luz.x * 8.0; vT = uvf.x;').replace('#include <project_vertex>', `vec4 mvPosition = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\nmvPosition = instanceMatrix * mvPosition;\n#endif\nvec4 wq = modelMatrix * mvPosition; float fv = vento * smoothstep(0.0, 3.0, wq.y - (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).y + .4); wq.xyz += vec3(sin(tempo * 1.1 + wq.x * .7 + wq.z * .5), sin(tempo * 1.9 + wq.x * 2.) * .3, cos(tempo * .9 + wq.z * .8)) * fv; mvPosition = viewMatrix * wq; gl_Position = projectionMatrix * mvPosition;`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vAo; varying float vT; uniform vec3 corB; uniform float passa, dia;').replace('#include <map_fragment>', '#include <map_fragment>\n#ifdef RAMPA\ndiffuseColor.rgb = mix(diffuseColor.rgb, corB, vT);\n#endif')
      .replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\n#if NUM_DIR_LIGHTS > 0\nreflectedLight.directDiffuse *= mix(1., vAo, .5); reflectedLight.directDiffuse += directLight.color * max(dot(-geometryNormal, directLight.direction), 0.) * passa * 1.6 * BRDF_Lambert(material.diffuseColor * vec3(1.15, 1.1, .6)) * mix(1., vAo, .5);\n#endif')
      .replace('#include <lights_fragment_maps>', 'irradiance += getIBLIrradiance(geometryNormal) * vAo * max(dia, .02);\nradiance += getIBLRadiance(geometryViewDir, geometryNormal, material.roughness) * vAo * .5 * max(dia, .02);');
  };
  m.customProgramCacheKey = () => 'fo' + (f.cor2 ? 1 : 0); return m;
}
export const passa = papel => new THREE.ShaderMaterial({ side: 2, uniforms: { cor: { value: new THREE.Color(1, 1, 1) } }, vertexShader: 'attribute vec3 luz; varying vec3 v; void main(){ v = luz*luz*8.; float m = max(v.r,max(v.g,v.b)); v *= 1./(1.+max(m-.35,0.)*.62);' + (papel ? ' vec3 pw = (modelMatrix*vec4(position,1.)).xyz; float nv = abs(dot(normalize(mat3(modelMatrix)*normal), normalize(cameraPosition-pw))); v *= mix(vec3(.50,.40,.28), vec3(1.0,.93,.80), smoothstep(.0,.85,nv)) * .82;' : '') + ' gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec3 v; uniform vec3 cor; void main(){ gl_FragColor = vec4(v*cor, 1.); }' });
const vWN = 'varying vec3 vP, vN; void main(){ vec4 w = modelMatrix*vec4(position,1.); vP = w.xyz; vN = normalize(mat3(modelMatrix)*normal); gl_Position = projectionMatrix*viewMatrix*w; }';
export const vidro = (env, forca = 1) => new THREE.ShaderMaterial({ side: 2, transparent: true, depthWrite: false, premultipliedAlpha: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { env, dia: U.dia, forca: { value: forca }, cxa: VC.a, cxb: VC.b, cxp: VC.p, cxo: VC.o }, vertexShader: vWN, fragmentShader: `varying vec3 vP, vN; uniform samplerCube env; uniform float dia; uniform float forca, cxo; uniform vec3 cxa, cxb, cxp; void main(){ vec3 I = normalize(vP-cameraPosition), n = normalize(vN); if (dot(n,I) > 0.) n = -n; float F = .04+.96*pow(1.-max(dot(-I,n),0.),5.); F = min(F*1.15, 1.)*forca; vec3 r = reflect(I,n); if (cxo > .5) { vec3 m = max((cxb-vP)/r,(cxa-vP)/r); r = normalize(vP+r*max(min(min(m.x,m.y),m.z),0.)-cxp); } vec3 c = max(dia,.02)*textureLod(env, r, .0).rgb; gl_FragColor = vec4(min(c, vec3(12.))*F + vec3(.0004,.0006,.0005), F+.03); }` });
export const tela = () => new THREE.ShaderMaterial({ side: 2, transparent: true, depthWrite: false, uniforms: { luz: { value: .5 } }, vertexShader: vWN, fragmentShader: 'uniform float luz; void main(){ gl_FragColor = vec4(vec3(.062,.056,.048)*luz, .72); }' });
export const agua = env => new THREE.ShaderMaterial({ transparent: true, side: 2, uniforms: { env, dia: U.dia, tempo: U.tempo, solDir: U.solDir, solCor: U.solCor }, vertexShader: vWN, fragmentShader: `varying vec3 vP, vN; uniform samplerCube env; uniform float dia; uniform float tempo; uniform vec3 solDir, solCor;
  float h(vec2 p){ float t = tempo; return sin(p.x*3.1+t*1.1)*.30 + sin(p.y*3.7-t*.9+p.x*1.3)*.28 + sin((p.x+p.y)*6.3+t*1.7)*.12 + sin(p.x*11.-p.y*7.+t*2.3)*.06 + sin(p.y*17.+p.x*5.-t*2.9)*.03; }
  void main(){ vec2 p = vP.xz; float e = .02; vec3 n = normalize(vec3(-(h(p+vec2(e,0.))-h(p-vec2(e,0.)))/(2.*e)*.022, 1., -(h(p+vec2(0.,e))-h(p-vec2(0.,e)))/(2.*e)*.022)); vec3 I = normalize(vP-cameraPosition), R = reflect(I,n); R.y = abs(R.y);
  float F = .02+.98*pow(1.-max(dot(-I,n),0.),5.); vec3 c = min(max(dia,.02)*textureLod(env,R,.6).rgb, vec3(6.)); c += solCor*pow(max(dot(R,solDir),0.),900.)*3.; vec3 fundo = vec3(.05,.20,.22)*.9; float a = mix(.42, 1., F); gl_FragColor = vec4(mix(fundo, c, clamp(F/a, 0., 1.)), a); }` });
export const chamas = () => new THREE.ShaderMaterial({ side: 2, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { tempo: U.tempo, bx: { value: new THREE.Vector4() } }, vertexShader: 'varying vec3 vP; void main(){ vec4 w = modelMatrix*vec4(position,1.); vP = w.xyz; gl_Position = projectionMatrix*viewMatrix*w; }', fragmentShader: `varying vec3 vP; uniform float tempo; uniform vec4 bx;
  float hh(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453); } float n(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y); } float fb(vec2 p){ return n(p)*.5+n(p*2.1)*.27+n(p*4.3)*.15+n(p*8.9)*.08; }
  void main(){ float x = (vP.x-bx.x)/(bx.y-bx.x)*2.-1., y = (vP.y-bx.z)/(bx.w-bx.z); vec2 q = vec2(x*1.9+vP.z*5., y*1.5-tempo*1.15); float w = fb(q+vec2(fb(q*1.7+tempo*.2)*.7,0.)); float env = (1.-x*x)*(.62+.38*n(vec2(x*2.6+vP.z*9.,tempo*.8))); float f = smoothstep(.0,.55, w*1.45*env - y*.98 + .10*env)*smoothstep(0.,.07,y); f *= smoothstep(1.,.82,abs(x)); vec3 c = mix(vec3(.75,.09,.004), vec3(1.5,.52,.06), smoothstep(.1,.7,f)); c = mix(c, vec3(1.9,1.15,.42), smoothstep(.75,1.,f)*smoothstep(.55,.05,y)); gl_FragColor = vec4(c*f*.62, 1.); }` });
