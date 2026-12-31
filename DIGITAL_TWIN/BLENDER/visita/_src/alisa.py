"""Tira as manchas de ruído que sobram na luz gravada, sem misturar superfícies nem apagar sombras.
Lê luz_<camada>.npy, guarda a original em luz_<camada>.antes.npy e escreve por cima. Uso: python alisa.py int1 [int2]"""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw
C = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/cozido/'; LU = np.array([.3, .6, .1], 'f4')
def ids(c, n):
    """identificador do plano a que cada ponto da imagem pertence (0 = vazio)"""
    g = json.load(open(C+'geo.json', encoding='utf8')); M = np.memmap(C+'geo.bin', 'u1', 'r'); im = Image.new('I', (n, n)); d = ImageDraw.Draw(im); K = {}; E = Image.new('L', (n, n)); de = ImageDraw.Draw(E)
    for m in g['malhas']:
        if m['c'] != c: continue
        v = np.frombuffer(M[m['v'][0]:sum(m['v'])].tobytes(), 'f4').reshape(-1, 13); t = np.frombuffer(M[m['i'][0]:sum(m['i'])].tobytes(), 'u4').reshape(-1, 3)
        for a in t:
            p = v[a, :3]; w = np.cross(p[1]-p[0], p[2]-p[0]); l = np.linalg.norm(w)
            if l < 1e-9: continue
            alt = l/max(np.linalg.norm(p[i]-p[i-1]) for i in range(3))
            if alt < .008: continue                                   # arestas boleadas: usam a luz da face vizinha
            w = w/l; k = K.setdefault((m['z'], m['m'], *np.round(w, 1)+0., round(float(w@p[0]), 2)), len(K)+1); t_ = [tuple(x) for x in v[a, 8:10]*n]; d.polygon(t_, fill=k); de.polygon(t_, fill=1 if alt < .13 else 0)
    return np.asarray(im).astype('i4'), np.asarray(E) > 0
def rola(a, dy, dx): return np.roll(a, (dy, dx), (0, 1))
def alisa(L, I, sig=.07, passos=None):
    passos = passos or ((1, 2, 4, 8, 16) if len(L) > 4096 else (1, 2, 4, 8))
    for _ in range(6):                                              # estende às margens
        for s in ((0, 1), (0, -1), (1, 0), (-1, 0)): I = np.where(I == 0, rola(I, *s), I)
    k = (1, 4, 6, 4, 1)
    for p in passos:
        y = np.log(np.maximum(L@LU, 1e-4)); S = np.zeros_like(L); W = np.zeros_like(y)
        for i in range(5):
            for j in range(5):
                s = ((i-2)*p, (j-2)*p); w = k[i]*k[j]*(rola(I, *s) == I)*np.exp(-((rola(y, *s)-y)/sig)**2/2); w = w.astype('f4'); W += w; S += rola(L, *s)*w[..., None]
        L = np.where((I > 0)[..., None], S/np.maximum(W, 1e-6)[..., None], L).astype('f4')
    return L
if __name__ == '__main__':
    for c in sys.argv[1:]:
        f = C+'luz_%s.npy' % c; b = C+'luz_%s.antes.npy' % c; L = np.load(f).astype('f4'); I, E = ids(c, len(L)); ch = (L@LU) > 1e-4; print(c, 'preenchido: normal', ch[I > 0].mean().round(3), 'invertido', ch[::-1][I > 0].mean().round(3), flush=True)
        if ch[::-1][I > 0].mean() > ch[I > 0].mean()+.02: I, E = I[::-1], E[::-1]
        np.save(b, L.astype('f2')); sg = np.where(E, .35, .12 if c == 'mob' else .07).astype('f4'); R = alisa(L, I, sg);      # peças estreitas (aros, caixilhos): mais ruído, filtro mais forte
        np.save(f, R.astype('f2')); np.save(C+'ids_%s.npy' % c, I); print(c, 'media', L.mean(), R.mean())
