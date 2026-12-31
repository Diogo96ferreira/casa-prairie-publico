"""Vistas técnicas em 4K a partir do modelo BIM: axonometria explodida, estrutura e instalações.
blender -b --factory-startup --python BLENDER/obra/tecnicas.py -- <w> <h> <amostras>"""
import bpy, sys, os, json, math; from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'filme')); from cena import *
w, h, s = map(int, sys.argv[sys.argv.index('--')+1:][:3]); OUT = os.path.join(DT, 'RENDERS', 'fotos' if w >= 3840 else 'teste'); os.makedirs(OUT, exist_ok=True); J = lambda n: json.load(open(os.path.join(DT, 'APPLICATION', 'public', 'dados', n+'.json'), encoding='utf8')); sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.gltf(filepath=os.path.join(DT, 'MODELS', 'prairie_bim.glb')); E = {e['id']: e for e in J('elementos')}; COR = dict(ELE='#d9a514', ITE='#1a9a83', AGU='#2b7de0', ESG='#8b5a2b', PLU='#3c9a62', AVC='#d8527c', FV='#3a4f9e')
lin = lambda x: (*[(v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4) for v in (int(x[i:i+2], 16)/255 for i in (1, 3, 5))], 1)
def mat(n, cor, rug=.5, alfa=1):
    m = bpy.data.materials.new(n); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = cor; b.inputs['Roughness'].default_value = rug
    if alfa < 1: b.inputs['Alpha'].default_value = alfa; b.inputs['Specular IOR Level'].default_value = 0
    return m
RD = {k: mat('rede_'+k, lin(c)) for k, c in COR.items()}; FT = mat('fantasma', (.62, .6, .56, 1), 1, .075); B0 = {o.name: (o.location.copy(), [m for m in o.data.materials]) for o in bpy.data.objects if o.type == 'MESH'}
chao = bpy.data.meshes.new('chao'); chao.from_pydata([(-400, -400, -9.5), (400, -400, -9.5), (400, 400, -9.5), (-400, 400, -9.5)], [], [(0, 1, 2, 3)]); chao.materials.append(mat('chao', (.8, .79, .765, 1), 1)); ch = bpy.data.objects.new('chao', chao); sc.collection.objects.link(ch)
motor(w, h, s, .012 if w >= 3840 else .04); wd = bpy.data.worlds.new('m'); sc.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (.95, .96, 1, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .75
sl = bpy.data.lights.new('s', 'SUN'); sl.energy = 2.6; sl.angle = .06; sl.color = (1, .95, .88); so = bpy.data.objects.new('s', sl); so.rotation_euler = (math.radians(48), 0, math.radians(38)); sc.collection.objects.link(so); sc.view_settings.use_white_balance = False; sc.view_settings.exposure = .15; sc.view_settings.look = 'AgX - Base Contrast'
o = camara(); sc.camera = o; o.data.type = 'PERSP'; r = sc.render; r.use_file_extension = False
def vista(nome, ver, sobe, de, para, l, mats=None, fundo=-9.5):
    fn = os.path.join(OUT, nome+'.png'); ch.location.z = fundo+9.5
    if w >= 3840 and os.path.exists(fn) and os.path.getsize(fn) > 1e6: return
    for n, (p, ms) in B0.items():
        q = bpy.data.objects[n]; e = E.get(n); q.hide_render = not e or not ver(e); q.location = p.copy()
        if e: q.location.z += sobe(e)
        for i in range(len(ms)): q.data.materials[i] = (mats(e) if mats and e else None) or ms[i]
    a, b = W(*de), W(*para); o.location = a; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (b-a).to_track_quat('-Z', 'Y'); o.data.lens = l; o.data.shift_y = 0; r.filepath = fn+'.tmp'; bpy.ops.render.render(write_still=True); os.replace(fn+'.tmp', fn); print('FOTO', nome, flush=True)
casa = lambda e: e['bb'][1] < 13 and e['piso'] != 'EXT' and e['disc'] in ('ARQ', 'EST', 'MOB', 'FV') and e['act'] != 'f2' and not (e['cat'].startswith('Muros'))
Z = dict(FUN=-3.6, RC=0, P1=5, COB=11)
def ex(e):
    z = Z.get(e['piso'], 0)
    return z+(-2.4 if e['cat'].startswith('LSF cobertura') else 1.6 if e['cat'] == 'Tetos' and e['piso'] == 'RC' else 1.8 if e['cam'] == 'chapa agrafada' or e['disc'] == 'FV' else 1.3 if e['cat'] == 'Tetos' else 0)
vista('27_Vista_explodida', casa, ex, (45, 49, 33), (7.6, 2.2, 4.5), 37, fundo=-5.6)
vista('28_Estrutura', lambda e: e['disc'] == 'EST' and not e['cat'].startswith('Muros') and e['cam'] not in ('diafragma', 'base da cobertura') and 'OSB' not in e['nome'] and 'Maciço' not in e['nome'], lambda e: 0, (32, 34, 15), (7.6, 2.4, 2.2), 38, fundo=-1.3)
REDE = ('ELE', 'ITE', 'AGU', 'ESG', 'PLU', 'AVC', 'FV'); vista('29_Instalacoes', lambda e: e['piso'] != 'EXT' and (e['disc'] in REDE or e['disc'] == 'ARQ' and re_par(e)), lambda e: 0, (30, 32, 17), (7.6, 2.4, 2.0), 38, lambda e: RD[e['disc']] if e['disc'] in RD else FT, fundo=-2) if (re_par := (lambda e: e['cam'] == 'acabamento exterior' or e['cam'] == 'chapa agrafada' or e['cat'] == 'Paredes interiores')) else None
print('FIM')
