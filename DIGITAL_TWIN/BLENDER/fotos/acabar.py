"""Aplica à cena do Blender (só em memória) os acabamentos escolhidos na app: PROJECT_DATABASE/escolhas.json + acabamentos.json. Mesma regra da visita: textura à escala real × cor."""
import bpy, json, math, os
from mathutils import Vector
DT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); J = lambda *p: json.load(open(os.path.join(DT, *p), encoding='utf8')); IS = ('iss', 'isp', 'ism')
def separa():
    S = J('BLENDER', 'scripts', 'separa.json'); N = {}
    for o in bpy.data.objects:
        if o.type != 'MESH': continue
        b = o.name.split('.')[0]
        for s in o.material_slots:
            if not s.material: continue
            m = s.material.name.split('.')[0]; n = next((n for n, (de, L) in S.items() if de == m and b in L), None)
            if n:
                if n not in N: N[n] = s.material.copy(); N[n].name = n
                s.link = 'OBJECT'; s.material = N[n]
def corta(o, i, Z):
    """divide as faces compridas pelo eixo das paredes das casas de banho, para o revestimento acabar no sítio certo"""
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); M = o.matrix_world.inverted(); R = M.to_3x3()
    for q in Z:
        for co, no in [((q[1], 0, 0), (1, 0, 0)), ((q[4], 0, 0), (1, 0, 0)), ((0, -q[2], 0), (0, 1, 0)), ((0, -q[5], 0), (0, 1, 0)), ((0, 0, q[3]), (0, 0, 1)), ((0, 0, q[6]), (0, 0, 1))]:
            g = [f for f in bm.faces if f.material_index == i]; bmesh.ops.bisect_plane(bm, geom=g+list({e for f in g for e in f.edges})+list({v for f in g for v in f.verts}), dist=1e-5, plane_co=M @ Vector(co), plane_no=(R @ Vector(no)).normalized())
    bm.to_mesh(o.data); bm.free()
def paredes_is():
    """as paredes das casas de banho passam a material próprio (face a face, pela divisão que está à frente dela)"""
    Z = [z for z in J('APPLICATION', 'public', 'visita', 'modelos', 'zonas.json')['zonas'] if z[0] in IS]; n = 0; novo = None
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.location.z < -50: continue
        for i, s in enumerate(list(o.material_slots)):
            if not s.material or s.material.name.split('.')[0] != 'parede': continue
            if novo is None: novo = s.material.copy(); novo.name = 'parede_is'
            corta(o, i, Z); R = o.matrix_world.to_3x3(); F = []
            for p in o.data.polygons:
                if p.material_index != i: continue
                c = o.matrix_world @ p.center + (R @ p.normal).normalized()*.06; x, y, z = c.x, -c.y, c.z
                if any(q[1] < x < q[4] and q[2] < y < q[5] and q[3] < z < q[6] for q in Z): F.append(p)
            if F:
                o.data.materials.append(novo)
                for p in F: p.material_index = len(o.data.materials)-1
                n += len(F)
    print('PAREDES IS', n)
def muda(m, o, b, roda):
    N, L = m.node_tree.nodes, m.node_tree.links; p = next(x for x in N if x.type == 'BSDF_PRINCIPLED'); cor = (*(o.get('cor') or b.get('tint') or (1, 1, 1)), 1)
    I = lambda k: p.inputs[k]
    def solta(k):
        for l in list(I(k).links): L.remove(l)
    if o.get('liso') or not b.get('tex'):
        for k in ('Base Color', 'Roughness', 'Normal'): solta(k)
        I('Base Color').default_value = cor; I('Roughness').default_value = o.get('rough', b.get('rough', .5)); I('Metallic').default_value = o.get('metal', 0); return
    t = o.get('tex') or b['tex']; H = next(h for h in (os.path.join(DT, 'TEXTURES', 'acabamentos', t), os.path.join(DT, '..', 'preview3d', 'ativos', 'texturas', t)) if os.path.exists(h)); r = b['size']/(o.get('s') or b['size'])
    for k in ('Base Color', 'Roughness', 'Normal'): solta(k)
    uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (r, r, 1); mp.inputs['Rotation'].default_value[2] = math.pi/2 if roda and o.get('veio') else 0; L.new(uv.outputs[0], mp.inputs[0])
    def img(f, cs): x = N.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(os.path.join(H, f+'.jpg'), check_existing=True); x.image.colorspace_settings.name = cs; L.new(mp.outputs[0], x.inputs[0]); return x.outputs[0]
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = cor; L.new(img('cor', 'sRGB'), mx.inputs[6]); L.new(mx.outputs[2], I('Base Color'))
    mm = N.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.use_clamp = True; mm.inputs[1].default_value = o.get('rough', 1 if o.get('tex') else b.get('rough', 1)); L.new(img('rug', 'Non-Color'), mm.inputs[0]); L.new(mm.outputs[0], I('Roughness'))
    nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'UVMap'; nm.inputs[0].default_value = o.get('n', .8) if o.get('tex') else b.get('normal', .5); L.new(img('nor', 'Non-Color'), nm.inputs[1]); L.new(nm.outputs[0], I('Normal')); I('Metallic').default_value = o.get('metal', 0)
def aplicar():
    separa(); paredes_is(); E = json.load(open(os.environ['ACABAMENTOS'], encoding='utf8')) if os.environ.get('ACABAMENTOS') else J('PROJECT_DATABASE', 'escolhas.json'); D = E.get('difs'); v2 = E.get('v', 1) >= 2; E = dict(E['esc']); B = J('BLENDER', 'visita', 'cozido', 'materiais.json'); [B.setdefault(n, {**B[de], 'base': de}) for n, (de, _) in J('BLENDER', 'scripts', 'separa.json').items() if de in B]; feitos = []; falta = []
    G = J('APPLICATION', 'public', 'dados', 'acabamentos.json')['grupos']; fr = next((g for g in G if g['id'] == 'frisos'), None)
    if fr and not v2 and 'frisos' not in E:  # escolhas antigas: mesma regra da app
        k = next((q for q in (E.get('lambril'), E.get('rodape')) if q and any(o['id'] == q for o in fr['ops'])), None)
        if k: E['frisos'] = k
    porzona = [k for k in E if '@' in k or not isinstance(E[k], str)]
    if porzona: print('AVISO escolhas por divisão não tratadas:', porzona)
    for g in G:
        k = E.get(g['id']); o = next((x for x in g['ops'] if x['id'] == k), None)
        if not o or o['id'] == 'p': continue
        for a in g['alvo']:
            n = 'parede_is' if g['id'] == 'parede_is' else a; M = [m for m in bpy.data.materials if m.users and (m.name == n or m.name.rsplit('.', 1)[0] == n and m.name.rsplit('.', 1)[1].isdigit())]; ro = g.get('roda') == 1 or isinstance(g.get('roda'), list) and a in g['roda']
            for m in M: muda(m, o, B['parede' if n == 'parede_is' else a], ro)
            (feitos if M else falta).append(f"{g['id']}:{n}={o['id']}")
    print('ACABAMENTOS', len(feitos), feitos, 'SEM MATERIAL', falta)
