"""Geometria elementar para o gerador BIM. Coordenadas da planta: x nascente, y Sul, z cima (m, relativo ao piso acabado do r/c)."""
import math, numpy as np
from shapely.geometry import Polygon, LineString, box as sbox
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles as cdt
def polis(g):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > 1e-6 else []
    return [p for h in getattr(g, 'geoms', []) for p in polis(h)]
class M:
    """acumulador de malha; guarda também as caixas simples (para interferências e quantidades)"""
    def __init__(s): s.v = []; s.t = []; s.n = 0; s.cx = []; s.bar = []; s.vol = 0.; s.suave = False
    def add(s, v, t): v = np.asarray(v, float).reshape(-1, 3); s.v.append(v); s.t.append(np.asarray(t, int).reshape(-1, 3)+s.n); s.n += len(v); return s
    def box(s, x0, y0, z0, x1, y1, z1):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        if min(x1-x0, y1-y0, z1-z0) < 1e-5: return s
        s.cx.append((x0, y0, z0, x1, y1, z1)); s.vol += (x1-x0)*(y1-y0)*(z1-z0)
        return s.add([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], CAIXA)
    def ext(s, poly, f):
        """extrusão: poly em (u, w); f(u, w, k) -> xyz com k = 0 e 1"""
        for p in polis(poly):
            for t in cdt(p).geoms:
                c = list(t.exterior.coords)[:3]
                for k in (0, 1): s.add([f(a, b, k) for a, b in c], [(0, 1, 2)])
            for r in (p.exterior, *p.interiors):
                c = list(r.coords)
                for (a, b), (d, e) in zip(c, c[1:]): s.add([f(a, b, 0), f(d, e, 0), f(d, e, 1), f(a, b, 1)], [(0, 1, 2), (0, 2, 3)])
        return s
    def laje(s, poly, z0, z1): s.vol += poly.area*abs(z1-z0); return s.ext(poly, lambda x, y, k: (x, y, z1 if k else z0))
    def incl(s, poly, f0, f1): return s.ext(poly, lambda x, y, k: (x, y, (f1 if k else f0)(x, y)))
    def parede(s, poly, eixo, c0, c1):
        s.vol += poly.area*abs(c1-c0); return s.ext(poly, (lambda u, z, k: (u, c1 if k else c0, z)) if eixo == 'h' else (lambda u, z, k: (c1 if k else c0, u, z)))
    def barra(s, p, q, w, h, eco=None):
        """barra entre p e q; w na horizontal, h na perpendicular; eco: chapa de espessura eco (perfil C/U aberto)"""
        p, q = np.array(p, float), np.array(q, float); d = q-p; L = np.linalg.norm(d)
        if L < 1e-4: return s
        d /= L; a = np.cross(d, (0, 0, 1.)); a = np.array((1., 0, 0)) if np.linalg.norm(a) < 1e-3 else a/np.linalg.norm(a); b = np.cross(a, d)
        def cx(a0, a1, b0, b1): s.add([o+a*i+b*j for o in (p, q) for i, j in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))], CAIXA); s.vol += (a1-a0)*(b1-b0)*L
        if not eco: cx(-w/2, w/2, -h/2, h/2)
        elif eco[0] == 'C': t = eco[1]; cx(-w/2, -w/2+t, -h/2, h/2); cx(-w/2+t, w/2, h/2-t, h/2); cx(-w/2+t, w/2, -h/2, -h/2+t)
        elif eco[0] == 'I': tw, tf = eco[1:]; cx(-tw/2, tw/2, -h/2+tf, h/2-tf); cx(-w/2, w/2, h/2-tf, h/2); cx(-w/2, w/2, -h/2, -h/2+tf)
        mn, mx = np.minimum(p, q), np.maximum(p, q); e = np.abs(a)*w/2+np.abs(b)*h/2; (s.cx.append((*(mn-e), *(mx+e))) if np.max(np.abs(d)) > .999 else s.bar.append((*p, *q, min(w, h)/2))); return s
    def tubo(s, pts, r, n=8):
        P = [np.array(p, float) for p in pts]; P = [p for i, p in enumerate(P) if i == 0 or np.linalg.norm(p-P[i-1]) > 1e-4]
        for p, q in zip(P, P[1:]):
            d = q-p; L = np.linalg.norm(d); d = d/L; a = np.cross(d, (0, 0, 1.)); a = np.array((1., 0, 0)) if np.linalg.norm(a) < 1e-3 else a/np.linalg.norm(a); b = np.cross(a, d)
            c = [a*math.cos(6.2832*i/n)*r+b*math.sin(6.2832*i/n)*r for i in range(n)]; s.add([o+k for o in (p-d*r*.4, q+d*r*.4) for k in c], [t for i in range(n) for t in ((i, (i+1) % n, n+(i+1) % n), (i, n+(i+1) % n, n+i))]+[(0, i+1, i) for i in range(1, n-1)]+[(n, n+i, n+i+1) for i in range(1, n-1)])
        s.suave = n >= 8; return s
    def cil(s, x, y, z0, z1, r, n=20): s.vol += math.pi*r*r*abs(z1-z0); return s.tubo([(x, y, z0), (x, y, z1)], r, n)
    def fim(s): return (np.vstack(s.v), np.vstack(s.t)) if s.v else (np.zeros((0, 3)), np.zeros((0, 3), int))
CAIXA = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
def linhas(g):
    """troços retos de um conjunto de linhas ortogonais: [(eixo, c, a, b)]"""
    from collections import defaultdict
    D = defaultdict(list)
    for l in ([g] if g.geom_type == 'LineString' else [x for x in g.geoms if x.geom_type == 'LineString']):
        c = list(l.coords)
        for (a, b), (d, e) in zip(c, c[1:]):
            if abs(b-e) < 1e-6: D['h', round(b, 3)].append(sorted((a, d)))
            elif abs(a-d) < 1e-6: D['v', round(a, 3)].append(sorted((b, e)))
    R = []
    for (ax, c), S in D.items():
        S.sort(); cur = list(S[0])
        for a, b in S[1:]:
            if a <= cur[1]+1e-6: cur[1] = max(cur[1], b)
            else: R.append((ax, c, *cur)); cur = [a, b]
        R.append((ax, c, *cur))
    return sorted(R)
