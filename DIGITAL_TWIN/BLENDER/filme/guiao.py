"""Guião do filme: planos, câmaras, luz e portas. Python puro (sem bpy), partilhado pelo render, pela validação e pelo STORYBOARD.md.
Coordenadas da planta: x Este, y Sul, z cima, metros. Cada plano: chaves [(posição), (alvo), lente mm]; t opcional no 4.º lugar."""
import math
FPS = 24
# Um único dia real em Coimbra (15 de outubro de 2027): azimute/altura calculados com astral para 40,175 N 8,458 O
CENARIOS = {
 'manha':   dict(hdr='qwantani_morning_puresky', az=122, u=.6002, hora='09:45', forca=1.0),
 'tarde':   dict(hdr='qwantani_late_afternoon_puresky', az=239, u=.6002, hora='17:00', forca=1.0),
 'dourada': dict(hdr='qwantani_sunset_puresky', az=253, u=.6000, hora='18:15', forca=1.0),
 'azul':    dict(hdr='qwantani_dusk_2_puresky', az=262, u=.6039, hora='19:15', forca=.10),
 'noite':   dict(hdr='qwantani_night_puresky', az=170, u=.558, hora='21:30', forca=.045)}
P = []
def plano(id, cena, nome, seg, luz, ev, wb, chaves, portas=None, ev2=None, foco=None, f=5.6, tinta=None, vert=True, fade=None):
    P.append(dict(id=id, cena=cena, nome=nome, n=round(seg*FPS), luz=luz, ev=ev, ev2=ev if ev2 is None else ev2, wb=wb, chaves=chaves, portas=portas or {}, foco=foco, f=f, tinta=(-14 if wb < 5300 else 0) if tinta is None else tinta, vert=vert, fade=fade))
EXT, INT = 5900, 4400
plano('01', 1, 'Aproximação aérea', 9, 'manha', 0.05, EXT, [((53, 46, 29), (8, 7, 0), 35), ((40, 36, 21), (8, 6.5, .8), 35), ((31, 29, 14.5), (8, 6, 1.6), 35)], f=11, vert=False)
plano('02', 2, 'Fachada sul e piscina', 8, 'manha', -.05, EXT, [((20.8, 22.6, .55), (9.2, 7, 2.2), 28), ((12, 23.2, .5), (8.2, 7, 2.2), 28), ((3.5, 22.8, .55), (7.4, 7, 2.2), 28)], f=8)
plano('03', 2, 'Beirado, pérgola e tijolo', 5, 'manha', 0.25, EXT, [((20.2, 14.6, 1.7), (12.5, 8.2, 3.3), 50), ((18.4, 15.6, 1.5), (12.0, 8.2, 3.5), 50)], foco=9)
plano('04', 2, 'Fachada norte e pátio', 7, 'manha', .9, EXT, [((21, -12.8, 1.9), (7, -1, 2.5), 26), ((15.8, -12.2, 1.75), (6.5, -1, 2.4), 26)], f=8)
plano('05', 3, 'Chegada, porta e hall', 17, 'manha', 1.0, 5500, [((13.4, -12.6, 1.65), (8.9, -2.2, 1.9), 28, 0), ((10.2, -9.2, 1.65), (8.8, -2.0, 1.75), 28, .25), ((8.85, -5.2, 1.65), (8.8, 1, 1.7), 28, .5), ((8.8, -2.2, 1.63), (8.8, 3.4, 1.65), 26, .7), ((8.7, -.3, 1.6), (8.9, 3.5, 1.6), 24, .85), ((8.2, 1.2, 1.6), (9.3, 3.6, 1.45), 24, 1)], portas={'porta de entrada': (.42, .64)}, ev2=.9)
plano('06', 4, 'Lareira de quatro faces', 5, 'tarde', .8, INT, [((9.5, 1.15, 1.4), (9.45, 3.8, .95), 32), ((8.0, 1.6, 1.4), (9.4, 3.85, .92), 32), ((6.5, 3.55, 1.35), (9.2, 3.95, .85), 32)], foco=2.8, f=4)
plano('07', 5, 'Sala de pé-direito duplo', 9, 'tarde', .7, INT, [((6.0, 4.0, 1.5), (10.9, 6.6, 1.5), 19), ((6.0, 4.15, 2.0), (10.9, 6.4, 1.9), 19), ((6.05, 4.3, 2.75), (10.9, 6.1, 2.3), 19)])
plano('08', 5, 'Sala: lareira e passadiço', 6, 'tarde', .85, INT, [((6.0, 7.75, 1.5), (9.8, 3.0, 2.0), 20), ((7.2, 7.75, 1.55), (9.8, 3.0, 2.1), 20)])
plano('09', 6, 'Jantar, aberto para a cozinha', 7, 'tarde', .8, INT, [((5.3, 7.9, 1.5), (1.3, 5.0, 1.1), 20), ((4.6, 7.6, 1.5), (1.3, 4.6, 1.1), 20)])
plano('10', 6, 'Cozinha: bancada em L e ilha', 5, 'tarde', .8, INT, [((-.55, 3.95, 1.5), (2.2, 1.2, 1.05), 19), ((-.5, 2.9, 1.5), (2.3, 1.5, 1.05), 19)])
plano('11', 7, 'Escritório', 5, 'tarde', .8, INT, [((15.35, 8.05, 1.5), (15.0, 4.9, 1.3), 20), ((14.35, 7.95, 1.5), (15.5, 4.9, 1.3), 20)])
plano('12', 8, 'Subida da escada', 12, 'tarde', 1.3, INT, [((8.9, -1.25, 1.6), (11.8, -1.5, 1.7), 22, 0), ((9.9, -1.5, 1.75), (12.2, -1.45, 2.3), 22, .16), ((11.3, -1.5, 2.65), (12.1, -.2, 2.8), 22, .38), ((11.9, -1.35, 2.85), (11.93, 1.2, 3.5), 22, .52), ((11.93, .1, 3.75), (11.6, 2.6, 4.5), 22, .7), ((11.9, 1.75, 4.6), (9.4, 3.6, 4.2), 22, .88), ((11.4, 2.4, 4.6), (7.4, 4.6, 3.5), 22, 1)])
plano('13', 8, 'Passadiço sobre a sala', 6, 'tarde', .8, INT, [((8.0, 2.75, 4.6), (6.6, 8.3, 2.9), 22), ((6.2, 2.75, 4.6), (7.0, 8.3, 2.7), 22)])
plano('14', 7, 'Suite principal', 7, 'tarde', .8, INT, [((16.45, 4.75, 4.5), (12.9, 6.6, 3.7), 21), ((16.45, 7.7, 4.5), (12.9, 5.6, 3.8), 21)])
plano('15', 7, 'Casa de banho da suite', 4, 'tarde', .9, INT, [((14.85, 2.85, 4.5), (16.8, 1.3, 3.8), 18), ((14.95, 2.3, 4.5), (16.8, 1.2, 3.8), 18)])
plano('16', 7, 'Closet', 3.5, 'tarde', 0.7, INT, [((13.4, 3.7, 4.5), (13.3, .3, 3.95), 20), ((13.4, 2.9, 4.5), (13.3, .3, 3.95), 20)])
plano('17', 7, 'Quarto 2', 4.5, 'tarde', .9, INT, [((2.9, 3.9, 4.5), (.4, .9, 3.6), 19), ((2.2, 3.75, 4.5), (.6, .8, 3.6), 19)])
plano('18', 7, 'Quarto 3', 4.5, 'tarde', .8, INT, [((2.95, 5.35, 4.5), (-.4, 6.6, 3.8), 18), ((2.8, 5.1, 4.5), (-.4, 6.4, 3.8), 18)])
plano('19', 7, 'Casa de banho do piso 1', 3.5, 'tarde', .9, INT, [((5.35, 5.7, 4.5), (3.3, 6.6, 3.8), 19), ((5.35, 6.2, 4.5), (3.3, 6.5, 3.8), 19)])
plano('20', 9, 'Cozinha, vista da porta da garagem', 4, 'manha', 1.6, INT, [((.55, .35, 1.55), (2.4, 3.9, 1.05), 19), ((.12, .85, 1.55), (2.4, 3.7, 1.05), 19)])
plano('21', 9, 'Lavandaria', 3.5, 'manha', 3.15, INT, [((16.7, 2.8, 1.55), (15.2, 4.4, .95), 19), ((16.3, 2.8, 1.55), (15.3, 4.4, .95), 19)])
plano('22', 9, 'Garagem: casacos e duche dos cães', 3, 'manha', 1.0, INT, [((.6, -4.9, 1.6), (3.5, -.2, .95), 22), ((1.1, -4.3, 1.6), (3.5, -.2, .95), 22)])
plano('23', 10, 'Terraço coberto', 7, 'tarde', .2, 5600, [((16.4, 12.2, 1.35), (10.5, 8.8, .9), 26), ((11.6, 12.0, 1.4), (15.2, 9.0, .5), 26)])
plano('24', 10, 'Espaço dos cães', 6, 'tarde', 0.7, EXT, [((-3.2, 10.2, 1.6), (-8.6, -.5, .9), 28), ((-3.3, 7.6, 1.55), (-9.2, -2.2, 1.0), 28)], f=8)
plano('25', 10, 'Horta e estufa', 5, 'tarde', 0.6, EXT, [((31.5, 7.2, .8), (25.5, -3.5, -.4), 28), ((27.5, 7.0, .7), (25.8, -3.5, -.4), 28)], f=8)
plano('26', 11, 'Hora dourada na piscina', 9, 'dourada', .75, 7400, [((21.5, 18.6, .5), (8, 8.8, 1.9), 26), ((19.4, 21.0, .6), (8, 8.2, 2.0), 26), ((16.2, 22.6, .8), (8, 7.6, 2.1), 26)], f=8)
plano('27', 11, 'Fim de tarde na sala', 7, 'dourada', 1.1, 5000, [((12.15, 7.75, 1.55), (7.2, 4.6, 1.9), 19), ((12.15, 6.8, 1.6), (7.0, 5.2, 2.0), 19)])
plano('28', 12, 'Hora azul', 8, 'azul', 1.6, 5600, [((20.5, 22.4, .7), (8.4, 6.5, 2.3), 28), ((14.6, 23.2, .6), (8.2, 6.5, 2.3), 28)], f=4)
plano('29', 12, 'Entrada iluminada', 5, 'noite', 2.0, 5300, [((14.6, -12.6, 1.7), (7.8, -1.2, 2.2), 28), ((12.2, -11.0, 1.65), (8.2, -1.2, 2.1), 28)], f=4)
plano('30', 12, 'Fogo aceso', 5, 'noite', 1.1, 4300, [((11.95, 4.75, 1.4), (9.9, 4.05, .85), 30), ((11.3, 5.2, 1.3), (9.6, 4.1, .82), 32)], foco=2.2, f=4)
plano('31', 13, 'Afastamento aéreo final', 11, 'azul', 2.1, 5600, [((25, 25, 9), (8, 6, 1.5), 32), ((33, 31, 17), (8, 6, 1), 32), ((45, 42, 28), (8, 6, 0), 32)], f=4, vert=False, fade=2.5)
TOTAL = sum(p['n'] for p in P)
def _ease(t, k=1):
    """arranque e travagem suaves, com velocidade constante a meio"""
    a = .22
    if t < a: return t*t/(2*a*(1-a))
    if t > 1-a: return 1-(1-t)**2/(2*a*(1-a))
    return (t-a/2)/(1-a)
def _pchip(ts, vs, t):
    """interpolação cúbica monótona por componente: não ultrapassa as chaves (nada de atravessar paredes por oscilação)"""
    n = len(ts)
    if n == 2: return vs[0]+(vs[1]-vs[0])*t
    h = [ts[i+1]-ts[i] for i in range(n-1)]; d = [(vs[i+1]-vs[i])/h[i] for i in range(n-1)]; m = [d[0]]+[0]*(n-2)+[d[-1]]
    for i in range(1, n-1):
        if d[i-1]*d[i] > 0: w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (w1+w2)/(w1/d[i-1]+w2/d[i])
    i = max(0, min(n-2, next((k for k in range(n-1) if t <= ts[k+1]), n-2))); s = (t-ts[i])/h[i]
    return (2*s**3-3*s*s+1)*vs[i]+(s**3-2*s*s+s)*h[i]*m[i]+(-2*s**3+3*s*s)*vs[i+1]+(s**3-s*s)*h[i]*m[i+1]
def camara(p, f):
    """posição, alvo, lente, EV no fotograma f (pode ser fracionário) do plano p"""
    t = _ease(max(0, min(1, f/(p['n']-1)))); K = p['chaves']; ts = [k[3] if len(k) > 3 else i/(len(K)-1) for i, k in enumerate(K)]
    c = lambda j, i: _pchip(ts, [k[j][i] for k in K], t)
    return [c(0, i) for i in range(3)], [c(1, i) for i in range(3)], _pchip(ts, [k[2] for k in K], t), p['ev']+(p['ev2']-p['ev'])*t
def porta(p, nome, f):
    a, b = p['portas'][nome]; t = max(0, min(1, (f/(p['n']-1)-a)/(b-a))); return t*t*(3-2*t)
if __name__ == '__main__': print(len(P), 'planos', TOTAL, 'fotogramas', round(TOTAL/FPS, 1), 's')
