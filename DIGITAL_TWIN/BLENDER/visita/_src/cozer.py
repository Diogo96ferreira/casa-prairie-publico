# -*- coding: utf-8 -*-
"""Passo 2: separa a casa em malhas para tempo real, abre UV de luz, coze a luz no Cycles e grava geometria crua.
blender -b casa_prairie_v2.blend --python _src/cozer.py -- prepara | coze <alvo...> | geo | pano"""
import bpy, bmesh, sys, os, json, math, time, ctypes, collections, random
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); P3 = os.path.dirname(H); OUT = os.path.join(P3, 'cozido'); A = sys.argv[sys.argv.index('--')+1:]; t0 = time.time(); sc = bpy.context.scene
SPP = int(os.environ.get('SPP', 256)); LADO = int(os.environ.get('LADO', 8192))
LIVRES = {'vidro', 'vidro_duche', 'agua', 'chamas', 'policarb', 'tela'}; PASSA = {'linho_leve', 'papel_arroz'}
CASA = json.load(open(os.path.join(H, 'casa.json'), encoding='utf-8'))
def diz(*a): print('COZ', round(time.time()-t0, 1), *a, flush=True)
def sel(L):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]
# divisões: caixas (x0,y0,z0,x1,y1,z1) na planta
Z = [('hall', 5.55, -2.2, -.1, 12.6, 3.4, 2.99), ('entrada', 5.4, -2.2, 2.6, 12.6, 0, 4.4), ('passadico', 5.6, 0, 2.9, 12.6, 3.4, 5.7), ('sala', 5.6, 3.4, -.1, 12.6, 8.45, 5.7)]
Z += [(d['n'], d['r'][0], d['r'][1], -.1, d['r'][2], d['r'][3], 2.8) for d in CASA['gf'] if d['n'] not in ('hall', 'sala', 'ter', 'ent')]+[(d['n'], d['r'][0], d['r'][1], 2.8, d['r'][2], d['r'][3], 5.7) for d in CASA['ff'] if d['n'] not in ('pas', 'vaz')]
def zona(P, N):
    """zona de cada face: centro ligeiramente à frente da superfície"""
    Q = P+N*.06; x, y, z = Q[:, 0], -Q[:, 1], Q[:, 2]; r = np.full(len(P), len(Z), np.int32)
    for i, (n, x0, y0, z0, x1, y1, z1) in reversed(list(enumerate(Z))): r[(x > x0-.002) & (x < x1+.002) & (y > y0-.002) & (y < y1+.002) & (z > z0) & (z < z1)] = i
    return r
def matbase(n): return n.split('.')[0] if n.rsplit('.', 1)[-1].isdigit() else n
ABERTAS = {i for i, z in enumerate(Z) if z[0] in ('hall', 'entrada', 'passadico', 'sala')}     # um só espaço: aí não há divisória que esconda o corte
def corta(bm):
    """cada parede pertence a uma só divisão: as que seguem para a divisão ao lado partem-se no eixo da divisória. Sem isto o acabamento e os reflexos mudavam em diagonal, a meio da parede.
    E sobem 3 mm para dentro do teto, para não se ver luz na junta"""
    for i, (n, x0, y0, z0, x1, y1, z1) in enumerate(Z):
        if i in ABERTAS: continue
        for k, c, lo, hi in ((0, x0, -y1, -y0), (0, x1, -y1, -y0), (1, -y0, x0, x1), (1, -y1, x0, x1)):
            bm.normal_update(); fs = []
            for f in bm.faces:
                if abs(f.normal.z) > .5: continue
                X = [v.co for v in f.verts]
                if min(q[k] for q in X) < c-.004 and max(q[k] for q in X) > c+.004 and max(q[1-k] for q in X) > lo-.35 and min(q[1-k] for q in X) < hi+.35 and max(q[2] for q in X) > z0 and min(q[2] for q in X) < z1: fs.append(f)
            if fs: no = Vector((1, 0, 0)) if k == 0 else Vector((0, 1, 0)); bmesh.ops.bisect_plane(bm, geom=fs+list({e for f in fs for e in f.edges})+list({v for f in fs for v in f.verts}), dist=1e-4, plane_co=no*c, plane_no=no)
def sobe(bm):
    for v in bm.verts:
        for h in (2.6, 5.65):
            if abs(v.co.z-h) < 1e-3: v.co.z = h+.003
def solda(bm, parede=False):
    """paredes e tetos: une vértices, parte as arestas nos encontros em T e junta faces complanares, para não haver frinchas nem emendas de luz"""
    corta(bm) if parede else None; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bm.verts.ensure_lookup_table(); X = np.array([v.co for v in bm.verts]); VS = list(bm.verts); n = 0
    for e in list(bm.edges):
        a, b = np.array(e.verts[0].co), np.array(e.verts[1].co); d = b-a; L = np.linalg.norm(d)
        if L < 1e-3: continue
        t = (X-a)@d/L; k = np.where((t > 5e-4) & (t < L-5e-4) & (np.linalg.norm(X-a-np.outer(t/L, d), axis=1) < 3e-4))[0]
        if not len(k): continue
        v0, v1 = e.verts; x0 = 0.0; ed = e
        for i in k[np.argsort(t[k])]:
            ed, nv = bmesh.utils.edge_split(ed, v0, (t[i]-x0)/(L-x0)); nv.co = VS[i].co; x0 = t[i]; v0 = nv; n += 1
            ed = next(q for q in nv.link_edges if v1 in q.verts)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); f0 = len(bm.faces); bm.normal_update(); FL = list(bm.faces); bm.faces.index_update(); zf = zona(np.array([f.calc_center_median() for f in FL]), np.array([f.normal for f in FL])); LE = [e for e in bm.edges if len(e.link_faces) != 2 or zf[e.link_faces[0].index] == zf[e.link_faces[1].index] or abs(e.link_faces[0].normal.z) < .5 and {zf[f.index] for f in e.link_faces} <= ABERTAS]      # chãos e tetos não se juntam entre divisões
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(.4), use_dissolve_boundaries=False, verts=bm.verts, edges=LE, delimit={'MATERIAL', 'NORMAL'}); bm.normal_update(); return n, f0, len(bm.faces)
# ------------------------------------------------------------------------------------------------ preparar
def prepara():
    est = [o for o in bpy.data.objects if o.type == 'MESH' and not o.hide_render and not o.get('inst')]; dg = bpy.context.evaluated_depsgraph_get(); V, F, k = [], [], 0
    for o in est:
        if any(matbase(s.material.name) in LIVRES for s in o.material_slots): continue
        me = o.data; v = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', v); M = np.array(o.matrix_world); v = v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]; V.extend(map(tuple, v)); F.extend([tuple(i+k for i in p.vertices) for p in me.polygons]); k += len(v)
    B = BVHTree.FromPolygons(V, F); diz('bvh', len(F)); rr = random.Random(3); DIR = [Vector((rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1))).normalized() for _ in range(24)]
    def aberto(p, n):
        s = 0; q = p+n*.004
        for d in DIR:
            if d.dot(n) < 0: d = -d
            h = B.ray_cast(q, d, 6); s += 6 if h[0] is None else h[3]
        return s/len(DIR)
    G = collections.defaultdict(list); virou = collections.Counter(); PID = []
    for o in est:
        base = o.name.split('.')[0]; imp = bool(o.get('origem')); me = o.data.copy(); M = o.matrix_world; me.transform(M)
        if M.determinant() < 0: me.flip_normals()
        nm = [matbase(s.material.name) for s in o.material_slots]; bm = bmesh.new(); bm.from_mesh(me)
        if base in ('casa parede', 'casa teto', 'casa reboco', 'casa tijolo', 'casa soalho', 'casa ceramico', 'casa forro'): diz('solda', base, solda(bm, base == 'casa parede')); (sobe(bm) if base == 'casa parede' else None)
        bm.faces.ensure_lookup_table()
        if base == 'piscina tanque':
            ct = Vector((9, -17, 0)); [f.normal_flip() for f in bm.faces if f.normal.dot(Vector((ct.x, ct.y, 5))-f.calc_center_median()) < 0]
        if base in ('cabo', 'cortina', 'escada lateral', 'espelho', 'jarro', 'planta pendente', 'latada folhas', 'máquina de roupa', 'projetor', 'lareira câmara') or base.startswith('cadeira'):
            seen = set()
            for f0 in bm.faces:
                if f0.index in seen: continue
                comp, st = [], [f0]; seen.add(f0.index)
                while st:
                    f = st.pop(); comp.append(f)
                    for e in f.edges:
                        for g in e.link_faces:
                            if g.index not in seen: seen.add(g.index); st.append(g)
                fechado = all(len(e.link_faces) == 2 for f in comp for e in f.edges)
                if nm[f0.material_index] in PASSA and base == 'cortina':
                    c = sum((f.calc_center_median() for f in comp), Vector())/len(comp); alvo = Vector((min(max(c.x, 0), 16), -4.5, c.z)); v = sum(f.normal.dot(alvo-f.calc_center_median())*f.calc_area() for f in comp) < 0
                elif fechado and len(comp) < 5000:
                    v = sum(f.normal.dot(f.calc_center_median())*f.calc_area() for f in comp) < 0 if len(comp) > 3 else False
                else:
                    am = sorted(comp, key=lambda f: -f.calc_area())[:10]; a = sum(aberto(f.calc_center_median(), f.normal)*f.calc_area() for f in am); b = sum(aberto(f.calc_center_median(), -f.normal)*f.calc_area() for f in am); v = b > a*1.25
                if v: bmesh.ops.reverse_faces(bm, faces=comp); virou[base] += 1
        area, tri = collections.Counter(), collections.Counter()
        for f in bm.faces: area[f.material_index] += f.calc_area(); tri[f.material_index] += len(f.verts)-2
        bm.to_mesh(me); bm.free(); cl = {}
        for i in area:
            n = nm[i]; d = tri[i]/max(area[i], 1e-6)
            if n in LIVRES: c = 'livre'
            elif n in PASSA: c = 'passa'
            elif base in ('prado', 'longe', 'rua') or (d > 700 and base != 'relvado'): c = 'vert'
            elif o.get('porta'): c = 'mob'
            elif o.get('grupo') or base in ('sofá do terraço', 'mesa de centro', 'espreguiçadeira'): c = 'mob'
            elif base in ('casa parede', 'casa teto'): c = 'int1'
            elif base in ('casa soalho', 'casa forro', 'casa carvalho_casa', 'casa ceramico', 'casa betao', 'casa tijolo', 'lareira', 'escada degraus', 'escada espelhos', 'escada lateral', 'escada lateral 2', 'rodapé', 'lareira soleira', 'lareira soleira rasante', 'lareira câmara', 'travessa de carvalho') or base.startswith(('aro ', 'peitoril', 'casa peitoril', 'friso', 'moldura de teto', 'painel de madeira', 'lareira faixa')): c = 'int2'
            elif base in ('relvado', 'acesso', 'terra', 'caminhos da horta', 'canteiros', 'muro', 'bordadura', 'pátio', 'estufa base', 'estufa terra', 'latada caminho', 'muro da rua', 'compostor', 'arrumos', 'arrumos cobertura', 'portão', 'portão aro', 'portão fundo') or base.startswith(('canil', 'latada', 'estufa', 'galinheiro')): c = 'lote'
            else: c = 'ext'
            cl[i] = c
        pid = len(PID); q = o.matrix_world.translation; PID.append(dict(n=o.name, porta=int(o.get('porta', 0)), abre=float(o.get('abre', 0)), at=[q.x, q.y, q.z], g=str(o.get('grupo', ''))))
        for c in set(cl.values()):
            m2 = me.copy()
            if len(set(cl.values())) > 1:
                bm = bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm, geom=[f for f in bm.faces if cl[f.material_index] != c], context='FACES'); bm.to_mesh(m2); bm.free()
            at = m2.attributes.new('pid', 'INT', 'FACE'); at.data.foreach_set('value', np.full(len(m2.polygons), pid, np.int32)); uvs = m2.uv_layers
            if 'UVMap' not in uvs and len(uvs): uvs[0].name = 'UVMap'
            for l in [l.name for l in uvs if l.name != 'UVMap']: uvs.remove(uvs[l])
            for a_ in [a.name for a in m2.color_attributes]: m2.color_attributes.remove(m2.color_attributes[a_])
            q = bpy.data.objects.new('coz_'+c, m2); sc.collection.objects.link(q)
            for i, s in enumerate(o.material_slots): q.material_slots[i].link = 'DATA'; m2.materials[i] = s.material
            G[c].append(q)
        o.hide_render = c not in ('livre',) or len(set(cl.values())) > 1
    diz('viradas', dict(virou)); col = bpy.data.collections.new('COZER'); sc.collection.children.link(col)
    for c, L in G.items():
        sel(L)
        if len(L) > 1: bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active; o.name = 'COZ '+c; me = o.data; diz(c, len(me.polygons), 'faces', round(sum(p.area for p in me.polygons)), 'm2')
        if c == 'livre': o.hide_render = True
        if c in ('int1', 'int2', 'mob', 'ext', 'lote'):
            me.uv_layers.new(name='UVL'); me.uv_layers.active = me.uv_layers['UVL']; me.uv_layers['UVMap'].active_render = True; sel([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
            bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='FRACTION', margin=dict(mob=.0007, int1=.003, int2=.0022).get(c, .0011), shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
            uv = np.empty(len(me.loops)*2, np.float32); me.uv_layers['UVL'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); a = 0; w = 0
            for p in me.polygons:
                w += p.area; q = uv[p.loop_start:p.loop_start+p.loop_total]; a += abs(np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]))/2
            diz(c, 'ocupa', round(a, 3), 'px/m', round(math.sqrt(a/w)*LADO)); assert uv.min() > -.001 and uv.max() < 1.001
    json.dump(PID, open(os.path.join(OUT, 'pid.json'), 'w', encoding='utf-8'), ensure_ascii=False); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'cozer.blend'), compress=False); diz('gravado')
# ------------------------------------------------------------------------------------------------ cozer
def gpu():
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in pr.devices]; cy = sc.cycles; sc.render.engine = 'CYCLES'; cy.device = 'GPU'; cy.samples = SPP; sc.render.bake.use_clear = True; cy.use_adaptive_sampling = False; cy.max_bounces = 12; cy.diffuse_bounces = 8; cy.sample_clamp_indirect = 6; cy.use_denoising = False
def neutro():
    """para cozer: sem normal maps (o relevo entra no browser) e sem metal (para a luz ficar gravada também nos metais)"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        for b in m.node_tree.nodes:
            if b.type == 'BSDF_PRINCIPLED':
                for l in list(b.inputs['Normal'].links): m.node_tree.links.remove(l)
                for l in list(b.inputs['Metallic'].links): m.node_tree.links.remove(l)
                b.inputs['Metallic'].default_value = 0; b.inputs['Coat Weight'].default_value = 0; b.inputs['Sheen Weight'].default_value = 0
    for o in bpy.data.objects:
        if o.type == 'MESH' and any(s.material and matbase(s.material.name) == 'agua' for s in o.material_slots): o.hide_render = True
def oidn(img, filtro=b'RT'):
    """limpa o ruído com o Open Image Denoise que vem com o Blender"""
    D = os.path.join(os.path.dirname(bpy.app.binary_path), 'blender.shared'); os.add_dll_directory(D); L = ctypes.CDLL(os.path.join(D, 'OpenImageDenoise.dll')); vp, sz = ctypes.c_void_p, ctypes.c_size_t
    L.oidnNewDevice.restype = vp; L.oidnNewDevice.argtypes = [ctypes.c_int]; L.oidnCommitDevice.argtypes = [vp]; L.oidnNewFilter.restype = vp; L.oidnNewFilter.argtypes = [vp, ctypes.c_char_p]; L.oidnSetSharedFilterImage.argtypes = [vp, ctypes.c_char_p, vp, ctypes.c_int, sz, sz, sz, sz, sz]; L.oidnSetFilterBool.argtypes = [vp, ctypes.c_char_p, ctypes.c_bool]; L.oidnCommitFilter.argtypes = [vp]; L.oidnExecuteFilter.argtypes = [vp]; L.oidnGetDeviceError.argtypes = [vp, ctypes.POINTER(ctypes.c_char_p)]; L.oidnGetDeviceError.restype = ctypes.c_int
    d = L.oidnNewDevice(1); L.oidnCommitDevice(d); f = L.oidnNewFilter(d, filtro); a = np.ascontiguousarray(img, np.float32); o = np.zeros_like(a); h, w = a.shape[:2]
    for n, x in ((b'color', a), (b'output', o)): L.oidnSetSharedFilterImage(f, n, x.ctypes.data, 3, w, h, 0, 0, 0)
    if filtro == b'RT': L.oidnSetFilterBool(f, b'hdr', True)
    L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = ctypes.c_char_p(); c = L.oidnGetDeviceError(d, ctypes.byref(e)); diz('oidn', c, e.value); return o if c == 0 else a
def coze(c):
    o = bpy.data.objects['COZ '+c]; me = o.data; sel([o]); bk = sc.render.bake; bk.use_selected_to_active = False; bk.margin = (12 if c in ('int1', 'int2') else 6)*LADO//4096; bk.margin_type = 'EXTEND'
    kw = dict(type='COMBINED') if c == 'passa' else dict(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'})
    if c in ('vert', 'passa'):
        ca = me.color_attributes.new('LUZ', 'FLOAT_COLOR', 'CORNER'); me.color_attributes.active_color = ca; bpy.ops.object.bake(target='VERTEX_COLORS', **kw); a = np.empty(len(me.loops)*4, np.float32); me.color_attributes['LUZ'].data.foreach_get('color', a); a = a.reshape(-1, 4)[:, :3]; np.save(os.path.join(OUT, 'luz_%s.npy' % c), a); diz(c, 'vertices', a.mean(), np.percentile(a, [1, 50, 99])); return
    im = bpy.data.images.new('L_'+c, LADO, LADO, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for s in o.material_slots: N = s.material.node_tree.nodes; n = N.new('ShaderNodeTexImage'); n.image = im; N.active = n
    me.uv_layers.active = me.uv_layers['UVL']; me.uv_layers['UVMap'].active_render = True; bpy.ops.object.bake(target='IMAGE_TEXTURES', **kw); diz(c, 'cozido')
    a = np.empty(LADO*LADO*4, np.float32); im.pixels.foreach_get(a); a = np.nan_to_num(a.reshape(LADO, LADO, 4)[..., :3]); np.save(os.path.join(OUT, 'bruto_%s.npy' % c), a.astype(np.float16)); a = oidn(a); np.save(os.path.join(OUT, 'luz_%s.npy' % c), a.astype(np.float16)); diz(c, a.mean(), np.percentile(a, [1, 50, 99]))
# ------------------------------------------------------------------------------------------------ geometria
def clareia(L, inv, tl):
    """vértices enterrados noutra peça ficam pretos e sujam a costura: recebem a luz dos vizinhos"""
    T = inv[tl]; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); E = np.concatenate([E, E[:, ::-1]]); lu = np.array([.3, .6, .1], np.float32)
    for _ in range(4):
        y = L@lu; mx = np.zeros(len(L), np.float32); np.maximum.at(mx, E[:, 0], y[E[:, 1]]); n = np.bincount(E[:, 0], minlength=len(L)); bom = y[E[:, 1]] > .5*mx[E[:, 0]]; w = np.bincount(E[:, 0], bom, len(L)); md = np.column_stack([np.bincount(E[:, 0], L[E[:, 1], i]*bom, len(L))/np.maximum(w, 1) for i in range(3)]); m = (y < .45*mx) & (n > 0); L[m] = (.75*md[m]).astype(np.float32)
    for _ in range(3):                                             # alisa o ruído sem apagar as sombras
        y = L@lu; q = y[E[:, 1]]/np.maximum(y[E[:, 0]], 1e-5); k = np.exp(-np.log(np.clip(q, .05, 20))**2/.18); w = 1+np.bincount(E[:, 0], k, len(L)); L = np.column_stack([(L[:, i]+np.bincount(E[:, 0], L[E[:, 1], i]*k, len(L)))/w for i in range(3)]).astype(np.float32)
    return L
def arestas(P, vi, uvl, me, pid):
    """arestas boleadas (2 a 6 mm) são mais finas do que um ponto do mapa de luz e apanhavam o preto do vizinho: usam a luz da face grande a que pertencem"""
    nf = len(me.polygons); ls = np.empty(nf, np.int32); lt = np.empty(nf, np.int32); ar = np.empty(nf, np.float32); fn = np.empty(nf*3, np.float32); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('area', ar); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3)
    lp = np.repeat(np.arange(nf), lt); nx = np.arange(len(vi))+1; nx[ls+lt-1] = ls; L = np.linalg.norm(P-P[nx], axis=1); mx = np.zeros(nf, np.float32); np.maximum.at(mx, lp, L); w = ar/np.maximum(mx, 1e-6)*np.where(lt == 3, 2, 1); fino = np.where(w < .007)[0]; novo = uvl.copy(); o = np.argsort(vi, kind='stable'); ini = np.searchsorted(vi[o], np.arange(vi.max()+2)); n = 0
    for f in fino:
        r = range(ls[f], ls[f]+lt[f]); c = {int(lp[k]) for l in r for k in o[ini[vi[l]]:ini[vi[l]+1]]}; c = [g for g in c if w[g] > max(.012, 4*w[f]) and pid[g] == pid[f] and fn[g]@fn[f] > .3]
        if not c: continue
        g = max(c, key=lambda g: (round(float(fn[g]@fn[f]), 1), ar[g])); q = np.arange(ls[g], ls[g]+lt[g]); m = uvl[q].mean(0)
        for l in r: k = q[np.linalg.norm(P[q]-P[l], axis=1).argmin()]; d = m-uvl[k]; novo[l] = uvl[k]+np.sign(d)*np.minimum(np.abs(d), 1.2/4096)
        n += 1
    diz('arestas', n, 'de', len(fino)); return novo
def escondidas(c, P, uvl, me, pid, PID):
    """a luz é cozida com as portas fechadas: os topos da folha e o interior do aro ficavam pretos e viam-se ao abrir; usam a luz da face iluminada mais próxima da mesma peça"""
    f = os.path.join(OUT, 'luz_%s.npy' % c)
    if not os.path.exists(f): return uvl
    L = np.load(f, mmap_mode='r'); N = len(L); nf = len(me.polygons); ls = np.empty(nf, np.int32); lt = np.empty(nf, np.int32); ar = np.empty(nf, np.float32); fn = np.empty(nf*3, np.float32); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('area', ar); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3); novo = uvl.copy(); n = 0
    for p in np.unique(pid):
        if not PID[p]['n'].startswith(('porta', 'aro ', 'portão')): continue
        F = np.where(pid == p)[0]; R = [np.arange(ls[g], ls[g]+lt[g]) for g in F]; ce = np.array([P[r].mean(0) for r in R]); lu = np.empty(len(F))
        for i, r in enumerate(R):
            m = uvl[r].mean(0); q = np.vstack([m, (uvl[r]+m)/2]); q = np.clip((q*N).astype(int), 0, N-1); lu[i] = np.median(np.asarray(L[q[:, 1], q[:, 0]], 'f4')@np.array([.3, .6, .1]))
        gr = ar[F] > .02
        if not gr.any(): continue
        ref = np.median(lu[gr & (lu > 1e-3)]) if (gr & (lu > 1e-3)).any() else 0; cl = np.where(gr & (lu > .5*ref))[0]
        if not len(cl): continue
        for i in np.where(lu < .3*ref)[0]:
            k = [min(np.linalg.norm(P[R[j]]-ce[i], axis=1).min(), np.linalg.norm(ce[j]-ce[i])) for j in cl]; r = R[cl[int(np.argmin(k))]]; m = uvl[r].mean(0)
            for l in R[i]: u = uvl[r[np.linalg.norm(P[r]-P[l], axis=1).argmin()]]; d = m-u; novo[l] = u+np.sign(d)*np.minimum(np.abs(d), 3/4096)
            n += 1
    diz('escondidas', c, n); return novo
def geo():
    J, BIN, off = [], open(os.path.join(OUT, 'geo.bin'), 'wb'), 0; PID = json.load(open(os.path.join(OUT, 'pid.json'), encoding='utf-8'))
    def grava(a):
        nonlocal off
        b = a.tobytes(); BIN.write(b); r = [off, len(b)]; off += len(b); return r
    for c in ('int1', 'int2', 'mob', 'ext', 'lote', 'vert', 'passa', 'livre'):
        o = bpy.data.objects.get('COZ '+c)
        if not o: continue
        me = o.data; me.calc_loop_triangles(); nl, nt, nf = len(me.loops), len(me.loop_triangles), len(me.polygons)
        def g(col, attr, n, t=np.float32): a = np.empty(n, t); col.foreach_get(attr, a); return a
        co = g(me.vertices, 'co', len(me.vertices)*3).reshape(-1, 3); vi = g(me.loops, 'vertex_index', nl, np.int32); no = g(me.corner_normals, 'vector', nl*3).reshape(-1, 3); uv = g(me.uv_layers['UVMap'].data, 'uv', nl*2).reshape(-1, 2); uvl = g(me.uv_layers['UVL'].data, 'uv', nl*2).reshape(-1, 2) if 'UVL' in me.uv_layers else np.zeros((nl, 2), np.float32)
        tl = g(me.loop_triangles, 'loops', nt*3, np.int32).reshape(-1, 3); tp = g(me.loop_triangles, 'polygon_index', nt, np.int32); mi = g(me.polygons, 'material_index', nf, np.int32)[tp]; pid = g(me.attributes['pid'].data, 'value', nf, np.int32)[tp]
        fl = os.path.join(OUT, 'luz_%s.npy' % c); luz = np.load(fl) if c in ('vert', 'passa') and os.path.exists(fl) else np.zeros((nl, 3), np.float32); P = co[vi]
        if c in ('int2', 'mob', 'ext'): uvl = arestas(P, vi, uvl, me, g(me.attributes['pid'].data, 'value', nf, np.int32)); uvl = escondidas(c, P, uvl, me, g(me.attributes['pid'].data, 'value', nf, np.int32), PID)
        if c in ('vert', 'passa'):                                   # média por vértice (posição + normal), limpa o ruído
            k = np.column_stack([vi, np.round(no*8).astype(np.int32)]); _, inv = np.unique(k, axis=0, return_inverse=True); inv = inv.ravel(); n = np.bincount(inv); luz = np.column_stack([np.bincount(inv, luz[:, i])/n for i in range(3)]).astype(np.float32); luz = clareia(luz, inv, tl)[inv]
        if c == 'vert':                                               # travessas das cadeiras: os vértices ficam dentro das pernas (pretos); herdam a luz da peça visível mais próxima
            for p in np.unique(pid):
                if not PID[p]['n'].startswith('cadeira'): continue
                q = np.unique(tl[pid == p]); lum = luz[q].mean(1); lim = .12*np.median(lum[lum > 1e-4]) if (lum > 1e-4).any() else 0; esc, cl_ = q[lum < lim], q[lum >= lim*2]
                if not len(esc) or not len(cl_): continue
                for i in range(0, len(esc), 512):
                    e_ = esc[i:i+512]; dd = np.linalg.norm(P[e_][:, None]-P[cl_][None], axis=2)+.12*(1-no[e_]@no[cl_].T); k6 = np.argpartition(dd, min(6, len(cl_)-1), axis=1)[:, :6]; luz[e_] = luz[cl_][k6].mean(1)
                diz('cadeira', PID[p]['n'], len(esc), 'de', len(q))
        ce = P[tl].mean(1); fn = np.cross(P[tl[:, 1]]-P[tl[:, 0]], P[tl[:, 2]]-P[tl[:, 0]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); zo = zona(ce, fn)
        if c in ('mob', 'vert', 'passa', 'livre'):                    # peça inteira na divisão onde está a maior parte
            for p in np.unique(pid):
                m = pid == p
                if zo[m].size and PID[p]['n'].split('.')[0] not in ('prado', 'longe'): zo[m] = np.bincount(zo[m]).argmax()
        por_ = np.array([p['porta'] for p in PID])[pid]*(pid+1); key = np.column_stack([zo, mi, por_]); U, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel()
        for u, (z, m, d) in enumerate(U):
            L = tl[inv == u].ravel(); q = np.column_stack([P[L], no[L], uv[L], uvl[L], luz[L]]).astype(np.float32); r = np.column_stack([np.round(q[:, :3]*2e4), np.round(q[:, 3:6]*200), np.round(q[:, 6:10]*2e4), np.round(q[:, 10:]*500)]).astype(np.int32); r = np.ascontiguousarray(r).view(np.dtype((np.void, r.dtype.itemsize*r.shape[1]))).ravel(); _, ix, iv = np.unique(r, return_index=True, return_inverse=True); q = q[ix]
            J.append(dict(c=c, z=Z[z][0] if z < len(Z) else 'fora', m=matbase(o.material_slots[m].material.name), porta=PID[d-1] if d else None, n=len(q), t=len(L)//3, v=grava(q), i=grava(iv.ravel().astype(np.uint32))))
        diz('geo', c, len(U))
    # vegetação: modelos únicos + matrizes
    I = collections.defaultdict(list); M = {}
    for o in bpy.data.objects:
        if o.get('inst'): I[o.data.name].append([round(x, 4) for r in o.matrix_world.transposed() for x in r]); M[o.data.name] = o.data
    for n, me in M.items():
        me.calc_loop_triangles(); nl, nt = len(me.loops), len(me.loop_triangles); f = lambda col, attr, n_, t=np.float32: (lambda a: (col.foreach_get(attr, a), a)[1])(np.empty(n_, t)); co = f(me.vertices, 'co', len(me.vertices)*3).reshape(-1, 3); vi = f(me.loops, 'vertex_index', nl, np.int32); no = f(me.corner_normals, 'vector', nl*3).reshape(-1, 3); uv = f(me.uv_layers[0].data, 'uv', nl*2).reshape(-1, 2); tl = f(me.loop_triangles, 'loops', nt*3, np.int32).reshape(-1, 3); tm = f(me.loop_triangles, 'material_index', nt, np.int32); P = co[vi]
        lo, hi = co.min(0), co.max(0); ct = (lo+hi)/2; ct[2] = lo[2]+(hi[2]-lo[2])*.62; ra = np.maximum((hi-lo)/2, .05); d = np.linalg.norm((P-ct)/ra, axis=1); ao = np.clip(.30+.70*np.clip(d, 0, 1)**2, 0, 1)*np.clip(.62+.38*(P[:, 2]-lo[2])/(hi[2]-lo[2]+1e-6), 0, 1)
        for m in np.unique(tm):
            L = tl[tm == m].ravel(); q = np.column_stack([P[L], no[L], uv[L], uv[L]*0, ao[L], ao[L], ao[L]]).astype(np.float32); r = np.ascontiguousarray(np.round(q*np.array([1e4]*3+[60]*3+[1e4]*4+[100]*3)).astype(np.int32)); r = r.view(np.dtype((np.void, r.dtype.itemsize*r.shape[1]))).ravel(); _, ix, iv = np.unique(r, return_index=True, return_inverse=True); q = q[ix]
            J.append(dict(c='inst', z='fora', m=matbase(me.materials[m].name), modelo=n, n=len(q), t=len(L)//3, v=grava(q), i=grava(iv.ravel().astype(np.uint32)), lo=lo.tolist(), hi=hi.tolist()))
    json.dump(dict(malhas=J, inst=I, zonas=Z, vaos=CASA['vaos']), open(os.path.join(OUT, 'geo.json'), 'w', encoding='utf-8'), ensure_ascii=False); BIN.close(); diz('malhas', len(J), 'MB', off//1048576, 'tri', sum(j['t'] for j in J if j['c'] != 'inst'), 'verts', sum(j['n'] for j in J if j['c'] != 'inst')); [diz('INST', n, len(v), [(j['m'], j['t']) for j in J if j.get('modelo') == n]) for n, v in I.items()]
# ------------------------------------------------------------------------------------------------ panoramas de cada divisão (reflexos)
def pano():
    P = dict(hall=(8.8, .9, 1.6), entrada=(8.8, -1.1, 2.4), sala=(8.6, 5.9, 1.9), passadico=(9.0, 2.4, 4.5), fora=(9.0, 13.6, 1.8), norte=(9.0, -9, 1.8))
    for z in Z:
        if z[0] not in P: P[z[0]] = ((z[1]+z[4])/2, (z[2]+z[5])/2, (max(z[3], 0)+min(z[6], 5.6 if z[3] > 2 else 2.6))/2+.15)
    P['coz'] = (-.2, 2.6, 1.55); P['jan'] = (3.4, 6.3, 1.55); P['janr'] = (4.3, 4.0, 1.55); P['mst'] = (15.3, 5.6, 4.5); P['esc'] = (14.2, 6.4, 1.5); P['q2'] = (2.2, 2.7, 4.5); P['q3'] = (2.0, 5.6, 4.5)
    d = bpy.data.cameras.new('pano'); d.type = 'PANO'; d.panorama_type = 'EQUIRECTANGULAR'; o = bpy.data.objects.new('pano', d); sc.collection.objects.link(o); sc.camera = o; o.rotation_euler = (math.pi/2, 0, -math.pi/2); sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'
    def tira(n, w, h):
        sc.render.resolution_x, sc.render.resolution_y = w, h; fn = os.path.join(OUT, 'pano_'+n); sc.render.filepath = fn+'.exr'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(fn+'.exr'); im.colorspace_settings.name = 'Non-Color'; a = np.empty(w*h*4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4)[::-1, :, :3]
        if n != 'ceu': a = oidn(np.minimum(a, 60), b'RT')
        np.save(fn+'.npy', a.astype(np.float32)); os.remove(fn+'.exr')
    for n, (x, y, z) in P.items(): o.location = (x, -y, z); tira(n, 1024, 512)
    json.dump(P, open(os.path.join(OUT, 'panos.json'), 'w')); diz('panos', len(P))
    for q in bpy.data.objects:
        if q.type in ('MESH', 'LIGHT'): q.hide_render = True
    tira('ceu', 4096, 2048); diz('ceu')
if A[0] == 'prepara': prepara()
if A[0] == 'coze': gpu(); neutro(); [coze(c) for c in A[1:]]
if A[0] == 'geo': geo()
if A[0] == 'pano': gpu(); pano()
