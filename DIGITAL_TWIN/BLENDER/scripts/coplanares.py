"""Procura superfícies de peças diferentes no mesmo plano (tremem ou piscam na visita). Lê a malha final da visita. Com "corrige", recua 1,5 mm a peça que deve ficar por trás. Uso: python -X utf8 coplanares.py [corrige]"""
import sys, json, os, collections, numpy as np
from shapely.geometry import Polygon
from shapely.strtree import STRtree
from shapely.ops import unary_union
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'visita', 'cozido'); g = json.load(open(D+'/geo.json', encoding='utf8')); M = np.memmap(D+'/geo.bin', 'u1', 'r'); G = collections.defaultdict(list); COR = 'corrige' in sys.argv
TRAS = ['sombra', 'zinco', 'aluminio', 'rodape', 'laj_ext', 'escada_mad', 'preto_mate', 'frentes_coz', 'pedra_ext', 'tijolo', 'teto', 'parede']      # em caso de empate, a primeira da lista fica por trás
MOVE = {}
for i, m in enumerate(g['malhas']):
    if m['c'] in ('inst', 'livre', 'passa'): continue
    v = np.frombuffer(M[m['v'][0]:sum(m['v'])].tobytes(), 'f4').reshape(-1, 13)[:, :3].astype(float); t = np.frombuffer(M[m['i'][0]:sum(m['i'])].tobytes(), 'u4').reshape(-1, 3); T = v[t]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); a = np.linalg.norm(n, axis=1)
    for k in np.where(a > .003)[0]:
        ax = int(np.abs(n[k]).argmax())
        if abs(n[k, ax]) < .9999*a[k]: continue
        c = T[k].mean(0)
        if not (-1.6 < c[0] < 18.5 and -8.9 < c[1] < 9.2 and c[2] < 6): continue
        P = Polygon(np.delete(T[k], ax, 1))
        if P.is_valid: G[ax, round(T[k][:, ax].mean()/.0007)].append((P, m['m'], m['c'], m['z'], np.sign(n[k, ax]), (m.get('porta') or {}).get('n'), i, k, T[k][:, ax].mean(), t[k]))
R = collections.defaultdict(list)
for (ax, q), F in G.items():
    H = F+G.get((ax, q+1), []); tr = STRtree([f[0] for f in H])
    for i, f in enumerate(F):
        for j in tr.query(f[0]):
            h = H[j]
            if j <= i or (h[1], h[2], h[5]) == (f[1], f[2], f[5]): continue
            I = f[0].intersection(h[0])
            gap = abs(f[8]-h[8])
            if gap > .0003 or f[4] != h[4]: continue                         # folga propositada (juntas, frisos) ou faces de costas
            if I.area > .0008:
                p = min((TRAS.index(e[1]) if e[1] in TRAS else 99, n_, e) for n_, e in enumerate((f, h)))[2]
                for q_ in p[9]: MOVE[p[6], int(q_), ax] = -p[4]*.0015
                R[ax, round(q*.0007, 2), *sorted((f'{f[1]}/{f[2]}', f'{h[1]}/{h[2]}')), 'mesmo lado' if f[4] == h[4] else 'costas'].append(I)
for k, L in sorted(R.items(), key=lambda k: -sum(i.area for i in k[1])):
    if k[4] == 'costas': continue
    b = unary_union(L).bounds; print('xyz'[k[0]], k[1], k[2], '|', k[3], k[4], round(sum(i.area for i in L), 3), 'm2', [round(x, 2) for x in b])
if COR and MOVE:
    W = np.memmap(D+'/geo.bin', 'u1', 'r+')
    for (i, q, ax), d in MOVE.items(): o = g['malhas'][i]['v'][0]+q*52+ax*4; W[o:o+4] = np.frombuffer(np.float32(np.frombuffer(W[o:o+4].tobytes(), 'f4')[0]+d).tobytes(), 'u1')
    W.flush(); print('recuados', len(MOVE), 'vértices')
