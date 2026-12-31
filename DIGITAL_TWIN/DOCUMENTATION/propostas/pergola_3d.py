"""Proposta: fechar o módulo central da pérgola. Só em memória, não altera a casa.
blender -b BLENDER/CASA_MASTER.blend --python DOCUMENTATION/propostas/pergola_3d.py -- <saída> <w> <h> <amostras> 0/1 [filtro]"""
import bpy, bmesh, math, os, sys
from mathutils import Matrix, Vector
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, '..', '..', 'BLENDER', 'fotos'); sys.path[:0] = [F, os.path.join(F, '..', 'filme')]
import vistas
FECHADO = os.environ.get('FECHADO', '1') == '1'; O = bpy.data.objects; C = bpy.context.scene.collection; W = lambda x, y, z: Vector((x, -y, z)); mat = lambda n: next(m for m in bpy.data.materials if m.name.split('.')[0] == n)
X0, X1, Y0, Y1, Z0, ZT, ZV = 5.57, 12.52, 8.60, 12.25, -.15, 2.45, 2.75  # módulo central; vidro até 2,60 m acima do deck
def cx(n, m, *B, bev=.003):
    bm = bmesh.new()
    for x0, y0, z0, x1, y1, z1 in B: bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation(W((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)) @ Matrix.Diagonal((abs(x1-x0), abs(y1-y0), z1-z0, 1)))
    u = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        a = max(range(3), key=lambda i: abs(f.normal[i]))
        for l in f.loops: l[u].uv = [(l.vert.co.y, l.vert.co.z), (l.vert.co.x, l.vert.co.z), (l.vert.co.x, l.vert.co.y)][a]
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(mat(m)); o = O.new('prop '+n, me); C.objects.link(o)
    if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2
    return o
# travessa por baixo da viga (esconde calha, aquecedores e LED), calhas no pavimento e remate para a fachada
cx('travessa', 'aluminio', (X0, Y1, ZT, X1, Y1+.15, ZV), (X0-.15, 8.56, ZT, X0, Y1, ZV), (X1, 8.56, ZT, X1+.15, Y1, ZV))
cx('calha', 'aluminio', (X0, Y1+.03, Z0, X1, Y1+.12, Z0+.012), (X0-.12, 8.56, Z0, X0-.03, Y1, Z0+.012), (X1+.03, 8.56, Z0, X1+.12, Y1, Z0+.012), bev=0)
cx('remate fachada', 'aluminio', (X0-.15, 8.43, 2.90, X1+.15, 8.62, 2.96)); cx('montante', 'aluminio', (X0-.15, 8.56, Z0, X0, 8.62, ZT), (X1, 8.56, Z0, X1+.15, 8.62, ZT))
G, P = [], []
def folha(ax, a, b, c):
    G.append((a+.004, c-.005, Z0+.03, b-.004, c+.005, ZT) if ax == 'x' else (c-.005, a+.004, Z0+.03, c+.005, b-.004, ZT)); P.append((a, c-.012, Z0+.012, b, c+.012, Z0+.05) if ax == 'x' else (c-.012, a, Z0+.012, c+.012, b, Z0+.05))
n = 8; l = (X1-X0)/n
for i in range(n):  # frente: 4 + 4 folhas
    k = i if i < 4 else 7-i; a = X0+l*i if FECHADO else (X0 if i < 4 else X1-l); folha('x', a, a+l, Y1+.035+.022*(k % 4 if not FECHADO else k % 2))
m = 4; l = (Y1-8.62)/m
for c, s in ((X0-.075, 1), (X1+.075, -1)):
    for i in range(m): a = 8.62+l*i if FECHADO else 8.62; folha('y', a, a+l, c+s*.022*((i % 2) if FECHADO else i-1.5))
def planos(n, *B):  # vidro como plano simples, igual ao resto da casa
    bm = bmesh.new()
    for x0, y0, z0, x1, y1, z1 in B:
        q = [(x0, (y0+y1)/2), (x1, (y0+y1)/2)] if x1-x0 > y1-y0 else [((x0+x1)/2, y0), ((x0+x1)/2, y1)]; bm.faces.new([bm.verts.new(W(*q[i], z)) for i, z in ((0, z0), (1, z0), (1, z1), (0, z1))])
    me = bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(mat('vidro')); o = O.new('prop '+n, me); C.objects.link(o)
planos('vidros', *G); cx('perfil dos vidros', 'aluminio', *P, bev=0)
if FECHADO:  # lâminas fechadas só no módulo central
    o = O['pérgola lâminas']; bm = bmesh.new(); bm.from_mesh(o.data); M = o.matrix_world; g = [v for v in bm.verts if 5.45 < (M @ v.co).x < 12.6]; bmesh.ops.delete(bm, geom=g, context='VERTS'); me = o.data.copy(); bm.to_mesh(me); bm.free(); o.data = me; k = round((X1-X0)/.2); d = (X1-X0)/k
    cx('lâminas fechadas', 'aluminio', *[(X0+d*i+.002, 8.75, 2.86+.004*(i % 2), X0+d*(i+1)-.002, Y1, 2.885+.004*(i % 2)) for i in range(k)])
def poe(n, c0, c, g, e=1, novo=None):
    o = O[n].copy(); C.objects.link(o); o.name = 'prop '+(novo or n); o.matrix_world = Matrix.Translation(W(*c)) @ Matrix.Rotation(math.radians(g), 4, 'Z') @ Matrix.Scale(e, 4) @ Matrix.Translation(-W(*c0)) @ O[n].matrix_world; return o
CX, CY = 9.045, 10.75
poe('sofá do terraço', (14.6, 9.25, -.15), (CX-2.05, CY, -.15), 90); poe('sofá do terraço', (14.6, 9.25, -.15), (CX+2.05, CY, -.15), -90)
cx('tapete', 'linho_areia', (CX-2.2, CY-1.2, Z0, CX+2.2, CY+1.2, Z0+.012), bev=.004); cx('tapete orla', 'linho_verde', (CX-2.3, CY-1.3, Z0, CX+2.3, CY+1.3, Z0+.008), bev=0)
cx('lume base', 'tijolo', (CX-.7, CY-.36, Z0+.05, CX+.7, CY+.36, .16)); cx('lume soco', 'preto', (CX-.66, CY-.32, Z0, CX+.66, CY+.32, Z0+.05)); cx('lume tampo', 'preto', (CX-.75, CY-.41, .16, CX+.75, CY-.17, .2), (CX-.75, CY+.17, .16, CX+.75, CY+.41, .2), (CX-.75, CY-.17, .16, CX-.52, CY+.17, .2), (CX+.52, CY-.17, .16, CX+.75, CY+.17, .2)); cx('lume brasas', 'brasa', (CX-.52, CY-.17, .16, CX+.52, CY+.17, .175), bev=0)
planos('lume vidro', (CX-.55, CY-.2, .2, CX+.55, CY-.192, .4), (CX-.55, CY+.192, .2, CX+.55, CY+.2, .4), (CX-.55, CY-.2, .2, CX-.542, CY+.2, .4), (CX+.542, CY-.2, .2, CX+.55, CY+.2, .4)); poe('chamas', (9.48, 3.96, .53), (CX, CY, .17), 0, .72)
for q in (.3,): L = bpy.data.lights.new('prop lume', 'POINT'); L.energy = 14; L.color = (1, .5, .2); L.shadow_soft_size = .15; o = O.new('prop lume', L); C.objects.link(o); o.location = W(CX, CY, .42)
cx('aquecedores', 'preto', *[(x-.55, Y1-.07, 2.53, x+.55, Y1-.005, 2.67) for x in (CX-1.9, CX+1.9)])
if FECHADO:  # fita LED na travessa, só para a imagem
    for y in (Y1-.02,):
        L = bpy.data.lights.new('prop led', 'AREA'); L.shape = 'RECTANGLE'; L.size = 6.6; L.size_y = .03; L.energy = 26; L.color = (1, .72, .45); o = O.new('prop led', L); C.objects.link(o); o.location = W(CX, y, 2.74); o.visible_camera = False; o.visible_glossy = False
poe('planter_pot_clay', (-.7, 8.95, -.15), (6.05, 11.85, -.15), 0); poe('planter_pot_clay', (-.7, 8.95, -.15), (12.05, 11.85, -.15), 0)
s = 'fechada' if FECHADO else 'aberta'; z = 'azul' if FECHADO else 'tarde'
vistas.V = {f'01_pergola_{s}': (0, z, [((13.9, 19.2, 1.5), (8.6, 10.2, 1.25), 27), ((6.15, 12.0, 1.35), (10.6, 9.2, .95), 18, dict(perto=.05)), ((9.05, 20.5, 1.5), (9.05, 10, 1.4), 30)])}
for o in O:
    if o.type == 'LIGHT' and o.data.type != 'SUN': o.visible_glossy = False
bpy.context.view_layer.update(); __file__ = os.path.join(F, 'fotos.py'); exec(compile(open(__file__, encoding='utf8').read().replace("os.path.join(H, 'medidor.json')", "os.path.join(OUT, 'medidor_%s.json')" % s), __file__, 'exec'))
