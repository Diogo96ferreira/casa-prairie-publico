"""Correções e alterações aplicadas à CÓPIA do modelo mestre (o original não é alterado). Uso: import correcoes; correcoes.aplicar()
1. almofadas perdidas das camas  2. lareira visível dos quatro lados (pedido do dono de obra, 26/12/2026)  3. prateleiras da despensa fora do armário técnico (27/12: passou para a fonte, preview3d/_src/mobiliar.py)  4. aquário de parede inteira no escritório (aquario.py)"""
import bpy, bmesh, math, os, sys, random
from mathutils import Matrix, Vector
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'preview3d', '_src')
# vidro nas quatro faces: norte e sul x 8,75-10,15; nascente e poente y 3,72-4,18; entre z 0,45 e 1,10. Os pilares CV1 ficam nos quatro cantos.
BL = (8.40, 3.50, 10.50, 4.40); VX = (8.75, 10.15); VY = (3.72, 4.18); VZ = (.45, 1.10); CENTRO = (9.45, 3.95); DESVIO_SOFA = .70
def almofadas():
    """as camas trazem almofadas que caíram ~3,5 m na simulação de tecido e ficaram enterradas na laje: apaga essa geometria perdida"""
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith('cama d'):
            bm = bmesh.new(); bm.from_mesh(o.data); v = [x for x in bm.verts if x.co.z < -1.0]
            if v: bmesh.ops.delete(bm, geom=v, context='VERTS'); bm.to_mesh(o.data); print('CORRIGIDO', o.name, len(v))
            bm.free()
def biblioteca():
    """funções de modelação originais, ligadas aos materiais que já existem na cena"""
    sys.dont_write_bytecode = True; sys.path.insert(0, SRC); antes = set(bpy.data.materials); import lib3d as L, materiais as M; M.todos()
    for n, m in list(L.MAT.items()):
        v = next((x for x in antes if x.name == m.name.rsplit('.', 1)[0] or x.name == m.name), None)
        if v: L.MAT[n] = v
    for m in set(bpy.data.materials)-antes:
        if m not in L.MAT.values(): bpy.data.materials.remove(m)
    import casa3d as C; return L, C
def caixa(o):
    q = [o.matrix_world @ Vector(c) for c in o.bound_box]; return [min(p.x for p in q), min(-p.y for p in q), min(p.z for p in q), max(p.x for p in q), max(-p.y for p in q), max(p.z for p in q)]
def tira(*ns):
    for n in ns:
        o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
def perto(nome, x, y):
    L = [o for o in bpy.data.objects if o.name.split('.')[0] == nome and o.type == 'MESH' and (lambda b: b[0]-.05 < x < b[3]+.05 and b[1]-.05 < y < b[4]+.05)(caixa(o))]; assert L, (nome, x, y); return L[0]
def lareira(L, C):
    x0, y0, x1, y1 = BL; a, b = VX; c, d = VY; z0, z1 = VZ; t = 5.65; k = 1.26; off = (-(x0/k) % 1, 0)
    for n, x, y in (('jarro', 10.12, 3.28),): bpy.data.objects.remove(perto(n, x, y))
    tira('lareira', 'lareira câmara', 'lareira aro', 'vidro da lareira', 'estante da lareira', 'banco da lareira', 'planta pendente'); bm = bmesh.new()
    def face(p, n):
        g = bm.faces.new([bm.verts.new(C.W(*v)) for v in p]); g.normal_update(); g.normal.dot(Vector(n)) < 0 and g.normal_flip()
    for ax, w, u0, u1, v0, v1, n in (('x', y0, x0, x1, a, b, (0, 1, 0)), ('x', y1, x0, x1, a, b, (0, -1, 0)), ('y', x0, y0, y1, c, d, (-1, 0, 0)), ('y', x1, y0, y1, c, d, (1, 0, 0))):
        P = (lambda u, z: (u, w, z)) if ax == 'x' else (lambda u, z: (w, u, z))
        for s, e, f, g in ((u0, v0, 0, t), (v1, u1, 0, t), (v0, v1, 0, z0), (v0, v1, z1, t)): face([P(s, f), P(e, f), P(e, g), P(s, g)], n)
    L.uv_box(bm, 'tijolo', None, off); L.obj('lareira', bm, 'tijolo'); i = .02
    C.cx('lareira câmara', 'fumo', (x0+i, y0+i, z0-.02, x1-i, y1-i, z0+.03), (x0+i, y0+i, z1-.02, x1-i, y1-i, z1+.02), *[(p, q, z0, r, s, z1) for p, r in ((x0+i, a), (b, x1-i)) for q, s in ((y0+i, c), (d, y1-i))])
    e, g, A = .045, .035, []
    for yy, s in ((y0, -1), (y1, 1)):
        p, q = sorted((yy+s*.012, yy-s*.05)); A += [(a, p, z0, a+e, q, z1), (b-e, p, z0, b, q, z1), (a, p, z0, b, q, z0+.05), (a, p, z1-.07, b, q, z1)]; h = sorted((yy+s*.012, yy+s*.034)); A.append((CENTRO[0]-.14, h[0], z0+.018, CENTRO[0]+.14, h[1], z0+.032))
    for xx, s in ((x0, -1), (x1, 1)): p, q = sorted((xx+s*.012, xx-s*.05)); A += [(p, c, z0, q, c+g, z1), (p, d-g, z0, q, d, z1), (p, c, z0, q, d, z0+.05), (p, c, z1-.07, q, d, z1)]
    C.cx('lareira aro', 'preto', *A, bev=.003); bm = bmesh.new(); u, v = z0+.05, z1-.07
    for yy in (y0+.03, y1-.03): bm.faces.new([bm.verts.new(C.W(*p)) for p in ((a+e, yy, u), (b-e, yy, u), (b-e, yy, v), (a+e, yy, v))])
    for xx in (x0+.03, x1-.03): bm.faces.new([bm.verts.new(C.W(*p)) for p in ((xx, c+g, u), (xx, d-g, u), (xx, d-g, v), (xx, c+g, v))])
    L.uv_box(bm, 'vidro'); o = L.obj('vidro da lareira', bm, 'vidro'); o['vidro'] = 1
    C.cx('lareira soleira rasante', 'travertino', (x0-.32, y0-.40, 0, x0, y1+.50, .012), (x1, y0-.40, 0, x1+.40, y1+.50, .012), (x0, y1, 0, x1, y1+.50, .012), veio=0, bev=.003)
    # faixas de pedra: prateleira corrida por cima do vidro e dois filetes, para dar linha horizontal ao bloco
    for zz, h, s in ((1.20, .075, .09), (2.152, .073, .022), (4.30, .05, .022)): C.cx('lareira faixa', 'travertino', (x0-s, y0-s, zz, x1+s, y1+s, zz+h), veio=0, bev=.004)
    # fogo ao centro, lido dos quatro lados: lenha e brasas recuam 0,18 m, chamas em planos cruzados
    for o in bpy.data.objects:
        n = o.name.split('.')[0]
        if n in ('lenha', 'brasas') or o.name == 'fogo': o.location.y -= CENTRO[1]-3.77
        if n in ('brasas', 'cinza'):
            fy, fx = (1.6, 1.5) if n == 'brasas' else (2.2, 1.5); o.location.y = 0; V = o.data.vertices  # cada pedra (icosfera de 12 vértices) muda de sítio sem se deformar
            for i in range(0, len(V), 12):
                g = V[i:i+12]; cx_ = sum(v.co.x for v in g)/12; cy_ = sum(v.co.y for v in g)/12; nx = max(x0+.08, min(x1-.08, CENTRO[0]+(cx_-CENTRO[0])*fx)); ny = max(-(y1-.07), min(-(y0+.07), -CENTRO[1]+(cy_+3.77)*fy))
                for v in g: v.co.x += nx-cx_; v.co.y += ny-cy_
        if n == 'lenha': o.scale.x *= 1.3; o.location.x = CENTRO[0]+(o.location.x-CENTRO[0])*1.7
    m, y = CENTRO; z = z0+.08; bm = bmesh.new(); lay = bm.loops.layers.uv.new('UVMap')
    for eixo, dn, du, w, h, fl in (('x', .05, .03, 1.12, .47, 0), ('x', -.03, -.08, .90, .39, 1), ('x', -.10, .10, .64, .31, 0), ('y', -.38, 0, .40, .34, 0), ('y', -.14, .02, .46, .44, 1), ('y', .12, -.01, .44, .42, 0), ('y', .36, .01, .38, .33, 1)):
        Q = [(m+du+s*w/2, y+dn, zz) if eixo == 'x' else (m+dn, y+du+s*w/2, zz) for s, zz in ((-1, z), (1, z), (1, z+h), (-1, z+h))]; f = bm.faces.new([bm.verts.new(C.W(*p)) for p in Q])
        for q, k_ in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): q[lay].uv = (1-k_[0] if fl else k_[0], k_[1])
    v = bpy.data.objects['chamas']; mt = v.data.materials[0]; bpy.data.objects.remove(v); me = bpy.data.meshes.new('chamas'); bm.to_mesh(me); bm.free(); me.materials.append(mt); o = bpy.data.objects.new('chamas', me); bpy.context.scene.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = False
    # TV alinhada com o meio do sofá em L (o sofá já nasce afastado do vidro quente)
    for n, x, y in (('móvel TV', 12.34, 6), ('televisão', 12.44, 6)):
        q = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in (n, {'móvel TV': 'aparador', 'televisão': 'tv'}.get(n, n)) and (lambda b: b[0]-.05 < x < b[3]+.05 and b[1]-.05 < y < b[4]+.05 and b[5] < 2)(caixa(o))]; assert len(q) == 1, (n, [o.name for o in q]); q[0].location.y -= DESVIO_SOFA
def aplicar():
    almofadas(); L, C = biblioteca()
    if 'grés' not in L.MAT: L.MAT['grés'], L.MI['grés'] = L.MAT['gres'], L.MI['gres']
    lareira(L, C); import aquario; aquario.mobiliario(perto, tira); aquario.faz(L, C); bpy.context.view_layer.update(); print('ALTERADO: lareira de quatro faces, despensa e aquário')
