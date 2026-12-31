"""Casa recuada para norte e entrada dos carros mais curta: atual, A (casa igual, 2,4 m para norte) e B (casa espelhada, garagem virada à rua, 5 m para norte). Estudo prévio."""
import sys, os; sys.dont_write_bytecode = True
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '../../../_src')]
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle as R, Circle as C
from matplotlib.backends.backend_pdf import PdfPages
import lote as L
VED = '#d9480f'; AC = '#cfc8ba'
VIAS = [[(-3, -15.8, 36, -11.2), (-3, -11.2, 5.8, -8.8)], [(5.8, -18.2, 36, -14.7), (-3, -18.2, 5.8, -11.2)], [(17.4, -12.9, 36, -6.9)]]
AREA = [sum((c-a)*(d-b) for a, b, c, d in v) for v in VIAS]; REC = [0, 2.4, 5.0]
def desenha(ax, op, k=1.0):
    r = lambda q, fc, ec='#777', lw=.8, z=2: ax.add_patch(R(q[:2], q[2]-q[0], q[3]-q[1], fc=fc, ec=ec, lw=lw, zorder=z))
    t = lambda x, y, s, f=8, c='#222', **a: ax.text(x, y, s, ha='center', va='center', fontsize=f*k, color=c, zorder=9, **a)
    s = REC[op]; esp = op == 2; X = (lambda x: 16-x) if esp else (lambda x: x)
    def cr(q, fc, ec='#777', lw=.8, z=2): a, c = sorted((X(q[0]), X(q[2]))); r((a, q[1]-s, c, q[3]-s), fc, ec, lw, z)
    r((-14, -19, 36, 31), '#e6eed9', '#444', 1.4, 0); r((36.5, -19, 40, 31), '#cfcfcf', '#cfcfcf', z=0); t(38.3, 6, 'Rua do Marcolino', 9, rotation=90)
    for v in VIAS[op]: r(v, AC, AC, z=1)
    t(*[(20, -13.5), (21, -16.45), (27, -9.9)][op], f'Entrada dos carros: {AREA[op]:.0f} m²', 9, weight='bold')
    a, c = sorted((X(8), X(9.8))); r((a, [-11.2, -14.7, -17.2][op], c, -2.2-s), '#dcd7cd', '#dcd7cd', z=1)
    if esp: r((a, -18.3, 36, -17.1), '#dcd7cd', '#dcd7cd', z=1); t(25.5, -17.7, 'caminho a pé', 6.5)
    for q in ((-1.4, -8.8, 5.4, 0), (5.4, -2.2, 12.6, 0), (-1, 0, 17, 8.4)): cr(q, '#f7f3ea', '#f7f3ea', z=3)
    ax.plot([X(x) for x in (-1.4, 5.4, 5.4, 12.6, 12.6, 17, 17, -1, -1, -1.4, -1.4)], [y-s for y in (-8.8, -8.8, -2.2, -2.2, 0, 0, 8.4, 8.4, 0, 0, -8.8)], color='#333', lw=2, zorder=4)
    ax.plot(*([[17.4]*2, [-12.6, -7.4]] if esp else [[-.6, 4.6], [-8.8-s]*2]), color='#e0a030', lw=5, zorder=5)
    t(X(2), -4.6-s, 'Garagem'); t(8, 3.4-s, 'Casa', 13, weight='bold'); cr((-1, 8.4, 17, 12.4), '#d9c3a0'); t(8, 10.4-s, 'Terraço'); ax.plot([X(5.8), X(12.4)], [8.4-s]*2, color='#2b8ac6', lw=3.5, zorder=5)
    for i in range(7): r((21.4+i*1.8, -1.6, 22.6+i*1.8, 3.4), '#b8955f')
    r((21.4, 4.4, 33.6, 8.3), '#c9ad7c'); t(27.5, 6.3, 'Horta'); r((20, 10.6, 34, 12.6), '#c8dba9'); t(27, 11.6, 'Latada')
    pos = {a[0]: (a[3], a[4]) for a in L.ORCHARD}
    if op: pos.update(S3=(-2, 27), S4=(-11.3, -9.2), S5=(-6.3, -9.2), S6=(18.1, 21.2), S7=(18.1, 27))
    for x, y in pos.values(): ax.add_patch(C((x, y), 1.75, fc='#9cc27a', ec='#5d8a3f', lw=.8, zorder=3))
    est, can, pis = [((22.5, -9.5, 31.5, -5), (-11, -4, -4, 6), (4, 15, 14, 19)), ((-10.6, -4.6, -6.1, 4.4), (23, -11.6, 33, -4.6), (4, 23.6, 14, 27.6)), ((-10.6, -4.6, -6.1, 4.4), (19.5, -6.5, 35, -2.0), (4, 23.6, 14, 27.6))][op]
    r(est, '#e8f4f6', '#5b8a94', 1.2, 4); t((est[0]+est[2])/2, (est[1]+est[3])/2, 'Estufa', rotation=90 if op else 0)
    r(can, '#eadfc6', '#7a5a2b', 1.6, 4); t((can[0]+can[2])/2, (can[1]+can[3])/2, 'Canil\n70 m²', 9, weight='bold')
    if op:
        y0 = 13.2-s; r((-1, y0, 17, 19.1), '#cfe3b0', '#8fb068', z=1); t(6.2, (y0+19.1)/2, f'Relvado\n18 × {19.1-y0:.0f} m', 10); r((1.5, 21.8, 15.6, 29.6), '#e4dccb', VED, 2.6, 2); r((6.9, 21.55, 8.1, 22.05), 'white', VED, 1.6, 6); r((6.9, 19.1, 8.1, 21.6), '#cbbfa8')
    else: r((2.4, 13.7, 15.6, 20), '#e4dccb', z=1)
    r(pis, '#7cc3de', '#2b7f9e', 1.4, 5); t(9, (pis[1]+pis[3])/2, 'Piscina', 10, weight='bold')
    ax.annotate('', (14, pis[1]), (14, 8.4-s), arrowprops=dict(arrowstyle='<->', color='#b02a2a', lw=1.6), zorder=8); ax.text(14.3, 14.2, f'{pis[1]-8.4+s:.1f} m'.replace('.', ','), fontsize=9*k, color='#b02a2a', weight='bold', va='center', zorder=9, bbox=dict(fc='white', ec='none', pad=1.2, alpha=.85))
    ax.set_xlim(-14.6, 40.2); ax.set_ylim(31.6, -19.6); ax.set_aspect('equal'); ax.axis('off'); ax.annotate('N', (-12.9, -18.6), (-12.9, -15.4), ha='center', fontsize=10*k, arrowprops=dict(arrowstyle='->', lw=1.6), zorder=9)
N = ['Como está', 'A: casa igual, 2,4 m mais para norte', 'B: casa espelhada, garagem virada à rua, 5 m para norte']; nota = 'Estudo prévio. Risca amarela: portão da garagem. Distâncias aos limites e manobras por confirmar; terreno aproximado, por falta de levantamento topográfico.'
if __name__ == '__main__':
    with PdfPages(os.path.join(H, 'implantacao.pdf')) as pdf:
        f, A = plt.subplots(1, 3, figsize=(24, 9)); f.patch.set_facecolor('#fbfaf7')
        for i, a in enumerate(A): desenha(a, i, .85); a.set_title(N[i], fontsize=15, weight='bold')
        f.text(.5, .03, nota, ha='center', fontsize=11, color='#555'); f.subplots_adjust(.01, .06, .99, .93, .03); f.savefig(os.path.join(H, 'implantacao.png'), dpi=95); pdf.savefig(f); plt.close(f)
        for i in (1, 2):
            f, a = plt.subplots(figsize=(14, 13.4)); f.patch.set_facecolor('#fbfaf7'); desenha(a, i, 1.35); a.set_title(N[i], fontsize=19, weight='bold'); f.text(.5, .02, nota, ha='center', fontsize=10, color='#555'); f.subplots_adjust(.01, .04, .99, .95); f.savefig(os.path.join(H, f'implantacao_{"_AB"[i]}.png'), dpi=95); pdf.savefig(f); plt.close(f)
    print([round(a) for a in AREA])
