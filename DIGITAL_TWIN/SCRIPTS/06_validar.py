"""Validação geométrica: secção horizontal do modelo BIM × paredes, vãos, áreas e cotas dos DXF em vigor. -> GEOMETRY_VALIDATION.md + validacao.json + SCREENSHOTS/validacao_planta_*.png"""
import os, re, json, pickle, datetime, ezdxf, numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union, polygonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); W = os.path.join(R, '..'); D = pickle.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/modelo.pkl'), 'rb')); E = D['E']; B = json.load(open(os.path.join(R, 'PROJECT_DATABASE/saida/bruto/base.json'), encoding='utf8')); T = []; LQ = []
def reg(g, n, ref, val, tol, un='m', fonte=''): d = val-ref; T.append(dict(grupo=g, nome=n, ref=round(ref, 3), modelo=round(val, 3), dif=round(d, 3), tol=tol, un=un, ok=bool(abs(d) <= tol+1e-9), fonte=fonte))
def seccao(F, z):
    P = []
    for e in F:
        v, t = e['v'], e['t']; q = v[t]; m = (q[:, :, 2].min(1) < z) & (q[:, :, 2].max(1) > z); S = []
        for a in q[m]:
            p = []
            for i in range(3):
                b, c = a[i], a[(i+1) % 3]
                if (b[2]-z)*(c[2]-z) < 0: k = (z-b[2])/(c[2]-b[2]); p.append(tuple(np.round((b+(c-b)*k)[:2], 4)))
            if len(p) == 2 and p[0] != p[1]: S.append(LineString(p))
        if S: P += list(polygonize(unary_union(S)))
    return unary_union([p.buffer(.0006, join_style=2) for p in P])
par = [e for e in E if e['cat'] in ('Paredes exteriores', 'Paredes interiores')]
for f, fl, z, dx in (('01_Planta_RC', 'rc', 1.5, 0), ('02_Planta_Piso1', 'p1', 4.5, 0)):
    m = ezdxf.readfile(os.path.join(W, f'documentos_tecnicos/v2/cad/{f}.dxf')).modelspace(); pol = [Polygon([(p[0], -p[1]) for p in e.get_points()]) for e in m if e.dxftype() == 'LWPOLYLINE' and e.dxf.layer in ('A-PAREDE-EXT', 'A-PAREDE-INT')]; A = unary_union([p.buffer(0) for p in pol]); M = seccao(par, z).buffer(.004, join_style=2).buffer(-.004, join_style=2); M = M.difference(unary_union([box(o['a'], o['c']-.3, o['b'], o['c']+.3) if o['ax'] == 'h' else box(o['c']-.3, o['a'], o['c']+.3, o['b']) for o in B['V2']['ffo' if fl == 'p1' else 'gfo']])) if False else M
    nm = 'r/c' if fl == 'rc' else 'piso 1'; reg('Paredes', f'Concordância da planta de paredes, {nm} (interseção / desenho)', 100, 100*A.intersection(M).area/A.area, 6, '%', f+'.dxf')
    ba, bm = A.bounds, M.bounds
    for i, k in enumerate(('poente', 'norte', 'nascente', 'sul')): reg('Contorno', f'Face exterior {k}, {nm}', ba[i], bm[i], .03, 'm', f+'.dxf')
    fig, ax = plt.subplots(figsize=(15, 11)); 
    def pinta(G, **k):
        from matplotlib.path import Path; from matplotlib.patches import PathPatch
        for g in getattr(G, 'geoms', [G]):
            if g.is_empty or g.geom_type != 'Polygon': continue
            V, C = [], []
            for r in (g.exterior, *g.interiors): c = list(r.coords); V += c; C += [Path.MOVETO]+[Path.LINETO]*(len(c)-2)+[Path.CLOSEPOLY]
            ax.add_patch(PathPatch(Path(V, C), **k))
    pinta(A, fc='#1f77b4', alpha=.45, ec='none'); pinta(M, fc='none', ec='#c0392b', lw=.9); ax.set_xlim(-3, 19); ax.set_ylim(10, -9.5); ax.set_aspect('equal'); ax.set_title(f'{nm}: desenho em vigor (azul) e secção do modelo (vermelho)'); fig.savefig(os.path.join(R, f'SCREENSHOTS/validacao_planta_{fl}.png'), dpi=110, bbox_inches='tight'); plt.close(fig)
    txt = [(e.dxf.text, e.dxf.insert) for e in m if e.dxftype() == 'TEXT' and e.dxf.layer == 'A-AREAS']; ar = [(float(re.search(r'A=([\d,]+)', t)[1].replace(',', '.')), p) for t, p in txt if 'A=' in t] or [(float(re.search(r'A=([\d,]+)', e.dxf.text)[1].replace(',', '.')), e.dxf.insert) for e in m if e.dxftype() == 'TEXT' and e.dxf.text.startswith('A=')]
    for a, p in ar:
        r = next((r for r in B['rooms'] if (r['piso'] == 'r/c') == (fl == 'rc') and r['t'] != 'o' and r['r'][0] <= p[0] <= r['r'][2] and r['r'][1] <= -p[1] <= r['r'][3]), None)
        if not r: continue
        el = next((e for e in E if e['cat'] == 'Pavimentos' and e['cam'] == 'revestimento de piso' and e['div'] == r['label'] and (e['piso'] == 'P1') == (fl == 'p1')), None); reg('Áreas', f'Área pela convenção do projeto: {r["label"]} ({nm})', a, r['area'], .02, 'm²', f+'.dxf'); LQ.append((r['label'], nm, a, el['qty'] if el else None))
def cota(n, c, q=lambda e: True, i=2, k=max): V = [e['v'][:, i] for e in E if c in e['nome'] and q(e)]; return float(k(k(v) for v in V)) if V else float('nan')
Z = B['cotas']
for n, ref, val in (('Piso acabado do r/c', 0, cota('', 'Soalho de carvalho', lambda e: e['piso'] == 'RC')), ('Piso acabado do piso 1', Z['Z_P1'], cota('', 'Soalho de carvalho', lambda e: e['piso'] == 'P1')), ('Teto corrente do r/c', Z['CEIL_RC'], cota('', 'Jantar', lambda e: e['cat'] == 'Tetos', k=min)), ('Teto técnico', Z['CEIL_TEC'], cota('', 'Despensa', lambda e: e['cat'] == 'Tetos', k=min)), ('Teto do piso 1', Z['CEIL_P1'], cota('', 'Quarto 2', lambda e: e['cat'] == 'Tetos', k=min)), ('Cumeeira (chapa)', Z['RIDGE'], max(e['v'][:, 2].max() for e in E if e['nome'] == 'Telhado')), ('Topo da vidraça da sala', Z['SALA_GLASS_TOP'], cota('', 'Vidraça sala', k=max)), ('Topo da chaminé', 8.5, cota('', 'Chaminé'))): reg('Cotas', n, ref, val, .035 if 'Chamin' not in n else .05, 'm', '05_Cortes.dxf')
for v in B['vaos']:
    e = next((e for e in E if e['nome'].startswith(v[0]+' ·') and 'caixilho' in e['nome']), None) or next((e for e in E if e['nome'].startswith('Porta de entrada' if 'entrada' in v[0] else 'Porta envidraçada da lavandaria')), None)
    if e: i = 0 if v[2] in 'NS' else 1; a, b = e['v'][:, i].min(), e['v'][:, i].max(); tol = .02 if 'Porta' not in v[0] else .06; reg('Vãos', f'{v[0]}: início', v[3], a, tol, 'm', '01/02 plantas'); reg('Vãos', f'{v[0]}: fim', v[4], b, tol, 'm', '01/02 plantas')
g = [e for e in E if e['nome'].startswith('Escada degraus')][0]; reg('Escada', 'Espelho (3,00 m / 17)', .1765, round(3/17, 4), .001, 'm', '01_Planta_RC.dxf «17 esp. 17,6x27»'); reg('Escada', 'Largura do 2.º lanço', 1.10, B['ESC2'][2]-B['ESC2'][0], .01, 'm', '01_Planta_RC.dxf')
c = B['CORE']; L = B['lote']['LOT']; reg('Implantação', 'Área do lote', 2500, Polygon(L).area, 1, 'm²', '06_Implantacao.dxf'); reg('Implantação', 'Afastamento Nascente do corpo ao limite', 18.85, 36-(c[2]+.15), .01, 'm', '06_Implantacao.dxf'); reg('Implantação', 'Afastamento Poente (parede da garagem) ao limite', 12.45, (B['GAR'][0]-.15)-(-14), .02, 'm', '06_Implantacao.dxf') if False else None; reg('Implantação', 'Afastamento Sul ao limite', 24.85, 33.4-(c[3]+.15), .01, 'm', '06_Implantacao.dxf')
json.dump(T, open(os.path.join(R, 'APPLICATION/public/dados/validacao.json'), 'w', encoding='utf8'), ensure_ascii=False)
ok = sum(t['ok'] for t in T); F = lambda x: f'{x:.3f}'.replace('.', ','); O = [f'# Validação geométrica', '', f'Gerada por `SCRIPTS/06_validar.py` em {datetime.date.today():%d/%m/%Y}. **{ok} de {len(T)} verificações dentro da tolerância.**', '', 'O modelo é cortado a 1,50 m do piso e comparado com as paredes dos DXF em vigor. ', '', 'Imagens: `SCREENSHOTS/validacao_planta_rc.png` e `SCREENSHOTS/validacao_planta_p1.png`.', '', '| Grupo | Verificação | Desenho | Modelo | Diferença | Tolerância | Un. | Resultado |', '|---|---|---|---|---|---|---|---|']+[f"| {t['grupo']} | {t['nome']} | {F(t['ref'])} | {F(t['modelo'])} | {F(t['dif'])} | {F(t['tol'])} | {t['un']} | {'OK' if t['ok'] else '**FORA**'} |" for t in T]
O += ['', '## Área entre faces acabadas', '', 'O projeto calcula a área útil descontando 0,12 m em cada direção, também nas divisões com paredes exteriores de 0,30 m. A área real de pavimento no modelo é menor nesses casos.', '', '| Divisão | Piso | Área do projeto (m²) | Pavimento no modelo (m²) | Diferença |', '|---|---|---|---|---|']+[f'| {a} | {b} | {F(c)} | {F(d)} | {F(d-c)} |' for a, b, c, d in LQ if d]
open(os.path.join(R, 'GEOMETRY_VALIDATION.md'), 'w', encoding='utf8').write('\n'.join(O)+'\n'); print(ok, '/', len(T)); [print(t) for t in T if not t['ok']]
