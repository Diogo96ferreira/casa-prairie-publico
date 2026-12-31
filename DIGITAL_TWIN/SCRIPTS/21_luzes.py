"""Luz artificial da visita: um ponto por cada foco do projeto (mesma posição do modelo 3D). Regula a força de cada um para o chão da divisão ficar com luz uniforme.
Escreve public/dados/luzes.json: {zona: {a: luz devolvida pelas paredes, f: [[x, altura, y, força]]}}; força > 0 aponta para baixo, < 0 lanterna (fórmula igual à de materiais.js)."""
import json, os, sys, numpy as np
def regula(M, v, lo, hi):
    """mínimos quadrados com limites, por coordenadas"""
    x = np.ones(M.shape[1]); Q = M.T@M; c = M.T@v
    for _ in range(400):
        for i in range(len(x)): x[i] = np.clip(x[i]+(c[i]-Q[i]@x)/Q[i, i], lo, hi)
    return x
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J = lambda *p: json.load(open(os.path.join(R, *p), encoding='utf8'))
ZN = J('BLENDER', 'visita', 'cozido', 'geo.json')['zonas']; P3 = J('..', 'preview3d', '_src', 'pontos3d.json'); PJ = {q['tag']: q for q in J('..', '_src', 'v2', 'instalacoes_resumo.json')['posicoes'] if 'Ponto de luz' in q['elem']}
ALT = {'Hall': 3.55, 'Sala': 3.25, 'Cozinha': 1.9, 'Jantar': 1.76, 'Escritório': 2.1, 'Suite': 5.1, 'Quarto 2': 5.1, 'Quarto 3': 5.1}   # altura do papel das lanternas (mobiliar.py, pontos3d.py)
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(R, '..', '_src', 'v2')); import eletrica as EL
AR = {(d['piso'].replace('/', '')[-2:], d['div']): d['area'] for d in J('..', '_src', 'v2', 'instalacoes_resumo.json')['pontos_por_divisao']}
def lux(L): return .4*sum(EL.pot(PJ[l[4]]['elem'][14:])[1] for l in L)/sum({d: a for (_, d), a in AR.items() if d in {PJ[l[4]]['div'] for l in L}}.values())
Z = {}
for p in P3:
    q = PJ.get(p['tag'])
    if not q or 'prateleiras' in q['elem']: continue
    e = q['elem']; lan = p['at'] is None; x, y, h = p['at'] or (q['x'], q['y'], ALT[q['div']]); ap = 'aplique' in e
    if ap: tipo, h0 = ('degrau', .03) if 'degrau' in e else ('espelho', .25), h
    else: tipo = ('lanterna', .5) if lan else ('foco', 1.)
    m = next((z for g in (0, .3) for z in ZN if z[0] != 'entrada' and z[1]-g <= x <= z[4]+g and z[2]-g <= y <= z[5]+g and z[3] <= h-.02 <= z[6]), None)
    if q['div'] == 'Entrada' and not ap: m = next(z for z in ZN if z[0] == 'entrada')
    if q['div'] == 'Hall' and lan: m = next(z for z in ZN if z[0] == 'passadico')
    assert m, (p, q['div']); Z.setdefault(m[0], []).append((x, y, h-.04, tipo, p['tag']))
def f(L, X, Y, z0):
    C = []
    for x, y, h, (t, _), _ in L:
        dx, dy, dz = x-X, y-Y, h-z0; d2 = dx*dx+dy*dy+dz*dz; r = 1/np.sqrt(d2+.01); c = np.maximum(dz*r*.92+.08, 0); C.append(c*(np.maximum(dz*r, 0)/(d2+.5) if t == 'foco' else .5/(d2+1.2)))
    return np.array(C).T
G = {z[0]: z for z in ZN}; out = {}
for grupo in [['hall', 'entrada'], *[[z] for z in Z if z not in ('hall', 'entrada')]]:
    L = [(l, n) for n in grupo for l in Z[n]]; b = G[grupo[0]]; z0 = 3. if b[3] > 2 else 0.; X, Y = [a.ravel() for a in np.meshgrid(np.arange(b[1]+.3, b[4]-.2, .2), np.arange(b[2]+.3, b[5]-.2, .2))]
    if b[0] == 'passadico': k = (Y > 1.5); X, Y = X[k], Y[k]                         # o resto é vazio sobre o hall
    A = f([l for l, _ in L], X, Y, z0); peso = np.array([l[3][1] for l, _ in L]); e = lux([l for l, _ in L]); ALVO = .27*(max(e, 200 if grupo[0] in ('hall', 'passadico') else 0)/200)**.6; AMB = .55*ALVO; w0 = peso*ALVO/(A@peso).mean(); u0 = (A@w0+AMB)
    lam = .12*ALVO*np.sqrt(len(X)); r = regula(np.vstack([A*w0, np.eye(len(L))*lam]), np.r_[np.full(len(X), ALVO), np.full(len(L), lam)], .35, 2.2); w = w0*r; w *= ALVO/(A@w).mean(); u = A@w+AMB
    print('%-14s %3.0f lux  focos %2d  mín/média %.2f -> %.2f   máx/média %.2f' % ('+'.join(grupo), e, len(L), np.percentile(u0, 2)/u0.mean(), np.percentile(u, 2)/u.mean(), np.percentile(u, 98)/u.mean()))
    for (l, n), v in zip(L, w): out.setdefault(n, dict(a=round(AMB, 4), f=[]))['f'].append([round(l[0], 3), round(l[2], 3), round(l[1], 3), round(float(v if l[3][0] == 'foco' else -v), 4)])
for a, b in (('jan', 'janr'), ('gar', 'garr')): out[a]['f'] += out[b]['f']; out[b] = dict(a=out[a]['a'], com=a)       # recantos abertos: a luz passa de um lado para o outro
print('sem luz', [z for z in G if z not in out], 'pontos', sum(len(v.get('f', [])) for v in out.values())); out = dict(sorted(out.items(), key=lambda kv: 'com' in kv[1])); json.dump(out, open(os.path.join(R, 'APPLICATION', 'public', 'dados', 'luzes.json'), 'w', encoding='utf8'))
