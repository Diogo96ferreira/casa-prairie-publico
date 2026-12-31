"""Cena do filme sobre a CÓPIA do modelo mestre. Funções usadas por preparar.py, render.py, fotos e testes."""
import bpy, math, os, sys, json
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); DT = os.path.dirname(os.path.dirname(AQUI)); sys.path[:0] = [AQUI, os.path.join(DT, 'BLENDER', 'scripts')]; sys.dont_write_bytecode = True
import guiao as G
W = lambda x, y, z: Vector((x, -y, z)); O = bpy.data.objects
def motor(w, h, amostras, limiar=.02, rapido=False, persiste=True):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    cy.device = 'GPU'; cy.samples = amostras; cy.use_adaptive_sampling = True; cy.adaptive_threshold = limiar; cy.adaptive_min_samples = 16; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
    for a, v in (('denoising_use_gpu', True), ('denoising_input_passes', 'RGB_ALBEDO_NORMAL'), ('denoising_prefilter', 'ACCURATE'), ('denoising_quality', 'BALANCED' if rapido else 'HIGH')):
        if hasattr(cy, a): setattr(cy, a, v)
    cy.max_bounces = 8; cy.diffuse_bounces = 4 if rapido else 5; cy.glossy_bounces = 4; cy.transmission_bounces = 8; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 5; cy.caustics_reflective = cy.caustics_refractive = False; cy.use_light_tree = True
    r = sc.render; r.use_persistent_data = persiste; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.fps = G.FPS; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'; r.image_settings.compression = 40
    v = sc.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.use_white_balance = True; return sc
def ceu(nome):
    c = G.CENARIOS[nome]; sc = bpy.context.scene; f = next(p for p in (os.path.join(DT, 'ASSETS', 'hdri', c['hdr']+'.hdr'), os.path.join(DT, '..', 'preview3d', 'ativos', 'hdri', c['hdr']+'.hdr')) if os.path.exists(p))
    wd = sc.world or bpy.data.worlds.new('mundo'); sc.world = wd; wd.use_nodes = True; N, L = wd.node_tree.nodes, wd.node_tree.links; N.clear(); o = N.new('ShaderNodeOutputWorld'); b = N.new('ShaderNodeBackground'); e = N.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f, check_existing=True); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value[2] = math.radians(c['az']-90-(c['u']-.5)*360); L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], e.inputs[0]); L.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = c['forca']; L.new(b.outputs[0], o.inputs[0]); luz_noite(nome in ('azul', 'noite'))
EXTRA = [('L80 entrada', 7.4, -2.95, 2.40, 12), ('L81 entrada', 8.8, -2.95, 2.40, 12), ('L82 entrada', 10.4, -2.95, 2.40, 12), ('L83 aplique', 12.95, -1.2, 2.3, 8), ('L84 terraço', 1, 9.2, 2.4, 14), ('L85 terraço', 5, 9.2, 2.4, 14), ('L86 terraço', 9, 9.2, 2.4, 14), ('L87 terraço', 13, 9.2, 2.4, 14), ('L88 garagem', -.9, -7.2, 2.3, 8), ('L89 garagem', 4.9, -7.2, 2.3, 8), ('L90 porta da cozinha', -1.4, 2.9, 2.3, 8),
         ('jardim 1', 2.0, 14.3, -.75, 5), ('jardim 2', 6.6, 14.4, -.75, 5), ('jardim 3', 11.8, 14.4, -.75, 5), ('jardim 4', 16.6, 14.4, -.75, 5), ('jardim 5', 19.6, 11.6, -.6, 5), ('piscina 1', 5.2, 17, -1.75, 22), ('piscina 2', 9, 17, -1.85, 22), ('piscina 3', 12.8, 17, -1.75, 22)]
GARAGEM = [('L43', .38, -5.57), ('L44', 3.63, -5.57), ('L45', .38, -3.4), ('L46', 3.63, -3.4), ('L47', .38, -1.23), ('L48', 3.63, -1.23)]
def luz_noite(liga):
    """luzes exteriores: L80–L90 nas posições do projeto elétrico; jardim e piscina são PROPOSTA (circuitos previstos, sem posição de cada aparelho). Réguas LED da garagem L43–L48 sempre acesas."""
    for n, x, y in GARAGEM:
        if not O.get('gar '+n): d = bpy.data.lights.new('gar '+n, 'AREA'); d.shape = 'RECTANGLE'; d.size = 1.2; d.size_y = .08; d.energy = 16; d.color = (1, .82, .66); o = O.new('gar '+n, d); bpy.context.scene.collection.objects.link(o); o.location = W(x, y, 2.72)
    for n, x, y, z, w in EXTRA:
        o = O.get('ext '+n)
        if not o:
            d = bpy.data.lights.new('ext '+n, 'POINT'); d.shadow_soft_size = .06; d.color = (.55, .85, 1) if 'piscina' in n else (1, .62, .36); d.energy = w; o = O.new('ext '+n, d); bpy.context.scene.collection.objects.link(o); o.location = W(x, y, z)
        o.hide_render = o.hide_viewport = not liga
def camara():
    for m in list(bpy.context.scene.timeline_markers): bpy.context.scene.timeline_markers.remove(m)  # senão os marcadores trocam a câmara ativa
    d = bpy.data.cameras.get('filme') or bpy.data.cameras.new('filme'); o = O.get('filme') or O.new('filme', d)
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    d.sensor_width = 36; d.clip_start = .06; d.clip_end = 3000; return o
def poe(o, p, f):
    """coloca câmara, exposição e portas no fotograma f. Verticais direitas: até 14 graus de inclinação passam a deslocamento da objetiva (shift), como numa câmara técnica"""
    a, b, l, ev = G.camara(p, f); a, b = Vector(a), Vector(b); d = (b-a).length; h = math.hypot(b.x-a.x, b.y-a.y); incl = math.atan2(b.z-a.z, h); lim = math.radians(14) if p.get('vert', True) else 0; sh = max(-lim, min(lim, incl)); r = incl-sh
    al = W(b.x, b.y, a.z+math.tan(r)*h); o.location = W(*a); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (al-o.location).to_track_quat('-Z', 'Y'); o.data.lens = l; o.data.shift_y = math.tan(sh)*l/36; return ev, d
def portas(p, f):
    for q in O:
        if q.get('porta') or q.get('abre') is not None: q.rotation_euler.z = q.get('base', 0)+math.radians(q['abre'])*(G.porta(p, q.name, f) if q.name in p['portas'] else ABERTAS.get(q.name, 0))
ABERTAS = {}  # todas as portas fechadas por omissão; por plano, ver guião
def olha(p):
    sc = bpy.context.scene; v = sc.view_settings; v.white_balance_temperature = p['wb']; v.white_balance_tint = p['tinta']
def anima(o, p, desvio=0):
    """grava as chaves do plano (câmara e portas) na linha de tempo, a partir de desvio; devolve a curva de exposição"""
    sc = bpy.context.scene; o.animation_data_clear(); o.data.animation_data_clear(); ev = []; ant = None
    for f in range(-1, p['n']+1):
        e, dist = poe(o, p, f); ev.append(e); q = o.rotation_quaternion.copy()
        if ant and q.dot(ant) < 0: q.negate(); o.rotation_quaternion = q
        ant = q; k = desvio+f+1; o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k); o.data.keyframe_insert('lens', frame=k); o.data.keyframe_insert('shift_y', frame=k)
        o.data.dof.use_dof = p['foco'] is not None
        if p['foco'] is not None: o.data.dof.focus_distance = dist if p['foco'] == 0 else p['foco']; o.data.dof.aperture_fstop = p['f']
    for q in O:
        if q.get('abre') is None: continue
        q.animation_data_clear()
        if q.name in p['portas']:
            for f in range(-1, p['n']+1): q.rotation_euler.z = q.get('base', 0)+math.radians(q['abre'])*G.porta(p, q.name, f); q.keyframe_insert('rotation_euler', index=2, frame=desvio+f+1)
        else: q.rotation_euler.z = q.get('base', 0)+math.radians(q['abre'])*ABERTAS.get(q.name, 0)
    return ev

def afina():
    """acertos de material só na cópia: relva menos saturada, chama com movimento"""
    for n, sat, val in (('relva', .76, .95), ('prado', .74, .95), ('longe', .7, .85), ('folha_relva', .75, .85)):
        m = bpy.data.materials.get(n)
        if not m or m.node_tree.nodes.get('afina'): continue
        N, L = m.node_tree.nodes, m.node_tree.links; k = next(x for x in N if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']; hs = N.new('ShaderNodeHueSaturation'); hs.name = 'afina'; hs.inputs['Saturation'].default_value = sat; hs.inputs['Value'].default_value = val
        if k.is_linked: a = k.links[0].from_socket; L.new(a, hs.inputs['Color'])
        else: hs.inputs['Color'].default_value = k.default_value
        L.new(hs.outputs[0], k)
    m = bpy.data.materials['chamas']; N, L = m.node_tree.nodes, m.node_tree.links
    if not N.get('sobe'):
        uv = N.new('ShaderNodeUVMap'); mp = N.new('ShaderNodeMapping'); mp.name = 'sobe'; mp.inputs['Scale'].default_value = (3.2, 1.6, 1); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; s1 = N.new('ShaderNodeVectorMath'); s1.operation = 'SUBTRACT'; s1.inputs[1].default_value = (.5, .5, .5); m1 = N.new('ShaderNodeVectorMath'); m1.operation = 'MULTIPLY'; m1.inputs[1].default_value = (.13, .22, 0); ad = N.new('ShaderNodeVectorMath'); sep = N.new('ShaderNodeSeparateXYZ'); m2 = N.new('ShaderNodeVectorMath'); m2.operation = 'SCALE'
        L.new(uv.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs['Vector']); L.new(nz.outputs['Color'], s1.inputs[0]); L.new(s1.outputs[0], m1.inputs[0]); L.new(uv.outputs[0], sep.inputs[0]); L.new(m1.outputs[0], m2.inputs[0]); L.new(sep.outputs[1], m2.inputs['Scale']); L.new(uv.outputs[0], ad.inputs[0]); L.new(m2.outputs[0], ad.inputs[1])
        im = next(x for x in N if x.type == 'TEX_IMAGE'); im.extension = 'CLIP'; L.new(ad.outputs[0], im.inputs['Vector'])
        for i, e in ((1, '-frame/24*1.5'), (2, 'frame/24*.35')): d = mp.inputs['Location'].driver_add('default_value', i).driver; d.expression = e
    f = O.get('fogo')
    if f and not f.data.animation_data: f.data.driver_add('energy').driver.expression = '15*(1+.10*sin(frame*.38)*sin(frame*.22)+.06*sin(frame*.74))'
