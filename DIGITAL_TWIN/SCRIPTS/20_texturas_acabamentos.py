"""Texturas das opções do configurador: CC0 da Poly Haven (descarregadas) e pedras, azulejos, ripados e placas gerados de raiz.
Saída: TEXTURES/acabamentos/<nome>/{cor,nor,rug}.jpg, catalogo.json (lado real em metros, cor média linear, origem) e a lista para comprimir em KTX2.
Uso: python -X utf8 SCRIPTS/20_texturas_acabamentos.py [nomes...]"""
import json, os, sys, urllib.request, concurrent.futures as cf, numpy as np
from PIL import Image, ImageFilter
AQ = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(AQ, '..', 'TEXTURES', 'acabamentos'); B = os.path.join(R, '_origem'); os.makedirs(B, exist_ok=True)
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(AQ, '..', '..', 'preview3d', '_src')); from texturas_proprias import fbm, normal
UA = {'User-Agent': 'asset-fetch-script/1.0'}; N = 2048; V = os.path.join(AQ, '..', '..', 'preview3d', 'ativos', 'texturas'); CAT = {}
PH = '''walnut_veneer smoked_walnut_veneer teak_veneer cherry_veneer white_oak_veneer black_oak_veneer white_maple_veneer bamboo_veneer olive_veneer sapele_veneer natural_walnut_veneer washed_grey_oak_veneer rosewood_veneer1
herringbone_parquet laminate_floor_02 wood_floor wooden_floor_02 dark_wooden_planks hinoki_planks white_planks_clean weathered_plank_siding black_painted_planks plank_flooring_04
rustic_stone_wall_02 stone_wall stone_wall_04 yellow_stone_wall japanese_stone_wall castle_wall_slates grey_cartago_02 terracotta_floor_tiles hexagonal_concrete_paving floor_tiles_06 granite_tile_04 white_stucco patterned_clay_plaster concrete_slab_wall ribbed_concrete_wall
white_sandstone_bricks_03 whitewashed_brick brick_wall_001 dark_brick_wall brown_brick_02 brick_wall_10 large_red_bricks cobblestone_square square_pavers brick_pavement_02 clean_pebbles
velour_velvet ribbed_corduroy wool_boucle leather_white hessian_380'''.split()
def j(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
def baixa(n):
    d = os.path.join(B, n); f = os.path.join(d, 'info.json')
    if os.path.exists(f): return json.load(open(f, encoding='utf8'))
    os.makedirs(d, exist_ok=True); F = j('https://api.polyhaven.com/files/' + n); i = j('https://api.polyhaven.com/info/' + n)
    for ini, q in ((('diff', 'col'), 'cor'), (('nor_gl',), 'nor'), (('rough',), 'rug')):
        m = next(x for x in F if x.lower().startswith(ini)); u = F[m]['2k']['jpg']['url']; open(os.path.join(d, q + '.jpg'), 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read())
    r = dict(autores=list(i.get('authors', {})), dim=i.get('dimensions'), url='https://polyhaven.com/a/' + n); json.dump(r, open(f, 'w', encoding='utf8')); return r
le = lambda p, m='RGB', n=N: np.asarray(Image.open(p).convert(m).resize((n, n), Image.LANCZOS)).astype(np.float32)
def grava(nome, cor, nor, rug, s, orig):
    d = os.path.join(R, nome); os.makedirs(d, exist_ok=True); cor = np.clip(cor, 0, 255)
    Image.fromarray(cor.astype(np.uint8)).save(d + '/cor.jpg', quality=93); Image.fromarray(np.clip(nor, 0, 255).astype(np.uint8)).save(d + '/nor.jpg', quality=93); Image.fromarray(np.clip(rug, 0, 255).astype(np.uint8)).save(d + '/rug.jpg', quality=90)
    c = cor[::4, ::4] / 255; l = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); CAT[nome] = dict(s=s, med=[round(float(x), 4) for x in l.mean((0, 1))], origem=orig)
def recolor(a, rgb, k=1., sat=0.):
    L = a @ np.array([.3, .59, .11], np.float32); o = np.array(rgb, np.float32) * ((L / L.mean() - 1) * k + 1)[..., None]; return o + ((a - L[..., None]) - (a.mean((0, 1)) - L.mean())) * sat
def orig(n): return json.load(open(os.path.join(B, n, 'info.json'), encoding='utf8'))
def ph(nome, src, rgb=None, k=1., sat=0., rot=False, s=None, rug=1., nn=1.):
    d = os.path.join(B, src) if os.path.isdir(os.path.join(B, src)) else os.path.join(V, src); a, b, g = le(d + '/cor.jpg'), le(d + '/nor.jpg'), le(d + '/rug.jpg', 'L')
    if rot: a, g = np.rot90(a), np.rot90(g); b = np.rot90(b); b = np.dstack([255 - b[..., 1], b[..., 0], b[..., 2]])
    if rgb: a = recolor(a, rgb, k, sat)
    if nn != 1: b = np.dstack([(b[..., 0] - 127.5) * nn + 127.5, (b[..., 1] - 127.5) * nn + 127.5, b[..., 2]])
    i = orig(src) if os.path.isdir(os.path.join(B, src)) else dict(url='https://polyhaven.com/a/' + src, dim=None); grava(nome, a, b, g * rug, s or (i['dim'][0] / 1000 if i.get('dim') else 2), i['url'])
# ---------------------------------------------------------------- pedras geradas
Y, X = np.mgrid[0:N, 0:N]
def torce(f, a, b): return f[(Y + b).astype(int) % N, (X + a).astype(int) % N]
def veios(sd, fx, fy, larg, forca=260, oct=5):
    w1, w2 = fbm(N, 2, 2, 5, .55, sd) * forca, fbm(N, 2, 2, 5, .55, sd + 1) * forca; f = torce(fbm(N, fx, fy, oct, .5, sd + 2), w1, w2); z = fbm(N, 3, 3, 4, .5, sd + 3); return np.clip(1 - np.abs(f) / (larg * (.35 + np.clip(z + .4, 0, 1.4))), 0, 1) ** 1.6 * np.clip(.55 + z, 0, 1)
def mistura(base, L):
    c = np.ones((N, N, 3), np.float32) * np.array(base, np.float32)
    for m, cor in L: c = c * (1 - m[..., None]) + np.array(cor, np.float32) * m[..., None]
    return c
def nuvem(sd, f=3, fy=None): return np.clip(.5 + .75 * fbm(N, f, fy or f, 6, .55, sd), 0, 1)
def grao(sd, n, cores, pesos):
    """granito: manchas de minerais (Voronoi periódico) com 2 escalas"""
    r = np.random.default_rng(sd); g = n; P = r.random((g, g, 2)); C = r.choice(len(cores), (g, g), p=pesos); u, v = X / N * g + fbm(N, 60, 60, 3, .6, sd) * .35, Y / N * g + fbm(N, 60, 60, 3, .6, sd + 1) * .35; iu, iv = np.floor(u).astype(int), np.floor(v).astype(int); best = np.full((N, N), 9., np.float32); q = np.zeros((N, N), int)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            pu, pv = (iu + a) % g, (iv + b) % g; d = (iu + a + P[pv, pu, 0] - u) ** 2 + (iv + b + P[pv, pu, 1] - v) ** 2; m = d < best; best = np.where(m, d, best); q = np.where(m, C[pv, pu], q)
    return np.array(cores, np.float32)[q], q
liso = np.dstack([np.full((N, N), 127.5), np.full((N, N), 127.5), np.full((N, N), 255.)]).astype(np.float32); PEDRA = {}
def pedra(nome, cor, rug=52, s=1.8, nor=None): PEDRA[nome] = cor; grava(nome, cor, liso if nor is None else nor, np.full((N, N), rug, np.float32) + 10 * fbm(N, 6, 6, 4, .5, 9), s, 'gerada')
def pedras():
    pedra('calacatta', mistura((240, 237, 231), [(nuvem(1) * .35, (222, 219, 214)), (veios(10, 2, 1, .07, 420) * .75, (150, 146, 140)), (veios(20, 3, 2, .05, 330) * .4, (186, 164, 128)), (veios(30, 6, 4, .04) * .3, (168, 166, 163))]))
    pedra('estremoz', mistura((238, 232, 224), [(nuvem(2, 2) * .4, (226, 214, 203)), (veios(41, 3, 3, .05, 300) * .45, (170, 156, 146)), (veios(44, 5, 5, .035) * .3, (196, 160, 144))]))
    pedra('rosa', mistura((224, 190, 172), [(nuvem(5, 2) * .6, (236, 212, 196)), (veios(51, 3, 2, .06, 340) * .55, (156, 104, 92)), (veios(55, 6, 5, .035) * .35, (120, 100, 96))]))
    pedra('marquina', mistura((23, 23, 25), [(nuvem(6) * .35, (40, 40, 43)), (veios(61, 2, 2, .035, 460) * .9, (226, 222, 216)), (veios(65, 5, 4, .02) * .55, (180, 176, 170))]), 40)
    pedra('verde', mistura((36, 62, 50), [(nuvem(7, 4) * .7, (22, 42, 34)), (veios(71, 4, 3, .07, 420) * .55, (112, 146, 124)), (veios(75, 7, 6, .03) * .5, (186, 206, 190))]), 42)
    pedra('emperador', mistura((92, 66, 48), [(nuvem(8, 5) * .7, (62, 42, 30)), (veios(81, 5, 4, .045, 420) * .7, (190, 158, 122)), (veios(85, 9, 8, .025) * .5, (150, 118, 88))]), 44)
    g2 = fbm(N, 200, 200, 3, .7, 90); pedra('moleanos', mistura((216, 202, 178), [(nuvem(9, 3) * .4, (204, 188, 162)), (np.clip(g2 * 1.6 - .35, 0, 1) * .5, (178, 160, 134)), (np.clip(-g2 * 1.6 - .4, 0, 1) * .5, (234, 224, 204))]), 150)
    pedra('lioz', mistura((224, 206, 184), [(nuvem(11, 4) * .5, (212, 184, 160)), (np.clip(fbm(N, 24, 24, 4, .6, 12) * 2.4 - .7, 0, 1) * .55, (238, 228, 212)), (veios(91, 8, 8, .04, 200) * .35, (180, 142, 118))]), 70)
    for n, sd, cs, ps, rg in (('granito_cinza', 100, [(196, 193, 188), (160, 158, 156), (112, 111, 111), (48, 47, 47), (222, 219, 213)], [.34, .26, .14, .12, .14], 95), ('granito_preto', 104, [(22, 22, 24), (34, 34, 37), (52, 52, 55), (92, 92, 95)], [.5, .3, .15, .05], 45), ('granito_amarelo', 108, [(214, 190, 150), (196, 164, 116), (228, 214, 188), (120, 104, 84), (60, 54, 48)], [.36, .24, .22, .1, .08], 120)):
        a, _ = grao(sd, 300, cs, ps); b, _ = grao(sd + 2, 620, cs, ps); pedra(n, a * .6 + b * .4, rg, 1.2)
    f = fbm(N, 3, 30, 6, .6, 120); h = f + .4 * fbm(N, 10, 70, 4, .6, 121); pedra('ardosia', mistura((62, 66, 70), [(np.clip(.5 + f, 0, 1) * .6, (44, 47, 51)), (nuvem(13, 2) * .25, (88, 88, 86))]), 165, 1.6, normal(h, 3.2).astype(np.float32))
    b = fbm(N, 90, 90, 3, .7, 130); pedra('basalto', mistura((74, 74, 75), [(nuvem(14) * .3, (58, 58, 60)), (np.clip(b * 3 - 1.1, 0, 1) * .7, (36, 36, 37))]), 175, 1.6, normal(-np.clip(b * 3 - 1.1, 0, 1), 2.).astype(np.float32))
    pedra('quartzo_branco', mistura((236, 234, 230), [(np.clip(fbm(N, 260, 260, 2, .7, 140) * 1.4 - .3, 0, 1) * .3, (212, 210, 206))]), 48); pedra('quartzo_cinza', mistura((138, 137, 135), [(np.clip(fbm(N, 260, 260, 2, .7, 142) * 1.4 - .2, 0, 1) * .4, (112, 111, 110)), (nuvem(15, 2) * .15, (152, 151, 149))]), 60)
    for n, sd, fundo, cs in (('terrazzo_claro', 150, (228, 222, 212), [(228, 222, 212), (196, 176, 150), (164, 150, 138), (120, 116, 112), (206, 158, 132)]), ('terrazzo_escuro', 155, (70, 68, 66), [(70, 68, 66), (206, 200, 190), (150, 142, 132), (110, 88, 72), (30, 30, 31)])):
        a, q = grao(sd, 46, cs, [.62, .12, .1, .08, .08]); c, r = grao(sd + 1, 110, cs, [.72, .08, .08, .06, .06]); m = (q > 0)[..., None]; pedra(n, np.where(m, a, c), 70, 1.2)
    t = le(V + '/travertino/cor.jpg'); b, g = le(V + '/travertino/nor.jpg'), le(V + '/travertino/rug.jpg', 'L')
    for n, rgb in (('travertino_prata', (176, 170, 162)), ('travertino_noz', (164, 128, 94))): PEDRA[n] = recolor(t, rgb, 1.15, .5); grava(n, PEDRA[n], b, g, 1.8, 'gerada')
TRAV = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../preview3d/ativos/texturas/travertino'))
def cheio(a):
    """travertino de poros tapados: os poros escuros ficam só um pouco abaixo do tom da pedra à volta"""
    a = np.asarray(a, np.float32); b = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).resize((64, 64), Image.BOX).resize((a.shape[1], a.shape[0]), Image.BICUBIC), np.float32)
    f = np.clip(((b - a).mean(-1, keepdims=True) - 10) / 14, 0, 1); return a * (1 - .82 * f) + b * .82 * f
def placas(nome, src, nx, ny, lado, junta, corj, sd=1, rug=60, fila=0., var=.05, nor=0):
    """ladrilhos nx × ny num quadrado de 'lado' metros, cada um com um recorte diferente da pedra"""
    r = np.random.default_rng(sd); a = PEDRA[src] if src in PEDRA else le(os.path.join(R, src, 'cor.jpg')); iv = (Y * ny // N); u = (X / N * nx + (iv % 2) * fila) % nx; iu = np.floor(u).astype(int); ox, oy, k = r.integers(0, N, (ny, nx)), r.integers(0, N, (ny, nx)), 1 + (r.random((ny, nx)) - .5) * 2 * var
    c = a[(Y + oy[iv, iu]) % N, (X + ox[iv, iu]) % N] * k[iv, iu][..., None]; fx, fy = (u % 1), (Y / N * ny) % 1; d = np.minimum(np.minimum(fx, 1 - fx) * lado / nx, np.minimum(fy, 1 - fy) * lado / ny); m = np.clip((d - junta / 2) / .0009, 0, 1); c = np.array(corj, np.float32) * (1 - m[..., None]) + c * m[..., None]
    grava(nome, c, normal(m + nor * fbm(N, 4, 4, 3, .5, sd), 2.).astype(np.float32), np.where(m > .5, rug, 200).astype(np.float32), lado, 'gerada')
def vidrado(nome, rgb, nx, ny, lado, sd, var=.16, corj=(214, 206, 194), fila=0., rug=34, junta=.003, onda=.5):
    """azulejo vidrado feito à mão: tom e superfície ligeiramente diferentes em cada peça"""
    r = np.random.default_rng(sd); iv = Y * ny // N; u = (X / N * nx + (iv % 2) * fila) % nx; iu = np.floor(u).astype(int); k = 1 + (r.random((ny, nx)) - .5) * 2 * var; tx, ty = (r.random((ny, nx)) - .5) * onda, (r.random((ny, nx)) - .5) * onda; fx, fy = u % 1, (Y / N * ny) % 1
    n1 = fbm(N, nx * 2, ny * 2, 4, .55, sd); c = np.array(rgb, np.float32) * (k[iv, iu] * (1 + .10 * n1))[..., None]; d = np.minimum(np.minimum(fx, 1 - fx) * lado / nx, np.minimum(fy, 1 - fy) * lado / ny) + fbm(N, 40, 40, 3, .5, sd + 1) * .0006; m = np.clip((d - junta / 2) / .0012, 0, 1); c = np.array(corj, np.float32) * (1 - m[..., None]) + c * m[..., None]
    h = m * .8 + (tx[iv, iu] * fx + ty[iv, iu] * fy) * m * 6 * .35 + .5 * n1 * m * onda; grava(nome, c, normal(h, 3.).astype(np.float32), np.where(m > .5, rug, 215).astype(np.float32), lado, 'gerada')
def azulejo(nome, a, b, fundo=(238, 236, 228)):
    """padrão geométrico original de 14 × 14 cm, 2 cores sobre branco"""
    n = 8; fx, fy = (X / N * n) % 1 - .5, (Y / N * n) % 1 - .5; r, t = np.hypot(fx, fy), np.arctan2(fy, fx); s = lambda z: np.clip(z * 90 + .5, 0, 1); flor = s(.17 + .09 * np.cos(4 * t) - r); est = s(.36 + .06 * np.cos(8 * t) - r) * s(r - .30 - .05 * np.cos(8 * t)); cx, cy = .5 - np.abs(fx), .5 - np.abs(fy); q = np.hypot(cx, cy); canto = s(.20 - q) * s(q - .13) + s(.075 - q); mio = s(.055 - r)
    w = .9 + .1 * fbm(N, 40, 40, 4, .6, 3); c = mistura(fundo, [(flor * w, a), (est * w, b), (np.clip(canto, 0, 1) * w, a), (mio, fundo)]); d = np.minimum(cx, cy) * 1.12 / n; m = np.clip((d - .001) / .001, 0, 1); c = np.array((206, 200, 190), np.float32) * (1 - m[..., None]) + c * m[..., None]; grava(nome, c, normal(m + .15 * fbm(N, 16, 16, 3, .5, 5), 2.2).astype(np.float32), np.where(m > .5, 36, 210).astype(np.float32), 1.12, 'gerada')
def ripado(nome, src, rgb=None, n=24, rot=False, sat=.6):
    """ripas verticais de 32 mm com ranhura escura de 18 mm (painel acústico ripado)"""
    d = os.path.join(B, src) if os.path.isdir(os.path.join(B, src)) else os.path.join(V, src); a = le(d + '/cor.jpg'); a = np.rot90(a) if rot else a
    if rgb: a = recolor(a, rgb, 1., sat)
    r = np.random.default_rng(3); iu = X * n // N; k = 1 + (r.random(n) - .5) * .16; oy = r.integers(0, N, n); c = a[(Y + oy[iu]) % N, X] * k[iu][..., None]; f = (X / N * n) % 1; dd = np.minimum(f - .18, .82 - f); m = np.clip(dd / .03, 0, 1); c = c * (m * .93 + .07)[..., None]; grava(nome, c, normal(m * 3, 3.).astype(np.float32), np.where(m > .5, 135, 230).astype(np.float32), 1.2, 'gerada com folha de madeira Poly Haven')
def reguas(nome, src, larg, comp, lado, rgb=None, rot=False, sat=.6, k=1., veio_v=True, junta=.0016):
    """soalho de réguas largas a partir de uma folha de madeira (veio em x)"""
    d = os.path.join(B, src) if os.path.isdir(os.path.join(B, src)) else os.path.join(V, src); a = le(d + '/cor.jpg'); a = np.rot90(a) if rot else a
    if rgb: a = recolor(a, rgb, k, sat)
    ny, nx = round(lado / larg), max(1, round(lado / comp)); r = np.random.default_rng(8); iv = Y * ny // N; off = r.random(ny); u = (X / N * nx + off[iv]) % nx; iu = np.floor(u).astype(int); ox, oy = r.integers(0, N, (ny, nx)), r.integers(0, N, (ny, nx)); q = 1 + (r.random((ny, nx)) - .5) * .22; c = a[(Y + oy[iv, iu]) % N, (X + ox[iv, iu]) % N] * q[iv, iu][..., None]
    fx, fy = u % 1, (Y / N * ny) % 1; dd = np.minimum(np.minimum(fx, 1 - fx) * lado / nx, np.minimum(fy, 1 - fy) * lado / ny); m = np.clip(dd / junta, 0, 1); c *= (m * .6 + .4)[..., None]; g = np.full((N, N), 120, np.float32) + 25 * fbm(N, 8, 60, 4, .5, 6); grava(nome, c, normal(m + .25 * fbm(N, 6, 160, 3, .6, 7), 1.6).astype(np.float32), g, lado, 'gerada com folha de madeira Poly Haven')
def tudo():
    with cf.ThreadPoolExecutor(6) as x: list(x.map(baixa, PH))
    print('descarregadas', len(PH), flush=True); pedras(); print('pedras', len(PEDRA), flush=True)
    # folhas de madeira (veio na vertical, como a folha de carvalho do projeto)
    MAD = [('nogueira', 'walnut_veneer', (118, 82, 56), 1.1, .7, False), ('nogueira_fumada', 'smoked_walnut_veneer', (92, 66, 48), .8, .6, True), ('teca', 'teak_veneer', (170, 116, 66), 1.1, .8, True), ('cerejeira', 'cherry_veneer', (172, 112, 70), 1.2, .35, True), ('carvalho_branco', 'white_oak_veneer', (216, 198, 170), .8, .5, False), ('carvalho_preto', 'black_oak_veneer', (48, 43, 39), 1.2, .5, True), ('acer', 'white_maple_veneer', (230, 212, 184), 1.1, .3, True), ('bambu', 'bamboo_veneer', (212, 178, 122), 1.1, .8, True), ('oliveira', 'olive_veneer', (186, 152, 102), 1.2, .9, True), ('sapele', 'sapele_veneer', (134, 72, 46), 1., .8, False), ('ulmo', 'natural_walnut_veneer', (150, 116, 84), .8, .8, True), ('carvalho_cinza', 'washed_grey_oak_veneer', (168, 158, 146), 1.2, .5, True), ('pau_santo', 'rosewood_veneer1', (96, 46, 30), .9, .7, False), ('carvalho_fumado', 'oak_veneer_01', (112, 80, 54), 1.1, .5, False)]
    for n, s, rgb, k, sat, rot in MAD: ph(n, s, rgb, k, sat, rot, s=1.4)
    print('madeiras', flush=True)
    ph('espinha', 'herringbone_parquet', (188, 148, 104), 1., .5); ph('espinha_nogueira', 'herringbone_parquet', (112, 76, 52), 1.1, .5); ph('espinha_clara', 'herringbone_parquet', (218, 196, 164), .8, .4); ph('espinha_cinza', 'herringbone_parquet', (150, 140, 128), 1., .3)
    ph('soalho_rustico', 'wooden_floor_02', (170, 118, 78), 1., .7); ph('soalho_velho', 'dark_wooden_planks', (88, 76, 66), 1., .7); ph('soalho_pinho', 'hinoki_planks', (214, 172, 116), 1., .7)
    for n, s, rgb, rot in (('regua_nogueira', 'walnut_veneer', (116, 80, 55), True), ('regua_clara', 'oak_veneer_02', (222, 202, 172), False), ('regua_cinza', 'washed_grey_oak_veneer', (160, 150, 138), False), ('regua_fumada', 'oak_veneer_01', (104, 74, 50), True), ('regua_preta', 'black_oak_veneer', (56, 50, 45), False), ('regua_teca', 'teak_veneer', (172, 118, 68), False)): reguas(n, s, .2, 2., 2., rgb, rot)
    ph('tabuas_brancas', 'white_planks_clean', (232, 227, 217), .9); ph('tabuas_queimadas', 'black_painted_planks', (42, 41, 41), 1.1, .3); ph('tabuas_cinza', 'weathered_plank_siding', (142, 134, 124), 1., .3); ph('tabuas_escuras', 'plank_flooring_04', (104, 58, 40), 1., .8)
    for n, s, rgb, rot in (('ripado_carvalho', 'oak_veneer_01', (192, 150, 102), False), ('ripado_nogueira', 'walnut_veneer', (112, 78, 54), False), ('ripado_preto', 'black_oak_veneer', (44, 41, 38), True), ('ripado_claro', 'oak_veneer_02', (220, 198, 166), True)): ripado(n, s, rgb, rot=rot)
    print('soalhos e ripados', flush=True)
    ph('pedra_seca', 'rustic_stone_wall_02', (176, 158, 132), 1., .8); ph('pedra_irregular', 'stone_wall', (186, 176, 158), 1., .7); ph('granito_rustico', 'stone_wall_04', (148, 144, 138), 1., .5); ph('pedra_amarela', 'yellow_stone_wall', (206, 176, 124), 1., .8); ph('pedra_cinza', 'japanese_stone_wall', (128, 128, 126), 1., .4); ph('xisto', 'castle_wall_slates', (118, 104, 88), 1.1, .7); ph('xisto_multi', 'grey_cartago_02')
    ph('terracota', 'terracotta_floor_tiles', (172, 96, 66), .8, .6); ph('hexagonal', 'hexagonal_concrete_paving', (206, 198, 184), .8, .3); ph('xadrez', 'floor_tiles_06'); ph('pedra_natural', 'granite_tile_04', (170, 158, 142), 1., .6)
    ph('estuque', 'white_stucco', (240, 236, 228), .8, 0, nn=.7); ph('cal', 'patterned_clay_plaster', (238, 230, 216), .55, .1, nn=.45); ph('microcimento', 'clay_plaster', (200, 194, 184), 1.5, .1, s=2.4); ph('betao_laje', 'concrete_slab_wall', (168, 165, 160), 1., .2); ph('betao_canelado', 'ribbed_concrete_wall', (186, 180, 170), .8, .2)
    ph('tijolo_branco', 'whitewashed_brick', (226, 219, 208), .8, .3); ph('tijolo_calcario', 'white_sandstone_bricks_03', (214, 198, 168), .9, .6); ph('tijolo_velho', 'brick_wall_001'); ph('tijolo_preto', 'dark_brick_wall', (62, 58, 56), .9, .3); ph('tijolo_ocre', 'brown_brick_02', (190, 144, 96), .9, .7); ph('tijolo_grafite', 'brick_wall_10', (74, 70, 70), 1., .3); ph('tijolo_laranja', 'large_red_bricks', (184, 96, 64), .9, .7)
    ph('cubo_granito', 'cobblestone_square', (164, 160, 152), 1., .5); ph('cubo_pequeno', 'square_pavers', (150, 146, 140), 1., .2); ph('paver', 'brick_pavement_02', (140, 132, 124), 1., .3); ph('seixo', 'clean_pebbles', (190, 180, 166), 1., .5)
    ph('veludo', 'velour_velvet', (190, 190, 190), .8, s=.6); ph('bombazine', 'ribbed_corduroy', (190, 190, 190), .9, s=.5); ph('xadrez_la', 'wool_boucle', s=.6); ph('pele', 'leather_white', (190, 190, 190), 1., s=.8); ph('serapilheira', 'hessian_380', (196, 178, 146), 1., .5, s=.5); ph('linho_neutro', 'rough_linen', (190, 190, 190), .9, s=.32); ph('boucle_neutro', 'curly_teddy_natural', (190, 190, 190), .9, s=.42); ph('la_neutra', 'knitted_fleece', (190, 190, 190), .9, s=.55); ph('juta', 'hessian_230', (188, 158, 112), 1.1, .5, s=.6)
    print('pedras, tijolos e tecidos', flush=True)
    PEDRA['trav_cheio'] = cheio(le(os.path.join(TRAV, 'cor.jpg'))); placas('placa_travertino', 'trav_cheio', 2, 4, 2.4, .002, (176, 154, 124), rug=70)
    for n, s, cj in (('calacatta', 'calacatta', (206, 202, 196)), ('estremoz', 'estremoz', (208, 200, 192)), ('marquina', 'marquina', (40, 40, 42)), ('verde', 'verde', (44, 66, 55)), ('emperador', 'emperador', (84, 64, 50)), ('moleanos', 'moleanos', (194, 180, 158)), ('granito', 'granito_cinza', (150, 148, 145)), ('ardosia', 'ardosia', (48, 51, 54)), ('basalto', 'basalto', (58, 58, 59)), ('terrazzo', 'terrazzo_claro', (206, 200, 190)), ('trav_prata', 'travertino_prata', (150, 145, 138))): placas('placa_' + n, s, 2, 4, 2.4, .002, cj, rug=60 if n not in ('ardosia', 'basalto', 'moleanos') else 160)
    for n, rgb, sd in (('zellige_branco', (232, 226, 214), 1), ('zellige_verde', (58, 98, 80), 2), ('zellige_azul', (52, 88, 128), 3), ('zellige_terra', (168, 92, 62), 4), ('zellige_areia', (206, 184, 150), 5), ('zellige_preto', (38, 38, 40), 6)): vidrado(n, rgb, 10, 10, 1., sd)
    vidrado('metro_branco', (238, 236, 231), 6, 16, 1.2, 9, .03, fila=.5, onda=.06, rug=28); vidrado('metro_verde', (72, 106, 88), 6, 16, 1.2, 10, .08, fila=.5, onda=.15, rug=28); vidrado('palito_branco', (234, 229, 219), 50, 8, 1.15, 11, .06, onda=.1); vidrado('palito_verde', (86, 112, 92), 50, 8, 1.15, 12, .12, onda=.15); vidrado('palito_rosa', (206, 156, 136), 50, 8, 1.15, 13, .1, onda=.12)
    vidrado('pastilha_azul', (74, 142, 158), 40, 40, 1., 14, .16, onda=.1, junta=.002); vidrado('pastilha_verde', (66, 118, 98), 40, 40, 1., 15, .2, onda=.1, junta=.002); vidrado('pastilha_branca', (226, 230, 226), 40, 40, 1., 16, .05, onda=.1, junta=.002); vidrado('pastilha_escura', (48, 62, 72), 40, 40, 1., 17, .2, onda=.1, junta=.002)
    azulejo('azulejo_azul', (38, 74, 138), (92, 132, 186)); azulejo('azulejo_verde', (52, 98, 72), (176, 160, 84)); azulejo('azulejo_ocre', (178, 112, 52), (62, 88, 128))
if __name__ == '__main__': tudo(); json.dump(CAT, open(os.path.join(R, 'catalogo.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    W = '../../../../APPLICATION/public/visita/'; L = []
    for n in CAT:
        for m in ('cor', 'nor', 'rug'):
            for p, l, u, q in (('tex', 1024 if m != 'cor' else 2048, m != 'rug', 200), ('tex_m', 512 if m != 'rug' else 256, 0, 160)): L.append(dict(**{'in': f'../../../../TEXTURES/acabamentos/{n}/{m}.jpg'}, out=f'{W}{p}/{n}_{m}.ktx2', lado=l if m != 'rug' else (512 if p == 'tex' else 256), tipo=m, uastc=int(u), q=q))
    D = os.path.join(AQ, '..', 'BLENDER/visita/web/_build')
    for i in range(6): json.dump(L[i::6], open(os.path.join(D, f'l_acab{i}.json'), 'w'))
    print('TOTAL', len(CAT), 'texturas,', len(L), 'ficheiros')
