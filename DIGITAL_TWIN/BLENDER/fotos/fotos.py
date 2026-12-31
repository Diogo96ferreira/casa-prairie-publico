"""Fotografias fotorrealistas (Cycles) com os acabamentos escolhidos na app.
blender -b BLENDER/CASA_MASTER.blend --python BLENDER/fotos/fotos.py -- <pasta de saída> <w> <h> <amostras> [parte/total] [filtro,filtro]
Mede a exposição de cada vista (medidor.json), salta as que já existem e grava para .tmp antes de mudar o nome, por isso pode parar e continuar."""
import sys, os, json, time, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'filme')]; from cena import *; import acabar, vistas, numpy as np
A = sys.argv[sys.argv.index('--')+1:]; OUT, w, h, s = A[0], *map(int, A[1:4]); K, NP = map(int, (A[4] if len(A) > 4 else '0/1').split('/')); FI = A[5].split(',') if len(A) > 5 else None; os.makedirs(OUT, exist_ok=True)
acabar.aplicar(); sc = motor(w, h, s, .012 if w > 2000 else .05, w < 2000); r = sc.render; r.use_motion_blur = False; r.use_file_extension = False; sc.cycles.seed = 7; o = camara(); sc.camera = o; sc.frame_set(9); v = sc.view_settings
if w > 2000: sc.cycles.denoising_prefilter = 'ACCURATE'; sc.cycles.max_bounces = 10; sc.cycles.diffuse_bounces = 6
for x in list(O):  # luzes antigas que o projeto elétrico já substitui (focos exteriores e réguas da garagem)
    if x.type == 'LIGHT' and (x.name.startswith('ext L') or x.name.startswith('gar L')): x.hide_render = True; x['fora'] = 1
JARD = {'jardim 1': (1.5, 15, .1), 'jardim 2': (6.5, 15, .1), 'jardim 3': (11.5, 15, .1), 'jardim 4': (16.5, 15, .1), 'jardim 5': (19.4, 8, .1), 'piscina 1': (5.6, 28, -.9), 'piscina 2': (9, 28, -.9), 'piscina 3': (12.6, 28, -.9)}
def noite(l):
    luz_noite(l)
    for x in O:
        if x.get('fora'): x.hide_render = True
    for n, p in JARD.items(): O['ext '+n].location = W(*p)
PR = []  # prado do vizinho: visto de dentro dos quartos fica queimado e parece neve; escurece-se só nessas vistas
for m in bpy.data.materials:
    if m.name.split('.')[0] == 'prado' and m.use_nodes:
        for n in list(m.node_tree.nodes):
            if n.type == 'BSDF_PRINCIPLED':
                e = n.inputs['Base Color']; g = m.node_tree.nodes.new('ShaderNodeHueSaturation')
                if e.links: m.node_tree.links.new(e.links[0].from_socket, g.inputs['Color'])
                else: g.inputs['Color'].default_value = e.default_value
                m.node_tree.links.new(g.outputs[0], e); PR.append((g, n, {k: n.inputs[k].default_value for k in ('Specular IOR Level', 'Sheen Weight', 'Coat Weight') if k in n.inputs}))
                print('PRADO', m.name, {k: (n.inputs[k].default_value, len(n.inputs[k].links)) for k in PR[-1][2]})
def telas():
    """deck fechado: telas transparentes descidas e lâminas da pérgola fechadas (posições de base.py, por pergola.json)"""
    D = json.load(open(os.path.join(H, '..', '..', 'APPLICATION', 'public', 'dados', 'pergola.json'), encoding='utf8')); x0, y0, x1, y1 = D['perg']; z0, z1 = D['z0'], D['z1']; R_ = []; mt = lambda n: next(m for m in bpy.data.materials if m.name.split('.')[0] == n)
    def malha(n, m, Q):
        me = bpy.data.meshes.new(n); V = []; F = []
        for q in Q: F.append(tuple(range(len(V), len(V)+4))); V += [W(*p) for p in q]
        me.from_pydata(V, [], F); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); R_.append(o)
    def caixa(a, b): x, y, z = a; X, Y, Z = b; c = [(i, j, k) for i in (x, X) for j in (y, Y) for k in (z, Z)]; return [[c[i] for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    G, P = [], []
    for l, a, b in D['telas']:
        s = l == 'S'; c = y1-.075 if s else x0+.075 if l == 'O' else x1-.075; p = (lambda u, n, z: (u, c+n, z)) if s else (lambda u, n, z: (c+n, u, z)); G.append([p(a, 0, z0), p(b, 0, z0), p(b, 0, z1), p(a, 0, z1)]); P += caixa(p(a, -.02, z0), p(b, .02, z0+.05))
        for u in (a, b): P += caixa(p(u-.025, -.03, z0), p(u+.025, .03, z1))
    pvc = bpy.data.materials.new('tela transparente'); pvc.use_nodes = True; nt = pvc.node_tree; nt.nodes.clear(); a_, b_, c_, d_, e_, f_ = [nt.nodes.new('ShaderNode'+q) for q in ('BsdfTransparent', 'BsdfGlossy', 'MixShader', 'OutputMaterial', 'Fresnel', 'Math')]  # película: reflexo mais fraco e baço do que o vidro
    a_.inputs[0].default_value = (.93, .94, .94, 1); b_.inputs['Roughness'].default_value = .09; f_.operation = 'MULTIPLY'; f_.inputs[1].default_value = .45; e_.inputs[0].default_value = 1.4
    for u, w_ in ((e_.outputs[0], f_.inputs[0]), (f_.outputs[0], c_.inputs[0]), (a_.outputs[0], c_.inputs[1]), (b_.outputs[0], c_.inputs[2]), (c_.outputs[0], d_.inputs[0])): nt.links.new(u, w_)
    malha('telas panos', pvc, G); malha('telas guias', mt('aluminio'), P); n = round((x1-x0-.3)/.2); L_ = (x1-x0-.3)/n; T_ = []
    for i in range(n): T_ += caixa((x0+.15+L_*i+.003, y0+.35, D['teto']-.006), (x0+.15+L_*(i+1)-.003, y1-.15, D['teto']+.006))
    malha('telas lâminas', mt('aluminio'), T_); return R_
TEL = telas()
MED = os.path.join(H, 'medidor.json'); T = json.load(open(MED)) if os.path.exists(MED) else {}
def mede(k):
    if k in T: return T[k]
    a = (r.resolution_x, r.resolution_y, sc.cycles.samples, r.image_settings.file_format); r.resolution_x, r.resolution_y, sc.cycles.samples = 192, 108, 24; r.image_settings.file_format = 'OPEN_EXR'; f = os.path.join(OUT, f'_m{K}.exr'); r.filepath = f; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(f); p = np.array(i.pixels[:]).reshape(-1, 4)[:, :3] @ (.2126, .7152, .0722); bpy.data.images.remove(i); os.remove(f); r.resolution_x, r.resolution_y, sc.cycles.samples, r.image_settings.file_format = a; p = np.clip(p, 1e-4, None); m = np.median(p); p = np.minimum(p, m*6); return round(float(np.log2(.18/np.exp(np.log(p).mean()))), 3)
L = [(d, i, z, luz, q) for d, (z, luz, Q) in vistas.V.items() for i, q in enumerate(Q, 1) if not FI or any(f in f'{d}_{i}' for f in FI)]; L = L[K::NP] if w < 2000 else L; ORD = ['manha', 'tarde', 'dourada', 'azul', 'noite']; L.sort(key=lambda t: ORD.index((t[4][3] if len(t[4]) > 3 else {}).get('luz', t[3]))); ult = None; vg = bpy.context.view_layer
for d, i, z, luz, q in L:
    k = f'{d}_{i}'; P = OUT; os.makedirs(P, exist_ok=True); fn = os.path.join(P, k+'.png'); lk = fn+'.v'
    if os.path.exists(fn): continue
    if NP > 1 and w > 2000:
        try: os.path.exists(lk) and time.time()-os.path.getmtime(lk) > 900 and os.remove(lk); os.close(os.open(lk, os.O_CREAT | os.O_EXCL))
        except OSError: continue
    x = q[3] if len(q) > 3 else {}; luz = x.get('luz', luz); fora = int(d[:2]) <= 4 or d[:2] in ('24', '25', '26'); [setattr(p, 'hide_render', not x.get('telas')) for p in TEL]; t0 = time.time()
    if luz != ult: ceu(luz); noite(luz in ('azul', 'noite', 'dourada')); ult = luz
    a, b = Vector(q[0]), Vector(q[1]); dz = z if a.z < 3 else 0; a.z += dz; b.z += dz; hh = math.hypot(b.x-a.x, b.y-a.y); o.location = W(*a); o.rotation_mode = 'QUATERNION'; livre = x.get('livre')
    o.rotation_quaternion = (W(b.x, b.y, b.z if livre else a.z)-o.location).to_track_quat('-Z', 'Y'); o.data.lens = q[2]; o.data.shift_y = 0 if livre else (b.z-a.z)/hh*q[2]/36; o.data.clip_start = x.get('perto', .06); o.data.dof.use_dof = False
    for p in O:
        if p.get('abre') is not None: p.animation_data_clear(); p.rotation_euler.z = p.get('base', 0)+(math.radians(p['abre'])*.92 if any(abs(p.location.x-m) < .15 and abs(-p.location.y-n) < .15 and (p.location.z > 2) == (z > 2) for m, n in x.get('abre', [])) else 0)
    vg.update(); dg = bpy.context.evaluated_depsgraph_get(); mn = 9; que = ''
    for u in [(math.cos(t*math.pi/8)*c, math.sin(t*math.pi/8)*c, e) for t in range(16) for c, e in ((1, 0), (.8, .6), (.8, -.6))]:
        hit, l, _, _, ob, _ = sc.ray_cast(dg, o.location, Vector(u))
        if hit and (l-o.location).length < mn: mn = (l-o.location).length; que = ob.name
    v.white_balance_temperature, v.white_balance_tint = {'manha': (5900, 0), 'tarde': (5800, 0), 'dourada': (7000, 0), 'azul': (5600, 0), 'noite': (5000, -6)}[luz] if fora else (vistas.WB.get(d[:2], 4300), -22)
    if d[:2] in vistas.TINTA: v.white_balance_tint = vistas.TINTA[d[:2]]
    for g, n, br in PR:
        g.inputs['Value'].default_value, g.inputs['Saturation'].default_value = vistas.PRADO.get(d[:2], (1, 1))
        for c, u in br.items(): n.inputs[c].default_value = 0 if d[:2] in vistas.PRADO else u
    e = mede(k); T[k] = e; v.exposure = e+x.get('ev', 0)+vistas.EV.get(d[:2], 0)+{'azul': -.7, 'noite': -.9}.get(luz, 0); r.filepath = fn+'.tmp%d' % K; bpy.ops.render.render(write_still=True); os.replace(fn+'.tmp%d' % K, fn)
    if os.path.exists(lk): os.remove(lk)
    print('FOTO', k, 'ev', round(v.exposure, 2), 'livre', round(mn, 2), que, round(time.time()-t0, 1), 's', flush=True)
json.dump(T, open(os.path.join(H, f'medidor{K}.json'), 'w')); print('FIM', K)
