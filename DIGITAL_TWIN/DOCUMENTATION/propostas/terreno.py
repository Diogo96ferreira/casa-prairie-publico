"""Terreno mais plano, com a casa 2,4 m para norte (implantação A) e o canil junto ao acesso: três hipóteses em planta e corte. Terreno natural aproximado (plano EU-DEM)."""
import sys, os; sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '../../../_src')]
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import lote as L, implantacao as I, terreno_contas as K
X, Y = K.X, K.Y
def zona(ffl, pads, tal=2.0):
    """patamares planos com taludes suaves plantados (2:1); o resto fica como está"""
    N = L.nat(X, Y)-ffl; Z = N.copy(); plano = np.zeros_like(N, bool)
    for x0, y0, x1, y1, z in pads:
        d = np.hypot(np.maximum(np.maximum(x0-X, X-x1), 0), np.maximum(np.maximum(y0-Y, Y-y1), 0)); w = np.abs(N-z)*tal+.05; m = (d < w) & (d > 0) & ~plano
        Z[m] = np.where(np.abs(z+(N-z)*np.minimum(1, d/w)-N)[m] > np.abs(Z-N)[m], (z+(N-z)*np.minimum(1, d/w))[m], Z[m]); q = d == 0; Z[q] = z; plano |= q
    return Z, plano
F = [171.49, 172.5, 172.5]; T = np.ones_like(X, bool)
P3 = [(-4.0, -18.3, 19.4, 19.4, 0), (19.4, -18.3, 35.5, -4.4, 0), (19.4, -3.0, 35.5, 13.2, -1.8), (-1.0, 21.6, 19.4, 30.0, -2.6)]
Zs = [np.zeros_like(X), np.where((Y > 21.6) | ((X > 19.6) & (Y > -4)), -2.4, 0.)]; Z3, pl3 = zona(F[2], P3); Zs.append(Z3)
def contas(i):
    if i < 2: r = K.res(F[i], Zs[i]); return dict(r, plano=100)
    N = L.nat(X, Y)-F[2]; d = N-Z3; e = d[d > 0].sum()*.25; a = -d[d < 0].sum()*.25
    # muros onde o terreno mexido não chega à cota natural
    b = np.concatenate([np.abs(d[q]) for q in (np.s_[0], np.s_[-1], np.s_[:, 0], np.s_[:, -1])]); w = np.abs(N[(K.ys > -18.3) & (K.ys < 0), np.argmin(abs(K.xs+4))]); h = np.concatenate([b[b > .4], w[w > .4], np.full(66, 1.8)])   # limites do lote + lado poente do pátio + degrau de 33 m até à horta (passo de 0,5 m)
    M = (h*.5*292*np.maximum(1, h/2.8)).sum(); c = e*9.5+a*10.5+max(0, a-e)*12+max(0, e-a)*8
    return dict(esc=round(e), ate=round(a), muro_m2=round(h.sum()*.5), alt=[round(float(h.max()), 1), 1.8], muros=round(M, -3), terras=round(c, -3), total=round(M+c, -3), plano=round(100*pl3.mean()))
C = [contas(i) for i in range(3)]
if __name__ == '__main__':
    for c in C: print(c)
    NOM = ['1. Tudo num só nível', '2. Dois níveis planos', '3. Zonas planas e taludes suaves nos bordos']
    f = plt.figure(figsize=(24, 13.5)); f.patch.set_facecolor('#fbfaf7'); G = f.add_gridspec(2, 3, height_ratios=[2.9, 1], left=.02, right=.985, top=.94, bottom=.07, wspace=.06, hspace=.06)
    for i in range(3):
        a = f.add_subplot(G[0, i]); I.desenha(a, 1, .85); a.set_title(NOM[i], fontsize=17, weight='bold')
        base = [q for q in a.patches][0]; base.set_facecolor('#dfe8cf')
        rel = Zs[i]; pl = T if i < 2 else pl3; niv = np.where(pl, rel, np.nan)
        a.contourf(X, Y, niv, levels=[-3.2, -2.1, -1, .2], colors=['#c9d8ee', '#dbe7c4', '#f1ead2'], alpha=.75, zorder=.5)
        if i == 1: a.plot([19.6, 19.6, 36], [21.6, -4, -4], color='#6b4a2b', lw=4, zorder=7); a.plot([-14, 19.6], [21.6]*2, color='#6b4a2b', lw=4, zorder=7)
        if i == 2: a.plot([19.5, 19.5, 35.5], [13.2, -3.7, -3.7], color='#6b4a2b', lw=4, zorder=7)
        s = f.add_subplot(G[1, i]); x0 = 8.25; k = np.argmin(abs(K.xs-x0)); y = K.ys; n = L.nat(x0, y)-F[i]; z = Zs[i][:, k]
        s.fill_between(y, -8, z, color='#d9c9a8'); s.plot(y, n, '--', color='#8a3b1d', lw=1.8); s.plot(y, z, color='#3d2f1a', lw=2.2)
        for (u, v) in ((y[0], (n[0], z[0])), (y[-1], (n[-1], z[-1]))):
            if abs(v[0]-v[1]) > .4: s.plot([u, u], v, color='#b02a2a', lw=6, solid_capstyle='butt'); s.text(u+(.6 if u < 0 else 0), sum(v)/2 if u < 0 else min(v)-.9, f'muro {abs(v[0]-v[1]):.1f} m'.replace('.', ','), ha='left' if u < 0 else 'right', va='center', color='#b02a2a', fontsize=12, weight='bold', bbox=dict(fc='white', ec='none', alpha=.8, pad=1))
        s.fill_between([-2.4, 6.0], 0, 5.4, color='#f7f3ea', ec='#333', lw=1.5); s.text(1.8, 2.5, 'Casa', ha='center', fontsize=12, weight='bold'); zp = z[np.argmin(abs(y-25))]; s.fill_between([23.6, 27.6], zp-1.4, zp-.05, color='#7cc3de', ec='#2b7f9e', zorder=5); s.text(25.6, zp+.5, 'Piscina', ha='center', fontsize=11)
        s.set_xlim(-19.4, 31.4); s.set_ylim(-8, 7.2); s.set_aspect(1.35); s.axis('off'); s.text(-19, 6.3, 'Corte norte–sul a meio da casa · tracejado: terreno atual', fontsize=10.5, color='#555')
    f.text(.5, .025, 'Cores: altura de cada zona plana (creme: nível da casa; verde e azul: mais abaixo). Castanho: muro entre níveis. Estudo prévio: o terreno natural é uma aproximação e falta o levantamento topográfico.', ha='center', fontsize=12, color='#555')
    f.savefig(os.path.join(H, 'terreno.png'), dpi=90)
    with PdfPages(os.path.join(H, 'terreno.pdf')) as p: p.savefig(f)
