"""Gera o modelo BIM elemento a elemento a partir de PROJECT_DATABASE/saida/bruto/*.json (fonte: Prairie v2) e das peças do modelo mestre.
Saída: PROJECT_DATABASE/saida/modelo.pkl (elementos + malhas). Uso: SCRIPTS/.venv/Scripts/python -X utf8 SCRIPTS/02_modelo.py"""
import json, math, os, re, sys, pickle, collections, numpy as np
from geo import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); J = lambda f: json.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/bruto', f+'.json'), encoding='utf8'))
B, ES, IN, ME = J('base'), J('estrutura'), J('instalacoes'), J('medicoes'); C = B['cotas']; T18 = math.tan(math.radians(C['PITCH'])); V2 = B['V2']; TE, TI = C['TE'], C['TI']
RES = json.load(open(os.path.join(R, 'PROJECT_DATABASE/fonte/_src/v2/instalacoes_resumo.json'), encoding='utf8'))
CORE, GAR, ENT = B['CORE'], B['GAR'], B['ENT']; Z1 = 3.0; OSB1 = 2.926; VT = 2.904; LT = -.114           # topo OSB p1, topo das vigotas, topo do ensoleiramento
sys.path.insert(0, os.path.join(R, 'PROJECT_DATABASE/fonte/_src')); sys.dont_write_bytecode = True; import lote
SALAS = [dict(r, fl='rc' if r['piso'] == 'r/c' else 'p1') for r in B['rooms']]
def sala(x, y, z):
    fl = 'p1' if z > 2.92 else 'rc'
    for r in SALAS:
        a, b, c, d = r['r']
        if r['fl'] == fl and r['t'] not in 'xo' and a <= x <= c and b <= y <= d: return r
    return next((r for r in SALAS if r['n'] == 'sala' and r['r'][0] <= x <= r['r'][2] and r['r'][1] <= y <= r['r'][3]), None) if fl == 'p1' and z < 5.9 else None
IDF = os.path.join(R, 'PROJECT_DATABASE/ids.json'); IDS = json.load(open(IDF, encoding='utf8')) if os.path.exists(IDF) else {}; CNT = collections.Counter(re.sub(r'-\d+$', '', i) for i in IDS.values())
E = []; VISTAS = set()
F_ARQ = 'cad/01–08 (Prairie v2)'; F_EST = 'Prairie_estrutura.dxf · Prairie_estudo_estabilidade.html'; F_INS = 'Prairie_instalacoes.dxf'; F_TER = 'Prairie_termica.html'; F_3D = 'preview3d/casa_prairie_v2.blend'; F_LOTE = '_src/lote.py · cad/01 implantação'
def el(chave, nome, ifc, disc, cat, mat, m, arts=(), act='', j=(0, 1), piso=None, div=None, fonte=F_ARQ, est='Confirmado', med=None, dim=None, cam='', obs='', cod=None, un='un', qty=None):
    """med: medida usada para repartir o custo dos artigos"""
    v, t = m.fim() if m is not None else (np.zeros((0, 3)), np.zeros((0, 3), int))
    pre = f'PRA-{disc}-{cod or cat[:3].upper()}'; pre = pre.translate(str.maketrans('ÁÀÃÂÉÊÍÓÕÔÚÇ', 'AAAAEEIOOOUC'))
    assert chave not in VISTAS, chave; VISTAS.add(chave)
    if chave not in IDS: CNT[pre] += 1; IDS[chave] = f'{pre}-{CNT[pre]:04d}'
    c = (v.min(0)+v.max(0))/2 if len(v) else (0, 0, 0); s = sala(*c) if len(v) and piso is None and div is None else None
    if piso is None: piso = 'P1' if c[2] > 2.95 else 'RC' if c[2] > -.12 else 'FUN'
    vol = m.vol if isinstance(m, M) else 0
    E.append(dict(id=IDS[chave], nome=nome, ifc=ifc, disc=disc, cat=cat, cam=cam or cat, mat=mat, piso=piso, div=div if div is not None else (s['label'] if s else ''), dim=dim or ([round(float(k), 3) for k in v.max(0)-v.min(0)] if len(v) else []), vol=round(vol, 4), un=un, qty=round(float(qty), 3) if qty is not None else 1,
        med=med if med is not None else (qty if qty is not None else 1), arts=list(arts), act=act, j=[round(j[0], 3), round(j[1], 3)], fonte=fonte, est=est, obs=obs, v=v, t=t, suave=getattr(m, 'suave', False), cx=getattr(m, 'cx', []), bar=getattr(m, 'bar', []))); return E[-1]
def frac(i, n, a=0., b=1.): return (a+(b-a)*i/n, a+(b-a)*(i+1)/n)
r_ = lambda p: sbox(*p)
# =============================================================== terreno e fundações
def emp(rc, d): return sbox(rc[0]-d, rc[1]-d, rc[2]+d, rc[3]+d)
GARS, COZN = B['GARS'], B['COZN']; GG = unary_union([r_(q) for q in GARS]+[r_(COZN)])                      # C10: garagem em L e avanço da cozinha sob o mesmo telhado
CORPOS = [('casa', r_(CORE), '2.2', '2.3', (0, .55)), ('garagem', GG.difference(r_(CORE)), '2.4', '2.4', (.55, .8)), ('entrada', r_(ENT).difference(r_(CORE)), '2.5', '2.5', (.8, 1))]
env = unary_union([emp(CORE, .15), GG.buffer(.15, join_style=2), emp(ENT, .15)]); usado = Polygon()
for n, p, a1, a2, j in CORPOS:
    q = p.buffer(.15, join_style=2).difference(usado); usado = usado.union(q); d = lambda k: (j[0]+(j[1]-j[0])*k[0], j[0]+(j[1]-j[0])*k[1])
    if n == 'casa': bordo = q.difference(q.buffer(-.4, join_style=2))
    else: bordo = q.intersection(env.difference(env.buffer(-.4, join_style=2)))
    for ch, nome, ifc, mat, z0, z1, g, art, jj, un, cod in (('lim', 'Betão de limpeza C12/15', 'IfcSlab', 'betao_limpo', -.566, -.466, q.buffer(.1, join_style=2).difference(usado.difference(q).buffer(.1, join_style=2)), '2.1', (0, .2), 'm³', 'LIM'), ('xps', 'XPS 300 kPa 100 mm sob a laje', 'IfcCovering', 'xps', -.4655, -.3655, q.difference(bordo), '2.10', (.2, .35), 'm²', 'XPS'),
        ('mem', 'Membrana impermeável e barreira de radão', 'IfcCovering', 'membrana', -.3655, -.364, q, '2.11', (.35, .45), 'm²', 'MEM'), ('laje', 'Ensoleiramento geral C30/37, 0,25 m', 'IfcSlab', 'betao', -.364, LT, q, a1, (.6, 1), 'm³', 'LAJ')):
        m = M().laje(g, z0, z1); el(f'fund/{ch}/{n}', f'{nome}: {n}', ifc, 'EST', 'Fundações', mat, m, (art, '2.8') if ch == 'laje' else (art,), 'fun', d(jj), 'FUN', '', F_EST, med=m.vol if un == 'm³' else g.area, un=un, qty=m.vol if un == 'm³' else g.area, cam='laje' if ch == 'laje' else 'sob a laje', cod=cod, obs='Dimensionamento preliminar do estudo de estabilidade; sem geotecnia, a validar por engenheiro.' if ch == 'laje' else '')
    for i, g in enumerate(polis(bordo)):
        m = M().laje(g, -.714, -.3661); el(f'fund/viga/{n}/{i}', f'Viga de bordadura 0,40×0,60: {n}', 'IfcFooting', 'EST', 'Fundações', 'betao', m, (a2, '2.8', '2.9'), 'fun', d((.45, .8)), 'FUN', '', F_EST, med=m.vol, un='m³', qty=m.vol, cam='vigas de bordadura', cod='VBO')
L = B['LAR']; b0 = B['LARP']['bloco']; t0 = ES['torre']; cx_, cy_ = (b0[0]+b0[2])/2, (b0[1]+b0[3])/2
m = M().box(cx_-t0['L']/2, cy_-t0['B']/2, -.864, cx_+t0['L']/2, cy_+t0['B']/2, -.3661); el('fund/lareira', 'Sapata engrossada sob a lareira (torre CV1)', 'IfcFooting', 'EST', 'Fundações', 'betao', m, ('2.6', '2.8'), 'fun', (.45, .7), 'FUN', '', F_EST, med=m.vol, un='m³', qty=m.vol, cam='sapatas', cod='SAP')
PX = [-1+.075, 5.42+.075, 12.52+.075, 17-.075]; PG = B['PERG']
for i, (x, y) in enumerate([(x, PG[3]-.075) for x in PX]+[(PX[0], 8.675), (PX[3], 8.675)]):
    m = M().box(x-.5, max(y-.5, 8.66), -1.15, x+.5, max(y-.5, 8.66)+1, -.25); el(f'fund/macico/{i}', f'Maciço da pérgola {i+1}', 'IfcFooting', 'EST', 'Fundações', 'betao', m, ('2.7', '2.8'), 'fun', (.7, .9), 'FUN', '', F_EST, med=.9, un='m³', qty=.9, cam='sapatas', cod='MAC', est='Confirmado' if i < 4 else 'Derivado')
m = M().tubo([(x, y, -.62) for x, y in list(env.buffer(.45, join_style=2).exterior.coords)], .055); el('fund/dreno', 'Dreno periférico Ø110 em brita', 'IfcPipeSegment', 'PLU', 'Pluviais', 'pluvial', m, ('2.12',), 'fun', (.1, .3), 'FUN', '', F_INS, med=1, un='m', qty=env.buffer(.45, join_style=2).exterior.length, est='Derivado', cam='enterrado', cod='DRE')
R_MUROS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(lote.__file__)), 'v2/estrutura_resumo.json'), encoding='utf8'))['muros']
def muro(n, r, alto):
    ax = 'h' if r[2]-r[0] > r[3]-r[1] else 'v'; a, b = (r[0], r[2]) if ax == 'h' else (r[1], r[3]); k = math.ceil((b-a)/5); tipo = 'MS1' if alto else 'MS2'; MU = R_MUROS['MS1' if alto else 'MS2']; esp, B_, hf, bt_ = MU['bf'], MU['B'], MU['hf'], MU['bt']; c = (r[1]+r[3])/2 if ax == 'h' else (r[0]+r[2])/2
    for i in range(k):
        u0, u1 = a+(b-a)*i/k, a+(b-a)*(i+1)/k; U = np.linspace(u0, u1, 6)
        P = [((u, c-.8), (u, c+.8)) if ax == 'h' else ((c-.8, u), (c+.8, u)) for u in U]; zz = [sorted((lote.ground(*p), lote.ground(*q))) for p, q in P]
        top = [max(z)+.12 for z in zz]; base = min(z[0] for z in zz)-.45; g = Polygon([(u0, base), (u1, base)]+[(u, t) for u, t in zip(U[::-1], top[::-1])]); m = M().parede(g, ax, c-esp/2, c+esp/2); act, j, arts = 'esc', frac(i, k, .45, 1), ('1.6', '1.7', '1.8', '1.9', '1.10')
        el(f'muro/{n}/{ax}{r[0]}/{i}', f'Muro de suporte {tipo}: {n}, troço {i+1}', 'IfcWall', 'EST', 'Muros de suporte', 'pedra', m, arts, act, j, 'EXT', '', F_EST+' · '+F_LOTE, med=m.vol, un='m³', qty=m.vol, cam='fuste', cod='MUR', dim=[round(u1-u0, 2), esp, round(max(top)-base, 2)], obs='Altura derivada de um terreno natural suave (hipótese das fotografias da rua); confirmar com topografia.', est='Derivado')
        s = -1 if (ax == 'h' and c < 0) or ax == 'v' else 1; at = esp/2+.45 if alto else B_-bt_-esp/2; q = (u0, c-at, u1, c-at+B_) if ax == 'h' else (c-at, u0, c-at+B_, u1); m = M().box(q[0], q[1], base-hf, q[2], q[3], base-.0005)      # tacão de 0,45 m: a sapata do muro Norte não passa o limite
        if alto: m.box(*((u0, c+esp/2-.4, base-hf-MU['dente'], u1, c+esp/2, base-hf-.0005) if ax == 'h' else (c+esp/2-.4, u0, base-hf-MU['dente'], c+esp/2, u1, base-hf-.0005)))
        el(f'muro/sap/{n}/{ax}{r[0]}/{i}', f'Sapata {B_:.2f}×{hf:.2f}: {n}, troço {i+1}'.replace('.', ','), 'IfcFooting', 'EST', 'Muros de suporte', 'betao', m, arts[:3], act, (max(.3, j[0]-.15), j[0]+.03), 'EXT', '', F_EST, med=m.vol, un='m³', qty=m.vol, cam='sapata', cod='MSA', est='Derivado')
for w in B['lote']['WALLS']: muro(w['n'], w['r'], not w.get('baixo'))
# =============================================================== paredes
EXTV = {(v[1], 'h' if v[2] in 'NS' else 'v', round(v[5], 3), round(v[3], 3)): (v[6], v[7]) for v in B['vaos']}
def alt(o, lv):
    k = (lv, o['ax'], round(o['c'], 3), round(o['a'], 3))
    if k in EXTV: return EXTV[k]
    return {'d': (0, C['DOOR_H']), 'gd': (0, C['GD_H']), 'w': (1.2, C['HEAD_W']) if o['c'] == -1.4 else (C['SILL_W'], C['HEAD_W'])}.get(o['k'], (0, 3.0 if o['ax'] == 'h' and o['c'] == 3.4 else 2.5))
def furos(ax, c, lv):
    base = lv*Z1; H = []
    for o in V2['ffo' if lv else 'gfo']:
        if o['ax'] == ax and abs(o['c']-c) < .02 and not (o['k'] == 'o' and c == 0): z0, z1 = alt(o, lv); H.append(sbox(o['a'], base+z0 if z0 else base-.2, o['b'], base+z1))
    return unary_union(H) if H else Polygon()
def camadas(ch, nome, ax, c, pol, CAM, lv, j, passo=.6, perfil=(.15, .05, .002), eixo=0., corpo='', orient=1, fr=True):
    """CAM: [(id, nome, material, d0, d1, artigos, atividade, camada)] distâncias ao eixo, positivas para fora"""
    P = 'P1' if lv else 'RC'
    for cid, cn, mat, d0, d1, arts, act, cam in CAM:
        g = pol(d0, d1) if callable(pol) else pol; m = M().parede(g, ax, c+orient*d0, c+orient*d1)
        if len(m.v): el(f'{ch}/{cid}', f'{nome} · {cn}', 'IfcWall' if cid in ('osb', 'la') else 'IfcCovering', 'ARQ', 'Paredes exteriores' if 'ext' in ch else 'Paredes interiores', mat, m, arts, act, j, P, corpo, F_ARQ+' · '+F_TER, med=g.area, un='m²', qty=g.area, cam=cam, cod='PE' if 'ext' in ch else 'PI', dim=[round(g.bounds[2]-g.bounds[0], 3), round(abs(d1-d0), 4), round(g.bounds[3]-g.bounds[1], 3)])
    if not fr: return
    g = pol(-.07, .08) if callable(pol) else pol; u0, w0, u1, w1 = g.bounds; h, b, e = perfil; m = M(); K = 0; us = list(np.arange(u0+.025, u1-.02, passo))+[u1-.025]
    for q in polis(g):
        for hole in list(polis(q.envelope.difference(q))): us += [hole.bounds[0]-.025, hole.bounds[2]+.025]
    us = sorted(us); us = [u for i, u in enumerate(us) if i == 0 or u-us[i-1] > .045]
    pt = (lambda u, z: (u, c+orient*eixo, z)) if ax == 'h' else (lambda u, z: (c+orient*eixo, u, z))
    for u in us:
        s = g.intersection(LineString([(u, w0-1), (u, w1+1)]))
        for l in getattr(s, 'geoms', [s]):
            if l.is_empty or l.length < .12: continue
            zs = [p[1] for p in l.coords]; a, z = min(zs), max(zs); K += 1
            if ax == 'h': X = m.v; m.box(u-b/2, c+orient*eixo-h/2, a, u-b/2+e, c+orient*eixo+h/2, z); m.box(u-b/2, c+orient*eixo-h/2, a, u+b/2, c+orient*eixo-h/2+e, z); m.box(u-b/2, c+orient*eixo+h/2-e, a, u+b/2, c+orient*eixo+h/2, z)
            else: y = c+orient*eixo; m.box(y-h/2, u-b/2, a, y+h/2, u-b/2+e, z); m.box(y-h/2, u-b/2, a, y-h/2+e, u+b/2, z); m.box(y+h/2-e, u-b/2, a, y+h/2, u+b/2, z)
    for q in polis(g):                                                  # guias inferior, superior, peitoris e vergas
        for ring in (q.exterior, *q.interiors):
            cc = list(ring.coords)
            for (a, za), (d, zb) in zip(cc, cc[1:]):
                if abs(za-zb) < 1e-6 and abs(a-d) > .1:
                    s = 1 if q.contains(LineString([(a, za), (d, zb)]).interpolate(.5, normalized=True).buffer(.02).centroid) or q.buffer(1e-9).contains(sbox((a+d)/2-.01, za, (a+d)/2+.01, za+.02)) else -1; y = c+orient*eixo; a, d = sorted((a, d))
                    (m.box(a, y-h/2-.001, za, d, y+h/2+.001, za+s*e) if ax == 'h' else m.box(y-h/2-.001, a, za, y+h/2+.001, d, za+s*e)); 
                    for sg in (-1, 1): yy = y+sg*(h/2+.001); (m.box(a, yy, za, d, yy+sg*e, za+s*b) if ax == 'h' else m.box(yy, a, za, yy+sg*e, d, za+s*b))
    ext = h > .1; el(f'{ch}/lsf', f'{nome} · painel LSF {"C150×50×15×2,0 @0,60" if ext else "C75×50×10×1,5 @0,40"} ({K} montantes)', 'IfcElementAssembly', 'EST', 'LSF paredes', 'lsf', m, ('3.3', '3.7', '3.8', '3.25') if ext else ('3.4', '3.8'), 'lsf', j, P, corpo, F_EST, med=m.vol, un='kg', qty=m.vol*7850, cam='paredes P1' if lv else 'paredes RC', cod='LSF', obs='Montantes nos eixos regulares; posição exata a fixar nos desenhos de fabrico.', est='Derivado')
def ext_cam(brick, garagem=False, ei=False):
    A = [('gc', '2 × gesso cartonado 12,5', 'gesso', -.15, -.125, ('5.3', '8.6'), 'gc', 'acabamento interior'), ('cx', 'Caixa técnica 40 mm com lã', 'la', -.125, -.085, ('5.3',), 'gc', 'caixa técnica'), ('bv', 'Barreira de vapor estanque', 'barreira', -.085, -.0848, ('5.2',), 'mem', 'barreira de vapor')] if not garagem else [('gc', 'Gesso cartonado', 'gesso', -.11, -.085, ('5.7',), 'gc', 'acabamento interior')]
    A += [('la', 'Lã mineral 150 mm (λ 0,035)', 'la', -.0648, .065, ('5.1',) if not garagem else (), 'mem', 'isolamento')]
    if ei: return A+[('osb', 'OSB/3 12 mm', 'osb', .065, .077, ('3.22',), 'lsf', 'contraventamento'), ('ei', '2 × gesso tipo F (EI 60)', 'gesso', .077, .102, ('5.7',), 'gc', 'acabamento interior')]
    A += [('osb', 'OSB/3 12 mm (contraventamento)', 'osb', .065, .077, ('3.22',), 'lsf', 'contraventamento'), ('eps', 'ETICS EPS grafite 80 mm', 'eps', .077, .157, ('4.1',), 'eti', 'isolamento exterior')]
    return A+[('fin', 'Plaqueta de tijolo «romano» 20 mm', 'tijolo', .157, .177, ('4.2', '4.4'), 'eti', 'acabamento exterior') if brick else ('fin', 'Reboco acrílico cor areia 8 mm', 'reboco', .157, .165, ('4.3',), 'eti', 'acabamento exterior')]
def lado(rc, qual, d0, d1):
    """extensão em u do lado: os lados N/S vão até à face da camada; E/O ficam entre eles"""
    e, i = max(d0, d1), min(d0, d1)
    return (rc[0]-e, rc[2]+e) if qual in 'NS' else (rc[1]-i, rc[3]+i)
LADOS = dict(N=('h', 1, -1), S=('h', 3, 1), O=('v', 0, -1), E=('v', 2, 1)); NL = dict(N='Norte', S='Sul', O='Poente', E='Nascente')
for lv in (0, 1):
    for i, q in enumerate('NESO'):
        ax, k, s = LADOS[q]; c = CORE[k]; H = furos(ax, c, lv); z0, z1 = (LT, 2.915) if not lv else (2.915, 5.86)
        if q == 'N': H = H.union(sbox(5.55, -1, 12.45, C['ENT_Z1']))
        if q == 'N' and not lv: H = H.union(sbox(-.85, -1, 2.89, 3.0))                 # cozinha aberta sob a viga V7
        if q == 'S': H = H.union(sbox(6.0, -.2, 12.2, C['SALA_GLASS_TOP']))
        def pol(d0, d1, corta=None): a, b = lado(CORE, q, d0, d1); g = sbox(a, z0, b, z1).difference(H); return g.difference(corta) if corta is not None else g.intersection(sbox(-99, -9, 99, 99))
        gar = sbox(2.88 if not lv else -9, -9, 5.4, 3.0)
        if q == 'N':
            camadas(f'ext/{lv}/{q}', f'Parede exterior {NL[q]}, {"piso 1" if lv else "r/c"}', ax, c, lambda a, b: pol(a, b, gar), ext_cam(not lv), lv, frac(i, 4, .1 if not lv else .5, .4 if not lv else .7), orient=s, eixo=0)
            if not lv: camadas(f'ext/{lv}/{q}g', 'Parede casa–garagem EI 60, r/c', ax, c, lambda a, b: pol(a, b).intersection(gar), ext_cam(0, ei=True), lv, (.1, .2), orient=s, eixo=0)
        else: camadas(f'ext/{lv}/{q}', f'Parede exterior {NL[q]}, {"piso 1" if lv else "r/c"}', ax, c, pol, ext_cam(not lv), lv, frac(i, 4, .1 if not lv else .5, .4 if not lv else .7), orient=s, eixo=0)
zu = lambda y: C['ENT_Z0']+(y+2.35)*T18
def ent_pol(q):
    def f(d0, d1):
        a, b = (ENT[0]+.18, ENT[2]+max(d0, d1)) if q == 'N' else (ENT[1]-min(d0, d1), -.178); g = sbox(a, LT, b, zu(-2.35)-.02) if q == 'N' else Polygon([(a, LT), (b, LT), (b, zu(b)-.02), (a, zu(a)-.02)]); return g.difference(furos(*(('h', -2.2) if q == 'N' else ('v', 12.6)), 0) if q == 'N' else Polygon())
    return f
camadas('ext/ent/N', 'Parede exterior Norte da entrada', 'h', -2.2, ent_pol('N'), ext_cam(1), 0, (.35, .42), orient=-1); camadas('ext/ent/E', 'Parede exterior Nascente da entrada', 'v', 12.6, ent_pol('E'), ext_cam(1), 0, (.35, .42), orient=1)
for q in 'NOE':
    ax, k, s = LADOS[q]; c = GAR[k]
    def pg(d0, d1): a, b = lado(GAR, q, d0, d1); b = min(b, B['YG']+.177 if q == 'O' else -.178) if q != 'N' else b; return sbox(a, LT, b, 2.96).difference(furos(ax, c, 0))
    camadas(f'ext/gar/{q}', f'Parede exterior {NL[q]} da garagem', ax, c, (lambda a, b: pg(a, b).difference(sbox(-2.02, -9, 9, 9))) if q == 'E' else pg, ext_cam(1, garagem=True), 0, (.36, .46), orient=s, corpo='Garagem 2 carros')
    if q == 'E': camadas('ext/gar/Ee', 'Parede garagem–entrada EI 60', ax, c, lambda a, b: pg(a, b).intersection(sbox(-2.02, -9, 9, 9)), ext_cam(1, ei=True)[1:], 0, (.36, .46), orient=-1)
YG = B['YG']; XK = COZN[2]
camadas('ext/gar/S', 'Parede cozinha–garagem EI 60, Norte', 'h', YG, sbox(-1.177, LT, XK+.15, 2.96).difference(furos('h', YG, 0)), ext_cam(1, ei=True), 0, (.36, .46), orient=-1)
camadas('ext/coz/E', 'Parede cozinha–garagem EI 60, Nascente', 'v', XK, sbox(YG+.15, LT, -.15, 2.96), ext_cam(1, ei=True), 0, (.36, .46), orient=1)
camadas('ext/coz/O', 'Parede exterior Poente da cozinha', 'v', COZN[0], sbox(YG+.103, LT, -.178, 2.96).difference(furos('v', COZN[0], 0)), ext_cam(1), 0, (.36, .46), orient=-1)
INTC = [('ga', '2 × gesso cartonado (face A)', 'gesso', -.06, -.035, ('5.4', '8.6'), 'gc', 'acabamento interior'), ('la', 'Lã mineral 70 mm', 'la', -.0348, .0348, ('5.4',), 'mem', 'isolamento'), ('gb', '2 × gesso cartonado (face B)', 'gesso', .035, .06, ('5.4', '8.6'), 'gc', 'acabamento interior')]
def lin(rooms): return unary_union([LineString([(a, b), (c, d)]) for r in rooms for x0, y0, x1, y1 in [r['r']] for a, b, c, d in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x0, y1, x1, y1), (x0, y0, x0, y1))])
crb = unary_union([r_(CORE).exterior, r_(ENT).exterior, r_(COZN).exterior, *[r_(q).exterior for q in GARS]]).buffer(.02)
L0 = lin([r for r in V2['gf'] if r['t'] not in 'xog']).difference(crb); L1 = lin([r for r in V2['ff'] if r['t'] not in 'xo']).union(LineString([(5.6, 0), (5.6, 8.4)])).union(LineString([(12.6, 0), (12.6, 8.4)])).difference(crb).difference(unary_union([sbox(5.6, 1.48, 12.6, 1.52), sbox(5.6, 3.38, 12.6, 3.42)]))
from shapely.ops import linemerge
for lv, L_ in ((0, L0), (1, L1)):
    S = linhas(linemerge(L_) if L_.geom_type != 'LineString' else L_); S = [s for s in S if s[3]-s[2] > .15]
    for i, (ax, c, a, b) in enumerate(S):
        full = ax == 'v' and c in (5.6, 12.6); z0, z1 = (LT, 2.915 if full else 2.65) if not lv else (2.915 if full else OSB1, 5.65); e = .06; a2, b2 = (a-(-.13 if abs(a-(CORE[1] if ax == 'v' else CORE[0])) < .05 else (e if ax == 'h' and False else -.06)), b+(-.13 if abs(b-(CORE[3] if ax == 'v' else CORE[2])) < .05 else -.06))
        if ax == 'v': a2, b2 = max(a2, a+.13 if a < .05 else a+.0), min(b2, b-.13 if b > 8.3 else b)
        g = sbox(a2, z0, b2, z1).difference(furos(ax, c, lv)); nm = {r['label'] for r in V2['ff' if lv else 'gf'] if r['t'] not in 'xo' and ((ax == 'h' and min(abs(r['r'][1]-c), abs(r['r'][3]-c)) < .03 and r['r'][0] < b-.1 and r['r'][2] > a+.1) or (ax == 'v' and min(abs(r['r'][0]-c), abs(r['r'][2]-c)) < .03 and r['r'][1] < b-.1 and r['r'][3] > a+.1))}
        if g.area > .1: camadas(f'int/{lv}/{ax}{c}/{a:.2f}', f'Divisória {" / ".join(sorted(nm))}', ax, c, g, INTC, lv, frac(i, len(S), .3 if not lv else .65, .4 if not lv else .75), passo=.4, perfil=(.07, .05, .0015), corpo=' / '.join(sorted(nm)))
# =============================================================== estrutura: aço, vigotas, asnas
AR = lambda s: {'HEA': '3.14', 'HEB': '3.10'}.get(s, '3.14'); PERF = {'HEA 260': (.26, .25, .0075, .0125, '3.9'), 'HEA 220': (.21, .22, .007, .011, '3.13'), 'HEB 220': (.22, .22, .0095, .016, '3.10'), 'HEA 120': (.12, .114, .005, .008, '3.11'), 'HEA 100': (.1, .096, .005, .008, '3.12'), 'HEA 140': (.14, .133, .0055, .0085, '3.14'), 'IPE 360': (.17, .36, .008, .0127, '3.15'), 'IPE 220': (.11, .22, .0059, .0092, '3.16')}
Q = {q[0]: q for q in ES['quadro']}; ZV = dict(V1=5.65, V5=5.65, V2b=VT, V2a=VT, V3=2.654, V4=2.654, V6=2.654, V7=VT, VS1=VT, VS2=2.8, VP1=2.62, VS3=5.86, VS4=5.86)
for v in ES['vigas']+ES['vigasC']:
    p = PERF.get(v['perfil']); zt = ZV[v['n']]; h = v['dim']['h']/1000; w = p[0] if p else .156; m = M().barra((*v['a'], zt-h/2), (*v['b'], zt-h/2), w, h, ('I', p[2], p[3]) if p else None); L_ = math.dist(v['a'], v['b'])
    el(f'viga/{v["n"]}', f'{v["n"]} · {Q.get(v["n"], ["", v["n"]])[1]} · {v["perfil"]}', 'IfcBeam', 'EST', 'Aço laminado' if p else 'LSF vergas', 'aco' if p else 'lsf', m, (p[4], '3.21') if p else ('3.7',), 'lsf', (.05, .12) if zt < 3 else (.42, .5), 'RC' if zt < 3 else 'P1', '', F_EST, med=v['dim']['mass']*L_, un='kg', qty=v['dim']['mass']*L_, cam='vigas', cod='VIG', dim=[round(L_, 2), w, h], obs='Cota derivada das cotas de teto.' if v['n'] not in ('V1', 'V5') else '')
for i, (n, x, y) in enumerate(ES['pilares']):
    k = {'PC1': ('HEB 220', VT-.36), 'PC2': ('HEB 220', VT-.36), 'P1': ('HEA 140', 5.40), 'P2': ('HEA 140', 5.40), 'P3': ('HEA 140', 5.40), 'P4': ('HEA 140', 5.40)}.get(n)
    if k: p = PERF[k[0]]; mass = {'HEB 220': 71.5, 'HEA 140': 24.7}[k[0]]; z1 = k[1]; m = M(); w, h, tw, tf = p[:4]; m.box(x-tw/2, y-h/2+tf, LT, x+tw/2, y+h/2-tf, z1); m.box(x-w/2, y-h/2, LT, x+w/2, y-h/2+tf, z1); m.box(x-w/2, y+h/2-tf, LT, x+w/2, y+h/2, z1); art, nm = p[4], k[0]
    else: s = {'SHS80': .08, 'SHS100': .1, 'CV1': .1}[n]; nm = {'SHS80': 'SHS 80×80×5', 'SHS100': 'SHS 100×100×5', 'CV1': 'SHS 100×100×5'}[n]; z1 = {'CV1': LT+t0['h']+.0, 'SHS100': 2.40}.get(n, 1.17 if y < 0 else 2.654); mass = {.08: 11.6, .1: 14.7}[s]; m = M().box(x-s/2, y-s/2, LT, x+s/2, y+s/2, z1); art = '3.20' if n == 'CV1' else '3.19'
    if k is None or True: m.box(x-.15, y-.15, LT, x+.15, y+.15, LT+.015)
    el(f'pilar/{i}/{n}', f'Pilar {n} · {nm}', 'IfcColumn', 'EST', 'Aço laminado', 'aco', m, (art, '3.21'), 'lsf', (.0, .06), 'RC', '', F_EST, med=mass*(z1-LT), un='kg', qty=mass*(z1-LT), cam='torre da lareira' if n == 'CV1' else 'pilares', cod='PIL', dim=[round(z1-LT, 2)], est='Confirmado' if k or n == 'CV1' else 'Derivado')
P_ = L['pilares']; m = M(); zt = LT+t0['h']
for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)): m.barra((*P_[a], zt-.05), (*P_[b], zt-.05), .1, .1)
ZF = 1.22                                                          # lareira de quatro faces (26/12/2026): nada cruza a câmara de fogo; travessa e cruz só acima dela
for a, b in ((0, 1), (2, 3), (0, 2), (1, 3)): m.barra((*P_[a], ZF), (*P_[b], ZF), .08, .08); m.barra((*P_[a], ZF+.06), (*P_[b], zt-.12), .008, .08); m.barra((*P_[b], ZF+.06), (*P_[a], zt-.12), .008, .08)
el('torre/travessas', 'Torre CV1 · travessas e cruzes 80×8 só acima do fogo (proposta por calcular)', 'IfcMember', 'EST', 'Aço laminado', 'aco', m, ('3.20', '3.21'), 'lsf', (.06, .1), 'RC', '', F_EST, med=140, un='kg', qty=140, cam='torre da lareira', cod='CTV', est='Proposto', obs='Alteração pedida a 26/12/2026: lareira visível dos quatro lados. O projeto tem a cruz de Santo André de alto a baixo em y = 4,28, que taparia o vidro. Aqui sobe para cima do fogo e os pilares trabalham à flexão em baixo. Tem de ser recalculado e assinado pelo engenheiro de estruturas.')
e2 = B['ESC2']; Rz = 3.0/17
for i, x in enumerate((e2[0]+.12, e2[2]-.12)): m = M().barra((x, e2[1], 7*Rz-.12), (x, e2[3]+.02, 16*Rz-.10), .05, .15); el(f'escada/perna/{i}', f'Perna da escada ES1 {i+1} · RHS 150×50×4', 'IfcMember', 'EST', 'Aço laminado', 'aco', m, ('3.17', '3.21'), 'lsf', (.1, .14), 'RC', 'Hall', F_EST, med=1, cam='escada', cod='ESC')
for i, x in enumerate((7.55, 9.10, 10.65)): m = M().box(x-.05, 8.24, LT, x+.05, 8.34, 5.40); el(f'mv/{i}', f'Montante de vento MV1 {i+1} · RHS 150×100×5', 'IfcMember', 'EST', 'Aço laminado', 'aco', m, ('3.18', '3.21'), 'lsf', (.5, .53), 'RC', 'Sala (pé-direito duplo)', F_EST, med=1, cam='pilares', cod='MVE', est='Derivado', obs='Número (3) deduzido da massa do mapa de quantidades (305 kg); posição estimada.')
for i, (a, b) in enumerate(ES['vigotas']):
    ns = a[0] == b[0]; t = ('VL1', .0025, .075) if ns and a[1] > 3 else ('VL2', .002, .05) if ns and a[0] < 5.6 else ('VL3', .002, .05) if not ns else ('VP', .002, .05); L_ = math.dist(a, b); m = M().barra((*a, VT-.125), (*b, VT-.125), t[2], .248, ('C', t[1]))
    el(f'vigota/{i}', f'Vigota {t[0]} · C250×{"75×20×2,5" if t[0] == "VL1" else "50×15×2,0"}, L = {L_:.2f} m'.replace('.', ','), 'IfcBeam', 'EST', 'LSF pavimento', 'lsf', m, ('3.1',), 'lsf', frac(i, len(ES['vigotas']), .4, .5), 'RC', '', F_EST, med=m.vol, un='kg', qty=m.vol*7850, cam='vigotas do piso 1', cod='VGT', dim=[round(L_, 2), t[2], .25])
def asna(ch, nome, eixo, u, a, b, za, zb, topo, passo, art, j, cam, n=1, act='lsf', fonte=F_EST, est='Confirmado'):
    """asna no plano u = const, entre a e b; topo(s) cota do banzo superior; za/zb = apoios"""
    p = (lambda s, z: (u, s, z)) if eixo == 'x' else (lambda s, z: (s, u, z)); m = M(); w = .05*n; S = sorted({a, b, (a+b)/2, *[x for x in (za, zb) if a < x < b]}|{round(s, 3) for s in np.linspace(a, b, 60)}); base = topo('b')
    pts = [(s, topo(s)-.12) for s in S]; k = [pts[0]]
    for q in pts[1:-1]:
        if abs((q[1]-k[-1][1])-(pts[-1][1]-k[-1][1])*0) >= 0: k.append(q)
    k.append(pts[-1]); K = [k[0]]
    for i in range(1, len(k)-1):
        if abs((k[i][1]-K[-1][1])*(k[i+1][0]-k[i][0])-(k[i+1][1]-k[i][1])*(k[i][0]-K[-1][0])) > 1e-5: K.append(k[i])
    K.append(k[-1]); [m.barra(p(*q), p(*r), w, .09, ('C', .0012)) for q, r in zip(K, K[1:])]; m.barra(p(za, base+.045), p(zb, base+.045), w, .09, ('C', .0012)); N = max(2, round((zb-za)/passo/2)*2); g = [za+(zb-za)*i/N for i in range(N+1)]
    for i in range(N):
        q, r = (g[i], base+.09), (g[i+1], topo(g[i+1])-.16)
        if i % 2: q, r = (g[i], topo(g[i])-.16), (g[i+1], base+.09)
        if abs(q[1]-r[1]) > .05: m.barra(p(*q), p(*r), w*.8, .06, ('C', .0012))
    el(ch, nome, 'IfcElementAssembly', 'EST', 'LSF cobertura', 'lsf', m, (art,), act, j, 'COB', '', fonte, med=m.vol, un='kg', qty=m.vol*7850, cam=cam, cod='ASN', est=est)
cx0, cy0, cx1, cy1 = CORE[0]-1.3, CORE[1]-1.3, CORE[2]+1.3, CORE[3]+1.3; ze = C['EAVE']; zc = lambda x, y: ze+min(x-cx0, cx1-x, y-cy0, cy1-y)*T18
xs = [a[0][0] for a in ES['asnas']]; X = sorted(set([round(x, 3) for x in xs]+[3.2, 12.8]+[round(-1.0+.6*i, 3) for i in range(7)]+[round(13.4+.6*i, 3) for i in range(7)]))
for i, x in enumerate(X):
    ms = x in (3.2, 12.8); cor = round(x, 3) in {round(q, 3) for q in xs}; asna(f'asna/{x}', 'Asna mestra do rincão AS2 (3 × C90)' if ms else 'Asna corrente AS1 · C90×50×15×1,2' if cor else 'Asna de rincão truncada · C90', 'x', x, cy0+.05, cy1-.05, 0, 8.4, lambda s, x=x: ze+.0 if s == 'b' else zc(x, s), .9, '3.2', frac(i, len(X), .75, .95), 'asnas', 3 if ms else 1, est='Confirmado' if ms or cor else 'Derivado')
gx0, gy0, gx1, gy1 = GAR[0]-1, GAR[1]-1, GAR[2]+1, -.15; zg = lambda x, y: 3.0+min(x-gx0, gx1-x, y-gy0, gy1-y)*T18; NG = 14
for i in range(NG):
    y = -8.7+i*.6; asna(f'asnag/{i}', 'Asna da garagem AS3 · C90, vão 6,8 m', 'y', y, gx0+.05, (5.5 if y > -3.6 else gx1-.05), -1.4, 5.4, lambda s, y=y: 2.98 if s == 'b' else zg(s, y), .85, '3.2', frac(i, NG, .85, .97), 'asnas da garagem', est='Derivado')
zt = lambda y: 4.615+(y+.15)*T18
for i in range(12): x = 5.72+i*.62; m = M().barra((x, -3.45, zt(-3.45)-.11), (x, -.2, zt(-.2)-.11), .05, .15, ('C', .0015)); el(f'madre/{i}', f'Madre da cobertura da entrada CB1 {i+1} · C150×50×15×1,5', 'IfcBeam', 'EST', 'LSF cobertura', 'lsf', m, ('3.5',), 'lsf', frac(i, 12, .9, .98), 'COB', 'Entrada', F_EST, med=1, un='kg', qty=m.vol*7850, cam='madres da entrada', cod='MAD', est='Derivado')
m = M(); bb = b0
for x in np.arange(bb[0]+.03, bb[2], .4):
    for y in (bb[1]+.045, bb[3]-.045): m.box(x-.025, y-.035, LT if x < bb[0]+.34 or x > bb[2]-.34 else 1.1, x-.0235, y+.035, 5.6); m.box(x-.025, y-.035, 1.1, x+.025, y-.0335, 5.6)
el('lareira/lsf', 'Peito da lareira · LSF C75 @0,40', 'IfcElementAssembly', 'EST', 'LSF paredes', 'lsf', m, ('3.6',), 'lsf', (.55, .6), 'RC', 'Sala (pé-direito duplo)', F_EST, med=1, un='kg', qty=m.vol*7850, cam='torre da lareira', cod='LSF', est='Proposto', obs='Adaptado à lareira de quatro faces.')
# =============================================================== pavimentos e tetos
vao = sbox(ENT[0], -9, 12.6, 1.5).union(r_(B['VAZIO'])); piso1 = r_(CORE).buffer(-.0, join_style=2).difference(sbox(5.6, -1, 12.6, 1.5)).difference(r_(B['VAZIO'])); BL = [('poente', sbox(-1, 0, 5.6, 8.4)), ('nascente', sbox(12.6, 0, 17, 8.4)), ('passadiço', sbox(5.6, 1.5, 12.6, 3.4))]
CT = unary_union([sbox(*k['b']) for k in IN['CT'].values() if 'p1' in k['fl']])
for i, (n, p) in enumerate(BL):
    q = p.buffer(.06 if n != 'passadiço' else 0, join_style=2).difference(CT)
    m = M().laje(q, VT, OSB1); el(f'p1/osb/{n}', f'OSB/3 22 mm do piso 1: bloco {n}', 'IfcSlab', 'EST', 'LSF pavimento', 'osb', m, ('3.23',), 'lsf', frac(i, 3, .48, .55), 'RC', '', F_EST, med=q.area, un='m²', qty=q.area, cam='diafragma do piso 1', cod='OSB')
    m = M().laje(p.buffer(-.1, join_style=2).difference(CT), 2.66, 2.76); el(f'p1/la/{n}', f'Lã mineral 100 mm entre vigotas: bloco {n}', 'IfcCovering', 'ARQ', 'Pavimentos', 'la', m, ('5.9',), 'mem', (.1+.2*i, .3+.2*i), 'RC', '', F_ARQ, med=p.area, un='m²', qty=p.area, cam='isolamento', cod='PAV')
OAK = {'hall', 'cor', 'jan', 'janr', 'sala', 'esc', 'ent', 'q2', 'q3', 'corw', 'pas', 'clo', 'mst', 'roup'}
def util(r):
    x0, y0, x1, y1 = r['r']; o = lambda c, e: .15 if any(abs(c-k) < .01 for k in e) else .06
    a = [x0+o(x0, (CORE[0], GAR[0])), y0+o(y0, (0, -8.8, -2.0, -2.2)), x1-o(x1, (17, 12.6 if r['n'] == 'ent' else 99)), y1-o(y1, (8.4,))]
    if r['n'] == 'ent': a[3] = .15 if False else 0; a[0] = 5.55
    if r['n'] == 'hall': a[1] = 0
    if r['n'] in ('hall', 'sala'): pass
    if r['n'] == 'gar': a = [-1.25, -8.65, 5.25, YG-.15]
    if r['n'] == 'garr': a = [XK+.15, YG-.15, 5.25, -.15]
    if r['n'] == 'coz': return sbox(*a).difference(sbox(XK-.15, YG, XK+1, 0))
    if r['n'] == 'pas': a[1], a[3] = y0, y1
    if r['n'] == 'hall': a[3] = 3.4
    if r['n'] == 'sala': a[1] = 3.4
    return sbox(*a)
PR = {(l['fl'], l['k']): l for l in RES['piso_radiante']['linhas']}; FORRO = {'sala', 'hall', 'mst', 'pas'}; TEC = {'cor', 'desp', 'iss', 'arr'}
esc_f = unary_union([r_(B['ESC1']), r_(B['ESCP']), r_(B['ESC2'])]); lar_f = r_(bb)
rs = [r for r in SALAS if r['t'] not in 'xo']; N_ = len(rs)
for i, r in enumerate(rs):
    g = util(r).difference(CT if r['fl'] == 'p1' else Polygon()); p1 = r['fl'] == 'p1'; z = Z1 if p1 else 0.; P = 'P1' if p1 else 'RC'; lb = r['label']; k = r['n']; j = frac(i, N_)
    if k in ('gar', 'garr'):
        m = M().laje(g, LT+.0005, -.005); el(f'pav/{k}', 'Pavimento da garagem: betonilha afagada com endurecedor', 'IfcCovering', 'ARQ', 'Pavimentos', 'betao_liso', m, ('8.5',), 'bet', (.8, 1), P, lb, med=g.area, un='m²', qty=g.area, cam='revestimento de piso', cod='PAV')
        m = M().laje(g, 2.75, 2.775); el(f'teto/{k}', 'Teto da garagem: 2 × gesso tipo F (EI 60)', 'IfcCovering', 'ARQ', 'Tetos', 'gesso', m, ('5.7', '8.6'), 'gc', (.8, .9), P, lb, med=g.area, un='m²', qty=g.area, cam='tetos', cod='TET'); m = M().laje(g, 2.80, 2.90); el(f'teto/{k}la', 'Lã mineral 100 mm no teto da garagem', 'IfcCovering', 'ARQ', 'Tetos', 'la', m, ('6.2',), 'mem', (.8, .9), P, lb, med=g.area, un='m²', qty=g.area, cam='isolamento', cod='TET'); continue
    gl = g if p1 else g.difference(lar_f)
    if not p1: m = M().laje(gl, LT, -.084); el(f'pav/eps/{k}', f'EPS 30 base do piso radiante: {lb}', 'IfcCovering', 'ARQ', 'Pavimentos', 'eps', m, ('8.1',), 'bet', frac(i, N_, 0, .2), P, lb, med=0, un='m²', qty=gl.area, cam='isolamento', cod='PAV')
    else: m = M().laje(gl, OSB1, 2.946); el(f'pav/imp/{k}', f'Lã de rocha de impacto 20: {lb}', 'IfcCovering', 'ARQ', 'Pavimentos', 'la', m, ('8.1',), 'bet', frac(i, N_, 0, .2), P, lb, med=0, un='m²', qty=gl.area, cam='isolamento', cod='PAV')
    m = M().laje(gl, z-.054 if p1 else z-.084, z-.014); el(f'pav/bet/{r["fl"]}/{k}', f'{"Betonilha de anidrite 40" if p1 else "Betonilha 70"} mm: {lb}', 'IfcCovering', 'ARQ', 'Pavimentos', 'betonilha', m, ('8.1',), 'bet', frac(i, N_, .4, .7), P, lb, med=gl.area, un='m²', qty=gl.area, cam='betonilha', cod='PAV')
    oak = k in OAK; m = M().laje(gl.difference(esc_f if not p1 and k == 'ent' and False else Polygon()), z-.0139, z); el(f'pav/rev/{r["fl"]}/{k}', f'{"Soalho de carvalho 14 mm" if oak else "Grés porcelânico 60×120"}: {lb}', 'IfcCovering', 'ARQ', 'Pavimentos', 'carvalho' if oak else 'gres', m, ('8.2' if oak else '8.3', '8.7'), 'aca', frac(i, N_, .25, .6), P, lb, med=gl.area, un='m²', qty=gl.area, cam='revestimento de piso', cod='PAV', dim=[round(gl.bounds[2]-gl.bounds[0], 3), round(gl.bounds[3]-gl.bounds[1], 3), .014])
    zt_ = C['CEIL_P1'] if p1 and k != 'pas' else C['CEIL_TEC'] if k in TEC else C['CEIL_RC']; m = None; fr = 'forro' if k == 'mst' else 'gesso'
    if k == 'ent': gg = g; m = M().incl(gg, lambda x, y: zu(y), lambda x, y: zu(y)+.025); fr = 'forro'; ar = gg.area/math.cos(math.radians(18))
    elif k == 'sala': gg = sbox(5.66, .15, 12.54, 8.25); m = M().laje(gg.difference(lar_f), C['CEIL_P1'], C['CEIL_P1']+.025); fr = 'forro'; ar = gg.area
    elif k == 'pas': continue
    elif k == 'hall': gg = sbox(5.66, 1.6, 12.54, 3.3); m = M().laje(gg, C['CEIL_TEC'], C['CEIL_TEC']+.025); ar = gg.area
    else: m = M().laje(g, zt_, zt_+.025); ar = g.area
    el(f'teto/{r["fl"]}/{k}', f'{"Teto em ripado de cedro sobre gesso" if fr == "forro" else "Teto 2 × gesso cartonado em perfis resilientes"}: {lb}', 'IfcCovering', 'ARQ', 'Tetos', fr, m, ('5.6', '8.6'), 'gc', frac(i, N_, .5, 1), P, lb, med=ar, un='m²', qty=ar, cam='tetos', cod='TET', obs='Forro de madeira segue a imagem aprovada; o artigo de medição só prevê gesso.' if fr == 'forro' else '')
    l = PR.get((r['fl'], k))
    if l:                                                                     # piso radiante: serpentina no contorno útil
        u = gl.buffer(-.12, join_style=2); x0, y0, x1, y1 = u.bounds; ps = l['passo']; zz = z-(.044 if p1 else .070); n = l['n']; m = M(); Lt = 0; hz = x1-x0 >= y1-y0
        for c in range(n):
            a, b = ((x0+(x1-x0)*c/n+(.05 if c else 0), y0), (x0+(x1-x0)*(c+1)/n-(.05 if c < n-1 else 0), y1)) if hz else ((x0, y0+(y1-y0)*c/n+(.05 if c else 0)), (x1, y0+(y1-y0)*(c+1)/n-(.05 if c < n-1 else 0))); q = []; K = int((b[1]-a[1])/ps)
            for s in range(K+1):
                y = a[1]+s*ps; seg = LineString([(a[0], y), (b[0], y)]).intersection(u); sg = [t for t in getattr(seg, 'geoms', [seg]) if t.length > .2]
                if len(sg) != 1: 
                    if len(q) > 1: m.tubo(q, .0085, 5); Lt += LineString(q).length
                    q = []; [(m.tubo([(*t.coords[0], zz), (*t.coords[-1], zz)], .0085, 5)) for t in sg]; Lt += sum(t.length for t in sg); continue
                e_ = [sg[0].coords[0], sg[0].coords[-1]]; e_ = e_[::-1] if s % 2 else e_; q += [(*e_[0], zz), (*e_[1], zz)]
            if len(q) > 1: m.tubo(q, .0085, 5); Lt += LineString([w[:2] for w in q]).length
        el(f'pr/{r["fl"]}/{k}', f'Piso radiante {l["cr"]} · {lb}: {n} circuito{"s" if n > 1 else ""} PE-X/Al 17×2, passo {l["passo"]*100:.0f} cm', 'IfcPipeSegment', 'AVC', 'Piso radiante', 'radiante', m, ('13.3',), 'bet', frac(i, N_, .2, .4), P, lb, F_INS, med=n*l['L'], un='m', qty=n*l['L'], cam='piso radiante', cod='PR', est='Estimado', obs=f'Passo, comprimento ({n*l["L"]:.0f} m) e potência ({l["P"]:.0f} W) documentados; o desenho da serpentina é ilustrativo.'.replace('.', ',', 0))
# =============================================================== cobertura por camadas
AG = [((cx0, cy0), (cx1, cy0), (cx1-5.5, 4.2), (cx0+5.5, 4.2)), ((cx0, cy1), (cx1, cy1), (cx1-5.5, 4.2), (cx0+5.5, 4.2)), ((cx0, cy0), (cx0, cy1), (cx0+5.5, 4.2)), ((cx1, cy0), (cx1, cy1), (cx1-5.5, 4.2))]
kg = (gx1-gx0)/2 if gx1-gx0 < gy1-gy0 else (gy1-gy0)/2; gr0, gr1 = ((gx0+kg, (gy0+gy1)/2), (gx1-kg, (gy0+gy1)/2)) if gx1-gx0 >= gy1-gy0 else (((gx0+gx1)/2, gy0+kg), ((gx0+gx1)/2, gy1-kg)); w_ = gx1-gx0 >= gy1-gy0
AGg = [((gx0, gy0), (gx1, gy0), gr1, gr0), ((gx0, gy1), (gx1, gy1), gr1, gr0), ((gx0, gy0), (gx0, gy1), gr0), ((gx1, gy0), (gx1, gy1), gr1)] if w_ else [((gx0, gy0), (gx0, gy1), gr1, gr0), ((gx1, gy0), (gx1, gy1), gr1, gr0), ((gx0, gy0), (gx1, gy0), gr0), ((gx0, gy1), (gx1, gy1), gr1)]
NA = ['Norte', 'Sul', 'Poente', 'Nascente'] if w_ else ['Poente', 'Nascente', 'Norte', 'Sul']; co = 1/math.cos(math.radians(18))
for corpo, A, z, nn, jj in (('casa', AG, zc, ['Norte', 'Sul', 'Poente', 'Nascente'], (0, .6)), ('garagem', AGg, zg, NA, (.6, .85)), ('entrada', [((5.55, -3.55), (12.75, -3.55), (12.75, -.15), (5.55, -.15))], lambda x, y: zt(y), ['Norte'], (.85, 1))):
    for i, a in enumerate(A):
        p = Polygon(a).buffer(0); p = p.difference(sbox(5.55, -3.55, 9, 1)) if corpo == 'garagem' else p
        for ch, nome, mat, d0, d1, art, f in (('osb', 'OSB/3 18 mm', 'osb', -.075, -.057, '3.24', (0, .3)), ('sub', 'Ripado de ventilação e subtelha respirável', 'membrana', -.055, -.012, '6.3', (.3, .5))):
            m = M().incl(p, lambda x, y: z(x, y)+d0, lambda x, y: z(x, y)+d1); s = jj[1]-jj[0]; el(f'cob/{ch}/{corpo}/{i}', f'{nome}: água {nn[i]} da {corpo}', 'IfcSlab' if ch == 'osb' else 'IfcCovering', 'EST' if ch == 'osb' else 'ARQ', 'Cobertura', mat, m, (art,), 'cob', (jj[0]+s*f[0], jj[0]+s*f[1]), 'COB', '', F_ARQ, med=p.area, un='m²', qty=p.area*co, cam='base da cobertura', cod='COB')
g = r_(CORE).buffer(-.13, join_style=2)
m = M().laje(g, 5.695, 5.895); el('cob/la/casa', 'Lã mineral da cobertura 200 + 120 mm contínua', 'IfcCovering', 'ARQ', 'Cobertura', 'la', M().laje(g, 5.677, 5.99), ('6.1',), 'mem', (.1, .7), 'COB', '', F_TER, med=g.area, un='m²', qty=g.area, cam='isolamento', cod='COB'); m = M().laje(g, 5.676, 5.6765); el('cob/bv/casa', 'Barreira de vapor da cobertura', 'IfcCovering', 'ARQ', 'Cobertura', 'barreira', m, ('5.2',), 'mem', (.7, 1), 'COB', '', F_TER, med=g.area, un='m²', qty=g.area, cam='barreira de vapor', cod='COB')
g = sbox(5.55, -2.05, 12.45, -.15); el('cob/la/ent', 'Lã mineral da cobertura da entrada', 'IfcCovering', 'ARQ', 'Cobertura', 'la', M().incl(g, lambda x, y: zt(y)-.27, lambda x, y: zt(y)-.10), ('6.1',), 'mem', (.7, .8), 'COB', 'Entrada', F_TER, med=g.area, un='m²', qty=g.area, cam='isolamento', cod='COB')
for n, p, z in (('casa', [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1), (cx0, cy0)], ze), ('garagem', [(gx0, gy1), (gx0, gy0), (gx1, gy0), (gx1, -3.55)], 3.0), ('entrada', [(5.55, -3.55), (12.75, -3.55)], zt(-3.55))):
    q = LineString(p).buffer(.0001, join_style=2); a = LineString(p).parallel_offset(.07, 'left' if n == 'garagem' and False else 'right') if False else LineString(p); m = M()
    for s, t in zip(p, p[1:]): m.barra((*s, z-.10), (*t, z-.10), .12, .10)
    el(f'cal/{n}', f'Caleira oculta com descarregador de emergência: {n}', 'IfcPipeSegment', 'PLU', 'Pluviais', 'zinco', m, ('6.7',), 'cob', (.8, 1), 'COB', '', F_ARQ, med=LineString(p).length, un='m', qty=LineString(p).length, cam='caleiras', cod='CAL', est='Derivado')
# =============================================================== peças do modelo mestre (caixilharia, portas, escada, mobiliário, exteriores)
Z = np.load(os.path.join(R, 'BLENDER/cache/pecas.npz')); PM = json.loads(bytes(Z['meta']).decode()); PV = {}
for i, p in enumerate(PM): PV[p['n']] = (Z[f'p{i}v'].astype(float), Z[f'p{i}t'].astype(int), Z[f'p{i}m'], p['mats'])
import trimesh
def malha(ns):
    V, T, k = [], [], 0
    for n in ns: v, t = PV[n][:2]; V.append(v); T.append(t+k); k += len(v)
    m = trimesh.Trimesh(np.vstack(V), np.vstack(T), process=False); 
    class O: pass
    o = O(); o.v, o.t, o.vol = m.vertices.view(np.ndarray), m.faces.view(np.ndarray), 0; o.suave = True; o.cx = []; o.fim = lambda: (o.v, o.t); return o
usadas = set()
def peca(ns, *a, **k):
    ns = [n for n in ns if n in PV]
    if not ns: return
    usadas.update(ns); o = malha(ns); return el('peca/'+ns[0], *a, o, **k)
for v in B['vaos']:
    n, lv, q, a, b, c, z0, z1, tp = v
    if tp == 'porta': continue
    ar = (b-a)*(z1-z0); art = '7.1' if 'sala' in n else '7.2' if tp == 'correr' else '7.3'
    peca([f'caixilho {n}'], f'{n} · caixilho em alumínio com corte térmico', 'IfcWindow', 'ARQ', 'Caixilharia', 'caixilho', arts=(art,), act='cxm', j=(.1, .7), med=ar, un='m²', qty=ar, dim=[round(b-a, 2), round(z1-z0, 2)], cam='caixilharia', cod='VAO', piso='P1' if lv else 'RC', obs=f'Fachada {NL[q]}; {tp}; peitoril {z0:.2f} m; Uw ≤ 1,20 W/m²K; g ≤ 0,35'.replace('0.', '0,').replace('1.', '1,'))
    peca([f'vidro {n}'], f'{n} · vidro duplo 6+16Ar+44.2 (Ug 1,0; g 0,35)', 'IfcPlate', 'ARQ', 'Caixilharia', 'vidro', act='cxm', j=(.3, .9), arts=(), cam='caixilharia', cod='VID', piso='P1' if lv else 'RC', un='m²', qty=ar)
    peca([f'peitoril {n}'], f'{n} · peitoril com pingadeira', 'IfcCovering', 'ARQ', 'Caixilharia', 'pedra_clara', act='eti', j=(.8, 1), arts=('4.5',), med=b-a, un='m', qty=b-a, cam='caixilharia', cod='PEI')
for q, a in (('caixilho garagem', ('7.3',)), ('vidro garagem', ()), ('peitoril garagem', ('4.5',))): peca([q], q.capitalize().replace('garagem', 'da janela da garagem'), 'IfcWindow', 'ARQ', 'Caixilharia', 'vidro' if 'vidro' in q else 'caixilho', arts=a, act='cxm', med=3, cam='caixilharia', cod='VAO', un='m²', qty=3)
peca(['travessa de carvalho'], 'Travessa de carvalho da vidraça da sala', 'IfcMember', 'ARQ', 'Carpintarias', 'carvalho', act='aca', j=(.7, .8), cam='carpintarias', cod='CAR')
for i, nm in enumerate(['sala', 'jantar', 'escritório', 'quarto 3', 'suite']):
    s = '' if not i else f'.{i:03d}'; o = ['tela exterior (caixa e guias)'+s, 'tela exterior (pano)'+s]
    if o[0] in PV: peca(o, f'Tela exterior motorizada: vidraça {nm}', 'IfcShadingDevice', 'ARQ', 'Sombreamento', 'tela', arts=('7.4' if not i else '7.5',), act='eti', j=(.85, 1), cam='sombreamento', cod='SOM')
for i, s in enumerate(('', '.001')): peca(['guarda da vidraça'+s], f'Guarda exterior da vidraça: {["quarto 3", "suite"][i]}', 'IfcRailing', 'ARQ', 'Guardas', 'preto', arts=('7.8',), act='aca', j=(.8, .9), med=3.5, un='m', qty=3.5, cam='guardas', cod='GUA')
peca(['porta de entrada', 'aro porta de entrada'], 'Porta de entrada 1,20×2,10 · U ≤ 1,40', 'IfcDoor', 'ARQ', 'Portas', 'carvalho', arts=('7.6',), act='cxm', j=(.8, 1), cam='portas', cod='POR', div='Entrada', dim=[1.2, 2.1])
peca(['porta do arrumo', 'aro porta do arrumo'], 'Porta do arrumo debaixo da escada · 0,90×1,98', 'IfcDoor', 'ARQ', 'Portas', 'carvalho', act='aca', j=(.6, .75), cam='portas', cod='POR', div='Hall', dim=[.9, 1.98], est='Proposto', obs='Pedido do dono de obra a 30/12/2026. Preço estimado no mapa de quantidades.')
od = [('gf', o) for o in V2['gfo'] if o['k'] == 'd' and o['c'] != -2.2]+[('ff', o) for o in V2['ffo'] if o['k'] == 'd']
ip = 0
for f, o in od:
    cz = o['ax'] == 'v' and o['c'] == 17.0; s = ' da lavandaria' if cz else '' if not ip else f'.{ip:03d}'; ip += not cz; lv = f == 'ff'; u = (o['a']+o['b'])/2; pts = [((u, o['c']+d) if o['ax'] == 'h' else (o['c']+d, u)) for d in (-.4, .4)]; A = [sala(*p, 3.5 if lv else 1) for p in pts]; nm = ' ↔ '.join(a['label'] if a else 'Exterior' for a in A); g = o['ax'] == 'h' and abs(o['c']+2.0) < .01 and not lv; mu = o['c'] in (-1.0, 17.0)
    peca(['porta'+s, 'aro porta'+s]+['vidro porta da lavandaria']*cz, f'Porta {"envidraçada da lavandaria" if cz else nm} · {(o["b"]-o["a"]):.2f}×2,10'.replace('.', ','), 'IfcDoor', 'ARQ', 'Portas', 'caixilho' if cz else 'carvalho', arts=('9.16' if g else '7.9' if cz else '9.15',), act='cxm' if mu else 'aca', j=(.8, 1) if mu else (.55, .75), cam='portas', cod='POR', piso='P1' if lv else 'RC', div=nm, dim=[round(o['b']-o['a'], 2), 2.1], obs='EI2 30-C5, estanque, U ≤ 1,0' if g else 'U ≤ 1,40' if mu else '')
peca(['portão da garagem', 'portão fundo', 'portão aro'], 'Portão seccionado isolado 5,20×2,30 com motor', 'IfcDoor', 'ARQ', 'Portas', 'carvalho', arts=('7.7',), act='cxm', j=(.8, 1), cam='portas', cod='POR', div='Garagem 2 carros')
TB = [  # regex, nome, ifc, disciplina, categoria, material, artigos, atividade, janela, camada, código, estado
 (r'^pérgola (caixas das telas|remate)', None, 'IfcShadingDevice', 'ARQ', 'Pérgola', 'caixilho', ('16.2',), 'ext', (.7, .85), 'telas do deck', 'TEL'), (r'^(fogo do deck|chamas do deck|aquecedores do deck)', None, 'IfcUnitaryEquipment', 'EXT', 'Pérgola', 'preto', ('16.3',), 'ext', (.85, .95), 'fogo e aquecimento do deck', 'FOG'),
 (r'^churrasco cobertura', 'Cobertura metálica do churrasco', 'IfcRoof', 'EXT', 'Churrasco', 'caixilho', ('17.9',), 'ext', (.6, .85), 'churrasco', 'CHU'), (r'^churrasco pavimento', 'Pavimento do churrasco em lajetas', 'IfcCovering', 'EXT', 'Churrasco', 'pedra_clara', ('17.8',), 'ext', (.3, .5), 'churrasco', 'CHU'), (r'^churrasco (frigorífico|porta de vidro)', None, 'IfcElectricAppliance', 'EXT', 'Churrasco', 'preto', ('17.7',), 'ext', (.8, .95), 'churrasco', 'CHU'), (r'^churrasco (grelha|manivela|brasero|brasas|lenha)', None, 'IfcBurner', 'EXT', 'Churrasco', 'preto', ('17.6',), 'ext', (.75, .9), 'churrasco', 'CHU'), (r'^churrasco', None, 'IfcBuildingElementProxy', 'EXT', 'Churrasco', 'tijolo', ('17.5',), 'ext', (.5, .8), 'churrasco', 'CHU'),
 (r'^arrumo da escada', 'Arrumo debaixo da escada: forro, prateleira e luz', 'IfcFurniture', 'ARQ', 'Carpintarias', 'carvalho', (), 'aca', (.6, .75), 'carpintarias', 'CAR'), (r'^escada (degraus|espelhos|lateral)', None, 'IfcStair', 'ARQ', 'Escada', 'carvalho', ('3.26',), 'aca', (.6, .75), 'escada', 'ESC'), (r'^guarda (da escada|do passadiço)', None, 'IfcRailing', 'ARQ', 'Guardas', 'preto', ('7.8',), 'aca', (.75, .9), 'guardas', 'GUA'),
 (r'^lareira$', 'Bloco da lareira: tijolo fatiado, com vidro nas quatro faces', 'IfcCovering', 'ARQ', 'Lareira', 'tijolo', ('9.8', '9.9'), 'aca', (.3, .5), 'lareira', 'LAR'), (r'^lareira soleira rasante', 'Faixa de pedra rasante à volta da lareira', 'IfcCovering', 'ARQ', 'Lareira', 'travertino', (), 'aca', (.5, .55), 'lareira', 'LAR'), (r'^lareira soleira', 'Base da lareira em travertino 30 mm', 'IfcCovering', 'ARQ', 'Lareira', 'travertino', ('9.10',), 'aca', (.5, .55), 'lareira', 'LAR'), (r'^(lareira |vidro da lareira)', 'Recuperador a lenha de quatro faces: norte e sul abrem, topos fixos', 'IfcBurner', 'AVC', 'Lareira', 'preto', ('9.1', '9.2', '9.6', '9.7'), 'aca', (.4, .5), 'lareira', 'LAR'), (r'^chaminé', 'Chaminé inox de parede dupla Ø200/300', 'IfcChimney', 'AVC', 'Lareira', 'preto', ('9.3', '9.4'), 'cob', (.7, .8), 'lareira', 'LAR'),
 (r'^telhado.*forro', None, 'IfcCovering', 'ARQ', 'Cobertura', 'forro', ('6.5',), 'cob', (.8, 1), 'beirados', 'COB'), (r'^telhado', None, 'IfcRoof', 'ARQ', 'Cobertura', 'zinco', ('6.4',), 'cob', (.5, .85), 'chapa agrafada', 'COB'), (r'^painéis solares', '14 módulos fotovoltaicos 440 Wp', 'IfcSolarDevice', 'FV', 'Fotovoltaico', 'pv', ('15.1',), 'ins', (.8, 1), 'módulos', 'FV'),
 (r'^pérgola', None, 'IfcShadingDevice', 'ARQ', 'Pérgola', 'caixilho', ('16.1',), 'ext', (.4, .7), 'pérgola', 'PER'), (r'^rodapé', 'Rodapés de carvalho', 'IfcCovering', 'ARQ', 'Carpintarias', 'carvalho', (), 'aca', (.6, .7), 'carpintarias', 'CAR'), (r'^lareira faixa', 'Faixas de travertino do bloco da lareira', 'IfcCovering', 'ARQ', 'Lareira', 'travertino', (), 'aca', (.5, .55), 'lareira', 'LAR'), (r'^friso', 'Friso corrido de madeira à altura das portas', 'IfcCovering', 'ARQ', 'Carpintarias', 'carvalho', (), 'aca', (.6, .75), 'carpintarias', 'CAR'), (r'^moldura de teto', 'Molduras de madeira no teto', 'IfcCovering', 'ARQ', 'Carpintarias', 'carvalho', (), 'aca', (.6, .75), 'carpintarias', 'CAR'), (r'^painel de madeira', None, 'IfcCovering', 'ARQ', 'Carpintarias', 'carvalho', (), 'aca', (.6, .75), 'carpintarias', 'CAR'),
 (r'^armário técnico', 'Armário técnico da despensa: portas em carvalho', 'IfcFurniture', 'ARQ', 'Carpintarias', 'carvalho', (), 'aca', (.7, .95), 'carpintarias', 'CAR'), (r'^prateleiras da despensa', None, 'IfcFurniture', 'ARQ', 'Carpintarias', 'carvalho', ('9.18',), 'aca', (.7, .95), 'carpintarias', 'CAR'), (r'^banco da garagem', 'Banco e cabides da garagem em carvalho, 1,70 m', 'IfcFurniture', 'ARQ', 'Carpintarias', 'carvalho', ('9.17',), 'aca', (.85, .95), 'carpintarias', 'CAR'), (r'^banco e cabides', 'Banco e cabides da entrada em carvalho, 2,50 m', 'IfcFurniture', 'ARQ', 'Carpintarias', 'carvalho', ('9.12',), 'aca', (.85, .95), 'carpintarias', 'CAR'), (r'^(estante|banco) da lareira', None, 'IfcFurniture', 'ARQ', 'Carpintarias', 'carvalho', ('9.11',), 'aca', (.85, .95), 'carpintarias', 'CAR'),
 (r'^(bancada d[ao] (cozinha|lava-loiça)|bancada nascente|móveis altos|prateleira da cozinha|ilha|colunas|armário da cozinha)', None, 'IfcFurniture', 'ARQ', 'Cozinha', 'carvalho', ('9.13',), 'aca', (.7, .95), 'cozinha', 'COZ'), (r'^(roupeiro|prateleiras da roupa)', None, 'IfcFurniture', 'ARQ', 'Carpintarias', 'carvalho', ('9.14',), 'aca', (.7, .95), 'carpintarias', 'CAR'),
 (r'^(base de duche|vidro do duche|perfil duche|chuveiro|sanita|bidé|lavatório|espelho|banheira|misturadora)', None, 'IfcSanitaryTerminal', 'ARQ', 'Loiças e torneiras', 'louca', None, 'com', (.1, .6), 'loiças', 'LOI'), (r'^(duche do cão|bancada da lavandaria)', None, 'IfcSanitaryTerminal', 'ARQ', 'Loiças e torneiras', 'louca', ('10.4',), 'com', (.1, .6), 'loiças', 'LOI'),
 (r'^(projetor|pendente|cabo|candeeiro de papel|candeeiro de madeira)', None, 'IfcLightFixture', 'ELE', 'Luminárias', 'luminaria', (), 'com', (.4, .8), 'luminárias', 'LUM'),
 (r'^(acesso)$', 'Pavimento do acesso automóvel', 'IfcPavement', 'EXT', 'Exteriores', 'cubo', ('17.2',), 'ext', (0, .4), 'pavimentos', 'EXT'), (r'^(deck do terraço|soleiras|bordadura)', None, 'IfcCovering', 'EXT', 'Exteriores', 'deck', ('17.3',), 'ext', (.1, .5), 'pavimentos', 'EXT'), (r'^soleira da entrada', 'Soleira da entrada', 'IfcCovering', 'EXT', 'Exteriores', 'pedra_clara', ('17.1',), 'ext', (.5, .7), 'pavimentos', 'EXT'), (r'^(muro da rua|portão)$', None, 'IfcWall', 'EXT', 'Exteriores', 'reboco', ('17.4',), 'ext', (.7, 1), 'muros e portão', 'EXT'), (r'^muro', 'IGNORA', '', '', '', '', (), '', (0, 1), '', ''), (r'^guarda do relvado', 'Guarda metálica sobre o muro do relvado', 'IfcRailing', 'EXT', 'Exteriores', 'preto', ('17.4',), 'ext', (.7, 1), 'muros e portão', 'EXT'), (r'^(vedação|portão) da piscina', None, 'IfcRailing', 'EXT', 'Fase 2', 'preto', ('F2.9',), 'f2', (.4, .7), 'piscina', 'F2'), (r'^escada do jardim', None, 'IfcStair', 'EXT', 'Exteriores', 'pedra_clara', ('17.6',), 'ext', (.5, .8), 'pavimentos', 'EXT'),
 (r'^(piscina|água|capeamento da piscina)', None, 'IfcBuildingElementProxy', 'EXT', 'Fase 2', 'piscina', ('F2.1',), 'f2', (0, .5), 'piscina', 'F2'), (r'^galinh', None, 'IfcBuildingElementProxy', 'EXT', 'Fase 2', 'madeira_ext', ('F2.10',), 'f2', (.7, .9), 'jardim e horta', 'F2'), (r'^canil', None, 'IfcBuildingElementProxy', 'EXT', 'Fase 2', 'madeira_ext', ('F2.2',), 'f2', (.4, .7), 'canil', 'F2'), (r'^latada', None, 'IfcBuildingElementProxy', 'EXT', 'Fase 2', 'madeira_ext', ('F2.4',), 'f2', (.6, .8), 'jardim e horta', 'F2'), (r'^(canteiros|caminhos)', None, 'IfcBuildingElementProxy', 'EXT', 'Fase 2', 'madeira_ext', ('F2.5',), 'f2', (.6, .8), 'jardim e horta', 'F2'), (r'^estufa', None, 'IfcBuildingElementProxy', 'EXT', 'Fase 2', 'estufa', ('F2.6',), 'f2', (.7, .9), 'jardim e horta', 'F2'), (r'^(arrumos|compostor)', None, 'IfcBuildingElementProxy', 'EXT', 'Fase 2', 'madeira_ext', ('F2.8',), 'f2', (.8, 1), 'jardim e horta', 'F2'),
 (r'^(outdoor|sofá do terraço|cadeira do terraço|mesa do terraço|espreguiçadeira|planter|mesa de centro\.002)', None, 'IfcFurniture', 'MOB', 'Mobiliário exterior', 'tecido', (), 'fim', (.7, 1), 'mobiliário', 'MOB')]
CLS = {'modern_arm_chair_01': 'Poltrona de couro', 'wicker_basket_02': 'Cesto de vime', 'potted_plant_02': 'Planta em vaso', 'lemon': 'Limões', 'outdoor_table_chair_set_01': 'Mesa e cadeiras exteriores', 'planter_pot_clay': 'Vaso de barro', 'base': 'Base de candeeiro'}
def matp(n):
    m = ' '.join(PV[n][3]).lower()
    for k, v in (('linho', 'tecido'), ('tecido', 'tecido'), ('couro', 'couro'), ('juta', 'tapete'), ('tapete', 'tapete'), ('carvalho', 'carvalho'), ('preto', 'preto')):
        if k in m or k in n: return v
    return 'tapete' if n.startswith('tapete') else 'preto' if 'televis' in n else 'planta' if 'plant' in n else 'tecido'
OBS_L = 'Alteração pedida pelo dono de obra a 26/12/2026. O projeto tinha uma só boca, virada a norte (1,10 × 0,65 m). Agora: 1,40 × 0,65 m a norte e a sul, com porta; 0,46 × 0,65 m fixo a nascente e a poente. Aparelho, potência, preço e distâncias de segurança por confirmar com o fabricante.'
OBS_D = 'Proposta: passaram da parede norte para a nascente, porque ocupavam o lugar do armário técnico definido no projeto.'
OBS_A = 'Pedido do dono de obra a 26/12/2026; está nos desenhos desde a revisão v2.2 e no mapa de quantidades (capítulo 19), ainda sem preço. Parede norte, da porta ao canto nascente: 2,92 × 0,62 m, água entre 0,70 e 1,96 m. Cerca de 2000 L e 46 kN (4,7 t) estimados; limite de cálculo 55 kN. Laje, base, sismo e instalações pré-dimensionados no estudo de estabilidade (AQ1 a AQ3), por assinar. Vidro e preço por confirmar com o fabricante.'
for rx, nm, mat, act in ((r'aquário (móvel|moldura)', 'Aquário do escritório: móvel, portas e aros', 'carvalho', 'aca'), (r'aquário vidro', 'Aquário do escritório: vidros da frente e do topo', 'vidro', 'com'), (r'aquário (fundo|areia|pedras|raízes)', 'Aquário do escritório: fundo, areia, rochas e raízes', 'pedra_clara', 'com'), (r'aquário (plantas|peixe)', 'Aquário do escritório: plantas e peixes', 'planta', 'fim')):
    peca([n for n in PV if re.match(rx, n)], nm, 'IfcFurniture', 'ARQ', 'Aquário', mat, arts=('19.6',) if 'móvel' in nm else ('19.4',) if 'vidros' in nm else (), act=act, j=(.7, 1), cam='aquário', cod='AQU', fonte='Pedido do dono de obra, 26/12/2026', est='Proposto', obs=OBS_A)
for n in list(PV):
    if n in usadas: continue
    for rx, nm, ifc, disc, cat, mat, arts, act, j, cam, cod in TB:
        if re.match(rx, n):
            if nm == 'IGNORA': usadas.add(n); break
            b_ = re.sub(r'\.\d+$', '', n); c = PV[n][0]; c = (c.min(0)+c.max(0))/2; s = sala(*c)
            if arts is None: arts = {'ism': ('10.1',), 'isp': ('10.2',), 'iss': ('10.3',)}.get(s['n'] if s else '', ())
            if mat == 'louca' and ('vidro' in n or 'espelho' in n): mat = 'vidro'
            if mat == 'louca' and ('perfil' in n or 'chuveiro' in n or 'mistur' in n): mat = 'preto'
            if n == 'água': mat = 'agua'
            if 'policarbonato' in n: mat = 'vidro'
            if 'folhas' in n: mat = 'planta'
            peca([n], nm or CLS.get(b_, b_[0].upper()+b_[1:]), ifc, disc, cat, mat, arts=arts, act=act, j=j, cam=cam, cod=cod, fonte=F_3D+' · '+F_ARQ, est='Proposto' if disc == 'MOB' or re.match('^(lareira|vidro da lareira|prateleiras da despensa|friso|moldura de teto|painel de madeira)', n) else 'Confirmado', obs=OBS_L if re.match('^(lareira|vidro da lareira)', n) else OBS_D if n.startswith('prateleiras da desp') else '', piso='EXT' if disc == 'EXT' else 'COB' if cat in ('Cobertura', 'Fotovoltaico') else None); break
    else: b_ = re.sub(r'\.\d+$', '', n); peca([n], CLS.get(b_, b_[0].upper()+b_[1:]), 'IfcFurniture', 'MOB', 'Mobiliário', matp(n), act='fim', j=(.7, 1), cam='mobiliário', cod='MOB', fonte=F_3D+' · V2.gfm/ffm', est='Proposto', obs='Mobiliário proposto; não incluído no orçamento da obra.')
for i, t in enumerate(lote.ORCHARD): el(f'arv/{t[0]}', f'{t[1]} «{t[2]}»', 'IfcGeographicElement', 'EXT', 'Fase 2', 'planta', None, ('F2.3', 'F2.7'), 'f2', (.7, 1), 'EXT', '', F_LOTE, cam='jardim e horta', cod='F2', obs=f'Posição x {t[3]}; y {t[4]}')
# =============================================================== instalações
def alvo(p):
    """cota do ponto a partir do texto do mapa (z)"""
    s = p['z'].replace('−', '-').replace(',', '.'); fl = p['piso']; b = Z1 if fl == 'p1' else 0.; r = next((q for q in SALAS if q['fl'] == fl and q['r'][0] <= p['x'] <= q['r'][2] and q['r'][1] <= p['y'] <= q['r'][3] and q['t'] not in 'xo'), None)
    n = [float(k) for k in re.findall(r'[-+]?\d+\.\d+', s)]
    teto = C['CEIL_P1'] if fl == 'p1' and not (r and r['n'] == 'pas') else C['CEIL_TEC'] if r and r['n'] in TEC | {'hall'} else C['CEIL_P1'] if r and r['n'] == 'sala' else zu(p['y']) if r and r['n'] == 'ent' else 2.75 if r and r['n'] in ('gar', 'garr') else C['CEIL_RC']
    if 'do chão' in s and n: return b+n[0], True
    if s.startswith('teto') and n: return n[0]+.0, True
    if s == 'teto': return teto-.01, True
    if 'parede alta' in s: return teto-.15, True
    if 'cobertura' in s: return zc(p['x'], p['y'])+.2 if not n else zc(p['x'], p['y'])+.3, True
    if n: return n[-1] if 'caixa' in s or 'maciço' in s else n[0], True
    return {'exterior': 2.4, 'parede': b+1.1, 'pavimento': b+.02, 'prumada': b+1.2, 'no chão': b+.02, 'muro': lote.ground(p['x'], p['y'])+1.2}.get(s, b+.5), s in ('no chão', 'pavimento')
SP = dict(LUZ=('ELE', 'Iluminação', 'E-ILUM'), TOM=('ELE', 'Tomadas e força', 'E-TOMADAS'), DAD=('ITE', 'Dados, segurança e domótica', 'D-REDE'), AGU=('AGU', 'Rede de águas', 'H-AF'), ESG=('ESG', 'Esgotos', 'H-ESG'), PLU=('PLU', 'Pluviais', 'H-PLUV'), VMC=('AVC', 'Ventilação', 'M-VMC-INS'), PRA=('AVC', 'Climatização e AQS', 'M-AVAC'))
MSP = dict(LUZ='ilum', TOM='tomada', DAD='dados', AGU='agua_fria', ESG='esgoto', PLU='pluvial', VMC='vmc_ins', PRA='avac')
AP = [(r'^Ponto de luz|Beirado|Aplique|Terraço, na', '11.10'), (r'^Botoneira', '11.13'), (r'^Tomada dupla', '11.12'), (r'^Tomada (simples|exterior)', '11.11'), (r'RJ45', '11.19'), (r'coaxial', '11.20'), (r'Wi-Fi', '11.21'), (r'acesso exterior', '11.22'), (r'^Detetor int', '11.23'), (r'presença', '11.24'), (r'fuga', '11.25'), (r'Videop', '11.27'), (r'^Câmara', '11.28'), (r'^Painel', '11.29'), (r'^Termó', '11.30'), (r'Quadro elétrico', '11.1'), (r'Portinhola', '11.2'), (r'^ATI', '11.31'), (r'Wallbox', '11.33'), (r'Inversor', '15.2'), (r'^Caixa de visita|^Caixa de ramal', '12.17'), (r'^Caixa pluvial', '12.22'), (r'^Tubo de queda pluvial', '12.21'), (r'^Tubo de queda TQ|Ventilação primária', '12.16'), (r'^Boca de (ins|ext)', '13.9'), (r'Unidade VMC', '13.6'), (r'^Coletor CR', '13.4'), (r'^Coletor CL', '12.9'), (r'Bomba de calor R290', '13.1'), (r'^Ventiloconv', '13.5'), (r'^Motor', None)]
CV, ZCV = IN['CV'], IN['ZCV']; TAM = {'Bomba de calor R290': (1.1, .45, .85), 'Quadro elétrico': (.6, .16, 1.1), 'ATI': (.6, .45, .7), 'Unidade VMC': (.75, .55, .9), 'Inversor': (.5, .2, .55), 'Portinhola': (.5, .25, .7), 'Wallbox': (.12, .2, .35), 'Coletor C': (.6, .14, .5), 'Ventiloconvetor de consola': (.15, 1.2, .6), 'Ventiloconvector de consola': (.15, 1.2, .6), 'Ventiloconvector de conduta': (.9, .5, .22)}; DORS = collections.defaultdict(list)
for r in IN['ROUTES']:
    if r['layer'] in ('E-QUADROS', 'D-DORSAL') and r['fl'] != 'lote': DORS[r['fl'], r['sp']].append(LineString(r['pts']))
seen = collections.Counter()
MUDA = {'CR1': (.22, 0, 0, 'Coletor 0,22 m para nascente, para não ficar por trás da VMC.'), 'CL1': (0, 0, .55, 'Coletor subido 0,55 m, para não se sobrepor ao CR1.'), 'F20': (0, 0, -.25, 'Desce para a base de tijolo: a posição do projeto ficaria dentro da câmara de fogo.'), **{k: (0, .70, 0, 'Acompanha o recuo de 0,70 m da zona da TV, que afasta o sofá do vidro quente.') for k in ('T06', 'D01', 'TV01')}, }
for i, p in enumerate(IN['POS']):
    mu = MUDA.get(p['tag']) if p['piso'] == 'rc' else None
    sp = p['sp']; d, cat, ly = SP[sp]; x, y = p['x'], p['y']; z, ok = alvo(p); e = p['elem'];
    if mu: x += mu[0]; y += mu[1]; z += mu[2]
    m = M(); mat = MSP[sp]; art = next((a for rx, a in AP if re.search(rx, e)), None); fl = p['piso']; act, j = 'com', frac(i, len(IN['POS']), .3, .9); ifc = dict(LUZ='IfcLightFixture', TOM='IfcOutlet', DAD='IfcCommunicationsAppliance', AGU='IfcValve', ESG='IfcWasteTerminal', PLU='IfcFlowFitting', VMC='IfcAirTerminal', PRA='IfcUnitaryEquipment')[sp]; cam = 'pontos'
    if sp in ('AGU', 'ESG') and re.match(r'^(Lavat|Sanita|Bidé|Duche|Banheira|Lava-|Máquina|Tanque)', e): m.tubo([(x, y, z-.03), (x, y, z+.03)], .025); act, j = 'ins', (.5, .7)
    elif 'Tubo de queda pluvial' in e: g = lote.ground(x, y)-.5; zt__ = 5.8 if e[-1] in '1234' else 2.9 if e[-1] in '56' else 3.3; m.tubo([(x, y, g), (x, y, zt__)], .055 if e[-1] in '1234' else .04, 12); act, j = 'cob', (.85, 1)
    elif 'Tubo de queda TQ' in e: b = 3 if fl == 'p1' else 0; m.tubo([(x, y, b-.45 if not b else 2.6), (x, y, b+(2.6 if not b else 2.8))], .055, 12); act, j = 'ins', (.2, .4)
    elif 'Ventilação primária' in e: m.tubo([(x, y, 5.8), (x, y, zc(x, y)+.5)], .055, 12); act, j = 'ins', (.3, .4)
    elif re.match('^Caixa (de visita|pluvial|de ramal)', e): g = lote.ground(x, y); k = e.split()[-1]; f = ZCV.get(k, z if z < -.2 else g-.8); f = min(f, g-.5); m.box(x-.35, y-.35, f-.1, x+.35, y+.35, g+.01); act, j = ('fun', (.1, .3)) if x < 19 else ('ext', (0, .2)); ifc = 'IfcDistributionChamberElement'
    elif 'Depósito AQS' in e: 
        if seen['aqs']: continue
        seen['aqs'] += 1; m.cil(x, y, .05, 1.85, .3, 28); ifc = 'IfcTank'; art = '13.1'; d, cat, mat = 'AVC', 'Climatização e AQS', 'avac'
    elif any(e.startswith(k) for k in TAM): w = next(v for k, v in TAM.items() if e.startswith(k)); z = z+w[2]/2 if 'Bomba' in e or 'Coletor' in e else z+.3 if 'consola' in e else z; m.box(x-w[0]/2, y-w[1]/2, z-w[2]/2, x+w[0]/2, y+w[1]/2, z+w[2]/2); ifc = {'TOM': 'IfcElectricDistributionBoard'}.get(sp, 'IfcUnitaryEquipment'); cam = 'equipamentos'; m.box(x-w[0]/2-.1, y-w[1]/2-.1, -.12, x+w[0]/2+.1, y+w[1]/2+.1, .1) if 'Bomba' in e else None
    elif re.search('Chaminé|Recuperador|Grelha de ar da lar', e): continue
    elif sp == 'LUZ' and 'Bot' not in e: m.cil(x, y, z-.03, z+.01, .05, 14)
    elif sp == 'VMC': m.cil(x, y, z-.03, z+.02, .08, 18); mat = 'vmc_ext' if 'xtra' in e or 'Rej' in e else 'vmc_ins'
    else: s = .045 if sp != 'PRA' else .1; m.box(x-s, y-s, z-s, x+s, y+s, z+s)
    if 'Wi-Fi' in e or 'presença' in e or 'Detetor' in e: m = M().cil(x, y, z-.035, z, .09 if 'Wi' in e else .055, 18)
    el(f'pt/{sp}/{fl}/{p["tag"]}/{e[:24]}/{x:.2f},{y:.2f}', f'{e} · {p["tag"]}', ifc, d, cat, mat, m, (art,) if art else (), act, j, {'rc': 'RC', 'p1': 'P1', 'cob': 'COB', 'lote': 'EXT'}[fl], p['div'], F_INS+' · mapa de pontos', cam=cam, cod=sp, obs=' · '.join(q for q in (p['espec'], p['obs'], 'altura: '+p['z'] if p['z'] else 'altura não indicada') if q)+(' · Proposta: '+mu[3] if mu else ''), est='Proposto' if mu else 'Confirmado' if ok else 'Derivado')
    D_ = DORS.get((fl, 'DAD' if sp == 'DAD' else 'TOM'))
    if sp in ('LUZ', 'TOM', 'DAD') and D_ and fl in ('rc', 'p1') and p['div'] not in ('Exterior', ''):
        pt = LineString([(x, y), (x+1e-6, y)]); q = min((l.interpolate(l.project(pt.centroid)) for l in D_), key=lambda o: o.distance(pt)); zt_ = 2.53 if fl == 'rc' else 5.73; r = next((s for s in SALAS if s['fl'] == fl and s['r'][0] <= x <= s['r'][2] and s['r'][1] <= y <= s['r'][3] and s['t'] not in 'xo'), None)
        if r and r['n'] in ('sala',): zt_ = min(z, 2.53) if z < 5 else 5.72
        P = [(x, y, z), (x, y, zt_), (q.x, y, zt_), (q.x, q.y, zt_)]; m = M().tubo(P, .01, 5); L_ = sum(math.dist(a, b) for a, b in zip(P, P[1:]))
        el(f'tubo/{sp}/{fl}/{p["tag"]}/{x:.2f},{y:.2f}/{i}', f'Tubo VD20 até {e.split(":")[0]} {p["tag"]}', 'IfcCableCarrierSegment', d, cat, mat, m, ('11.3',) if sp == 'LUZ' else ('11.4', '11.5', '11.6', '11.7', '11.8') if sp == 'TOM' else ('11.15', '11.16', '11.17', '11.18'), 'ins', frac(i, len(IN['POS']), .1, .8), 'P1' if fl == 'p1' else 'RC', p['div'], F_INS, med=L_, un='m', qty=L_, cam='tubagem estimada', cod=sp+'T', est='Estimado', obs='Traçado estimado: prumada do ponto ao teto e ligação ortogonal à dorsal. O projeto só fixa o ponto e a dorsal.')
ZN = dict(TOM=2.545, DAD=2.545, AGU=2.445, ESG=2.50, VMC=2.50, PRA=2.44); LM = {'H-AF': 'agua_fria', 'H-AQ': 'agua_quente', 'H-RET': 'retorno', 'H-ESG': 'esgoto', 'H-PLUV': 'pluvial', 'M-VMC-INS': 'vmc_ins', 'M-VMC-EXT': 'vmc_ext', 'M-VMC-AR': 'vmc_ar', 'M-AVAC': 'avac', 'E-QUADROS': 'quadros', 'D-DORSAL': 'dorsal', 'E-FV': 'fv', 'E-DEDIC': 'tomada', 'E-TERRA': 'terra'}
AR_ = {('H-AF', 16): '12.1', ('H-AF', 20): '12.2', ('H-AF', 32): '12.3', ('H-AF', 50): '12.4', ('H-AQ', 16): '12.5', ('H-AQ', 20): '12.6', ('H-AQ', 32): '12.7', ('H-RET', 16): '12.8', ('H-ESG', 110): '12.10', ('H-ESG', 125): '12.11', ('H-ESG', 32): '12.12', ('H-ESG', 40): '12.13', ('H-ESG', 50): '12.14', ('H-ESG', 75): '12.15', ('H-PLUV', 110): '12.18', ('H-PLUV', 125): '12.19', ('H-PLUV', 160): '12.20'}
def zesg(x, y): k = min(CV, key=lambda k: math.dist(CV[k], (x, y))); return ZCV[k]
for i, r in enumerate(IN['ROUTES']):
    sp, fl, nv, ly = r['sp'], r['fl'], r['niv'], r['layer']; d, cat, _ = SP[sp]; D = r['d']/1000 or (.10 if ly in ('E-QUADROS', 'D-DORSAL') else .03); n = r['n']; pts = r['pts']; act, j = 'ins', frac(i, len(IN['ROUTES']), 0, .7); est = 'Confirmado'; obs = 'Traçado em planta documentado; cota derivada do nível indicado no desenho.'
    def zf(x, y, u):
        if nv == 'teto': return ZN[sp] if fl == 'rc' else 5.70
        if nv == 'pav': return 2.80 if sp == 'ESG' else 2.963
        if nv == 'tetop1': return 5.70 if sp != 'VMC' else 5.72
        if nv == 'parede': return (Z1 if fl == 'p1' else 0)+.55
        if nv == 'desvao': return 6.15
        if nv == 'ext' : return zc(x, y)+.06 if fl == 'cob' else 1.0
        if nv == 'laje': return 2.8
        if '2 × 60' in r['nome'] or 'permutador' in r['nome']: return lote.ground(x, y)-1.5
        if sp == 'ESG': return zesg(x, y) if fl == 'lote' else -.56
        if ly == 'E-TERRA': return -.70
        if 'ar exterior' in r['nome']: return -.52
        return min(lote.ground(x, y), 0)-(.70 if sp == 'AGU' else .60)
    P = []
    for a, b in zip(pts, pts[1:]):
        K = max(1, int(math.dist(a, b)/1.5)) if nv in ('ent', 'ext') and fl in ('lote', 'cob') and sp != 'ESG' else 1; P += [(a[0]+(b[0]-a[0])*k/K, a[1]+(b[1]-a[1])*k/K) for k in range(K)]
    P.append(tuple(pts[-1])); m = M(); q = [(x, y, zf(x, y, 0)) for x, y in P]
    if ly in ('E-QUADROS', 'D-DORSAL') and nv != 'ent':
        for a, b in zip(q, q[1:]): m.barra(a, b, .10, .05)
    else:
        o = min(n, 4)
        for k in range(o): s = (k-(o-1)/2)*(D+.01); m.tubo([(x+s*.7, y+s*.7, z) for x, y, z in q], D/2, 10 if D > .03 else 7)
    if nv == 'ent': act, j = ('fun', (.05, .35)) if fl == 'rc' else ('fun', (0, .3)) if min(p[0] for p in pts) < 19 and sp in ('ESG', 'PLU') else ('ext', (0, .25))
    art = {'E-QUADROS': '11.9' if nv == 'ent' else None, 'E-TERRA': '2.13', 'M-VMC-INS': '13.7', 'M-VMC-EXT': '13.7', 'M-VMC-AR': '13.8', 'E-DEDIC': None}.get(ly) or AR_.get((ly, r['d'])) or ('9.5' if 'lareira' in r['nome'] else '14.1' if 'permutador' in r['nome'] else '13.2' if ly == 'M-AVAC' else None)
    if nv == 'tetop1' or fl == 'p1' and nv == 'teto': obs += ' No piso 1 as redes correm no espaço de 0,25 m acima do teto (+5,65).'
    el(f'rota/{i}/{ly}', IN["LAY"][ly][2]+(" Ø%s" % r["d"] if r["d"] else "")+(" × %d" % n if n > 1 else "")+(" · "+r["nome"] if r["nome"] else ""), 'IfcDuctSegment' if sp == 'VMC' else 'IfcCableCarrierSegment' if sp in ('TOM', 'DAD') else 'IfcPipeSegment', d, cat, LM.get(ly, MSP[sp]), m, (art,) if art else (), act, j, {'rc': 'RC', 'p1': 'P1', 'cob': 'COB', 'lote': 'EXT'}[fl] if nv != 'ent' else 'FUN' if fl == 'rc' else 'EXT', '', F_INS, med=r['L']*n, un='m', qty=r['L']*n, cam='redes', cod=sp+'R', est=est, obs=obs)
    E[-1]['eixo'] = [[round(c, 3) for c in p] for p in q]; E[-1]['raio'] = D/2 if ly not in ('E-QUADROS', 'D-DORSAL') else .05
m = M().cil(26.6, 11.85, lote.ground(26.6, 11.85)-3.0, lote.ground(26.6, 11.85)-.5, 1.6, 32); el('res20', 'Reservatório enterrado de 20 m³ com bomba e filtro', 'IfcTank', 'PLU', 'Pluviais', 'pluvial', m, ('12.23',), 'ext', (0, .3), 'EXT', '', F_INS, cam='equipamentos', cod='PLU', est='Estimado', obs='Volume documentado (20 m³); forma e posição exata por definir.')
for k, c in IN['CT'].items():
    for fl in c['fl']: m = M().box(c['b'][0], c['b'][1], 0 if fl == 'rc' else 3, c['b'][2], c['b'][3], 2.6 if fl == 'rc' else 5.65); el(f'ct/{k}/{fl}', f'Courete {k} ({"r/c" if fl == "rc" else "piso 1"})', 'IfcSpace', 'AVC', 'Couretes', 'courete', m, (), 'ins', (0, .1), 'P1' if fl == 'p1' else 'RC', '', F_INS, cam='couretes', cod='CTE', obs=c['u'])
# =============================================================== custos por elemento
ART = {}
for i, (cap, A) in enumerate(ME['CAPS'], 1):
    for k, a in enumerate(A, 1): ART[f'{i}.{k}'] = dict(cap=i, capn=cap, des=a[0], un=a[1], qty=a[2], pu=a[3], tot=a[2]*a[3], org=a[4])
for k, a in enumerate(ME['F2'], 1): ART[f'F2.{k}'] = dict(cap='F2', capn='Fase 2 (opcional)', des=a[0], un=a[1], qty=a[2], pu=a[3], tot=a[2]*a[3], org='fase 2')
S = collections.Counter()
for e in E:
    for a in e['arts']: assert a in ART, (a, e['nome']); S[a] += e['med']
for a in list(ART): 
    if S[a] <= 0 and any(a in e['arts'] for e in E): print('aviso: artigo com medida nula', a)
for e in E: e['custo'] = round(sum(ART[a]['tot']*e['med']/S[a] for a in e['arts'] if S[a] > 0), 2); e.pop('med')
AC = dict([(f'1.{k}', a) for k, a in enumerate(['est', 'est', 'esc', 'esc', 'ate', 'esc', 'esc', 'esc', 'esc', 'esc', 'fim', 'esc'], 1)]+[(f'3.{k}', 'lsf') for k in range(1, 29)])
AC.update({f'2.{k}': 'fun' for k in range(1, 14)}); AC.update({f'4.{k}': 'eti' for k in range(1, 6)}); AC.update({'3.24': 'cob', '3.26': 'aca', '5.1': 'mem', '5.2': 'mem', '5.3': 'gc', '5.4': 'gc', '5.5': 'gc', '5.6': 'gc', '5.7': 'gc', '5.8': 'gc', '5.9': 'mem', '6.1': 'mem', '6.2': 'mem', **{f'6.{k}': 'cob' for k in range(3, 9)}, **{f'7.{k}': 'cxm' for k in (1, 2, 3, 6, 7, 9)}, '7.4': 'eti', '7.5': 'eti', '7.8': 'aca', '8.1': 'bet', '8.5': 'bet', **{f'8.{k}': 'aca' for k in (2, 3, 4, 6, 7)}, **{f'9.{k}': 'aca' for k in range(1, 19)}, '9.3': 'cob', '9.4': 'cob', '9.5': 'fun', **{f'10.{k}': 'com' for k in range(1, 5)},
    **{f'11.{k}': 'ins' for k in (*range(3, 10), 15, 16, 17, 18)}, **{f'11.{k}': 'com' for k in (1, 2, 10, 11, 12, 13, 14, *range(19, 35))}, **{f'12.{k}': 'ins' for k in (*range(1, 10), *range(12, 17))}, '12.10': 'fun', '12.11': 'fun', '12.17': 'fun', '12.18': 'fun', '12.19': 'fun', '12.20': 'fun', '12.21': 'cob', '12.22': 'fun', '12.23': 'ext', '12.24': 'ext', '12.4': 'ext', **{f'13.{k}': 'com' for k in (1, 5, 9)}, **{f'13.{k}': 'ins' for k in (2, 4, 6, 7, 8)}, '13.3': 'bet', '14.1': 'ext', '14.2': 'com', '14.3': 'com', '15.1': 'ins', '15.2': 'com', '16.1': 'ext', '16.2': 'ext', '16.3': 'ext', **{f'17.{k}': 'ext' for k in range(1, 10)}, '18.1': 'fim', '18.2': 'fim', '18.3': 'fim', **{f'F2.{k}': 'f2' for k in range(1, 10)}})
AC.update(dict(zip([f'19.{k}' for k in range(1, 11)], ['fun', 'com', 'com', 'com', 'com', 'aca', 'com', 'ins', 'ins', 'gc'])))
MOI = r'^(3G|5G|vg)'
for a, d in ART.items(): d['act'] = 'f2' if a.startswith('F2.') else AC[a]; d['n_el'] = sum(a in e['arts'] for e in E); f = {'5.3': 'caixa técnica', '5.4': 'isolamento', '8.1': 'betonilha', '7.8': None}.get(a, ''); q = [e for e in E if e['arts'] and (a == e['arts'][0] or a in ('8.6',)) and e['un'] == d['un'] and f is not None and (not f or e['cam'] == f)] if not a.startswith(('10.', '9.1', '9.2')) and a not in ('13.1', '13.5', '15.1', 'F2.5', '4.5', '3.19', '3.21', '11.3', '11.4', '11.15') else []; d['qty_modelo'] = round(sum(e['qty'] for e in q), 2) if q and d['un'] != 'vg' else None
json.dump(IDS, open(IDF, 'w', encoding='utf8'), ensure_ascii=False, indent=0); pickle.dump(dict(E=E, ART=ART, SALAS=SALAS), open(os.path.join(R, 'PROJECT_DATABASE/saida/modelo.pkl'), 'wb'))
fase1 = sum(a['tot'] for k, a in ART.items() if not k.startswith('F2')); print('elementos', len(E), '| triângulos', sum(len(e['t']) for e in E), '| custo fase 1', round(fase1), '| ligado a elementos', round(sum(e['custo'] for e in E if e['act'] != 'f2')))
print(collections.Counter(e['disc'] for e in E)); print(collections.Counter(e['est'] for e in E)); print('peças sem uso', [n for n in PV if n not in usadas])
for a, d in ART.items():
    if d['qty_modelo'] is not None and d['un'] in ('m²', 'm³', 'kg', 'm', 'un'): print(f"{a:6} {d['des'][:52]:52} mapa {d['qty']:>8} {d['un']:3} modelo {d['qty_modelo']:>9} {100*(d['qty_modelo']/d['qty']-1):+6.0f} %")
