"""Vídeo da obra a partir do modelo 4D. Duas partes com a MESMA câmara: 'obra' (modelo BIM a crescer) e 'casa' (modelo mestre acabado).
blender -b --factory-startup --python BLENDER/obra/obra.py -- obra <w> <h> <amostras> [fotogramas a,b,c]
blender -b BLENDER/CASA_MASTER.blend --python BLENDER/obra/obra.py -- casa <w> <h> <amostras> [fotogramas]"""
import bpy, sys, os, json, math, time; from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(AQUI), 'filme')); from cena import *
A = sys.argv[sys.argv.index('--')+1:]; parte, w, h, s = A[0], int(A[1]), int(A[2]), int(A[3]); so = [int(x) for x in A[4].split(',')] if len(A) > 4 else None
T = json.load(open(os.path.join(DT, 'PROJECT_DATABASE', 'saida', 'timelapse.json'), encoding='utf8')); N, CASA, SOBRE = T['N'], 252, 36; TOT = N+CASA-SOBRE; J = lambda n: json.load(open(os.path.join(DT, 'APPLICATION', 'public', 'dados', n+'.json'), encoding='utf8'))
OUT = os.path.join(DT, 'RENDERS', 'obra' if not so else 'teste'); os.makedirs(OUT, exist_ok=True); sc = bpy.context.scene
def camara_obra(o, f):
    k = f/(TOT-1); k = k*k*(3-2*k)*.35+k*.65; az = math.radians(108+92*k); R = 47-5*k; al = (8.5, 5.5, 1.2); o.location = W(al[0]+math.sin(az)*R, al[1]-math.cos(az)*R, 21-5.5*k); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (W(*al)-o.location).to_track_quat('-Z', 'Y'); o.data.lens = 40; o.data.shift_y = 0
if parte == 'obra':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.ops.import_scene.gltf(filepath=os.path.join(DT, 'MODELS', 'prairie_bim.glb')); M = J('materiais_bim'); E = {e['id']: e for e in J('elementos')}; TX = os.path.join(DT, '..', 'preview3d', 'ativos')
    for m in bpy.data.materials:
        b = m.node_tree and next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b and m.name.split('.')[0] in M: c = M[m.name.split('.')[0]]['cor'].lstrip('#'); b.inputs['Base Color'].default_value = (*[(lambda v: v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4)(int(c[i:i+2], 16)/255) for i in (0, 2, 4)], 1)
        if b and b.inputs['Alpha'].default_value < .9: b.inputs['Alpha'].default_value = 1; b.inputs['Transmission Weight'].default_value = .9; b.inputs['Roughness'].default_value = .03; m.surface_render_method = 'BLENDED'
    # terreno: natural -> escavado -> aterrado -> arranjado
    t = J('terreno'); nx, ny, st = t['nx'], t['ny'], t['s']; nat, pro = t['nat'], t['prop']; base = [9.]*(nx*ny)
    for e in E.values():
        bb = e['bb']
        if not bb or not (e['cat'] == 'Fundações' and e['cam'] in ('sob a laje', 'laje') or e['cat'] == 'Exteriores' and e['cam'] == 'pavimentos' or e['cam'] == 'piscina') or bb[3]-bb[0] > 60 or 'acesso' in e['nome'].lower(): continue
        for j in range(ny):
            y = t['y0']+j*st
            if bb[1] < y < bb[4]:
                for i in range(nx):
                    if bb[0] < t['x0']+i*st < bb[3]: base[j*nx+i] = min(base[j*nx+i], bb[2]-.05)
    fim_ = [min(p, b) for p, b in zip(pro, base)]; esc_ = [min(n, f) for n, f in zip(nat, fim_)]
    V = lambda z: [(t['x0']+(k % nx)*st, -(t['y0']+(k//nx)*st), z[k]) for k in range(nx*ny)]
    me = bpy.data.meshes.new('terreno'); me.from_pydata(V(nat), [], [(k, k+nx, k+nx+1, k+1) for j in range(ny-1) for k in range(j*nx, j*nx+nx-1)]); me.shade_smooth(); te = bpy.data.objects.new('terreno', me); sc.collection.objects.link(te); te.shape_key_add(name='nat')
    for nome, z in (('esc', esc_), ('fim', fim_)):
        q = te.shape_key_add(name=nome); q.data.foreach_set('co', [c for v in V(z) for c in v])
    q1, q2 = te.data.shape_keys.key_blocks['esc'], te.data.shape_keys.key_blocks['fim']
    def ch(o, p, v, f): setattr(o, p, v); o.keyframe_insert(p, frame=f)
    ch(q1, 'value', 0, T['esc'][0]); ch(q1, 'value', 1, T['esc'][1]); ch(q1, 'value', 1, T['ate'][0]); ch(q1, 'value', 0, T['ate'][1]); ch(q2, 'value', 0, T['ate'][0]); ch(q2, 'value', 1, T['ate'][1])
    at = me.attributes.new('mexido', 'FLOAT', 'POINT'); at.data.foreach_set('value', [min(1, abs(f-n)/.12) for f, n in zip(fim_, nat)])
    mt = bpy.data.materials.new('terreno'); mt.use_nodes = True; n_, l_ = mt.node_tree.nodes, mt.node_tree.links; b = n_['Principled BSDF']; b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .1; nz = n_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .9; nz.inputs['Detail'].default_value = 9; tc = n_.new('ShaderNodeTexCoord'); l_.new(tc.outputs['Object'], nz.inputs['Vector'])
    def rampa(a, c): r = n_.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].color = (*c, 1); l_.new(nz.outputs['Fac'], r.inputs[0]); return r
    er, tr = rampa((.028, .042, .014), (.068, .088, .032)), rampa((.12, .072, .04), (.23, .145, .085)); mx = n_.new('ShaderNodeMix'); mx.data_type = 'RGBA'; aa = n_.new('ShaderNodeAttribute'); aa.attribute_name = 'mexido'; mu = n_.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; l_.new(aa.outputs['Fac'], mu.inputs[0]); l_.new(mu.outputs[0], mx.inputs['Factor']); l_.new(er.outputs[0], mx.inputs['A']); l_.new(tr.outputs[0], mx.inputs['B']); l_.new(mx.outputs['Result'], b.inputs['Base Color']); bp = n_.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .08; l_.new(nz.outputs['Fac'], bp.inputs['Height']); l_.new(bp.outputs[0], b.inputs['Normal']); me.materials.append(mt)
    for v, f in ((0, T['esc'][0]), (1, T['esc'][0]+25), (1, T['ext'][0]), (0, T['f2'][1])): mu.inputs[1].default_value = v; mu.inputs[1].keyframe_insert('default_value', frame=f)
    lon = bpy.data.meshes.new('longe'); X0, X1, Y0, Y1 = t['x0'], t['x0']+(nx-1)*st, t['y0'], t['y0']+(ny-1)*st; q = [(0, 0), (nx-1, 0), (nx-1, ny-1), (0, ny-1)]; zc = [nat[j*nx+i] for i, j in q]; c4 = [(X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)]; cx, cy, cz = (X0+X1)/2, (Y0+Y1)/2, sum(zc)/4; fv = [(x, -y, z) for (x, y), z in zip(c4, zc)]+[(cx+(x-cx)*14, -(cy+(y-cy)*14), cz+(z-cz)*1.6-1) for (x, y), z in zip(c4, zc)]; lon.from_pydata(fv, [], [(i, (i+1) % 4, (i+1) % 4+4, i+4) for i in range(4)]); mv = mt.copy(); mv.node_tree.animation_data_clear(); next(n for n in mv.node_tree.nodes if n.type == 'MATH').inputs[1].default_value = 0; lon.materials.append(mv); sc.collection.objects.link(bpy.data.objects.new('longe', lon))
    ME = {i: (a, b) for i, a, b in T['E']}; nk = 0
    for o in list(bpy.data.objects):
        if o.type != 'MESH' or o.name in ('terreno', 'longe'): continue
        if o.name not in ME: o.hide_render = True; continue
        a, _ = ME[o.name]; a = max(1, int(round(a))); z = o.location.z; o.hide_render = True; o.keyframe_insert('hide_render', frame=0); o.hide_render = False; o.keyframe_insert('hide_render', frame=a); enterrado = (E[o.name]['bb'] or [0]*6)[5] < 0; o.location.z = z+(0 if enterrado else .9); o.keyframe_insert('location', index=2, frame=a); o.location.z = z; o.keyframe_insert('location', index=2, frame=a+9); nk += 1
        if E[o.name]['disc'] in ('PLU', 'ESG', 'AGU', 'ELE', 'ITE', 'AVC') and (E[o.name]['bb'] or [0]*6)[5] < .35 and E[o.name]['piso'] in ('EXT', 'FUN'): o.hide_render = True; o.keyframe_insert('hide_render', frame=int(T['ext'][1]))  # redes enterradas ficam tapadas
    print('animados', nk); FR = range(N)
else: FR = range(N-SOBRE, TOT)
motor(w, h, s, .04, True); ceu('manha'); olha(next(p for p in G.P if p['luz'] == 'manha')); sc.view_settings.exposure = next(G.camara(p, 0)[3] for p in G.P if p['luz'] == 'manha'); o = camara(); sc.camera = o; r = sc.render; r.use_motion_blur = False; r.use_file_extension = False
if parte == 'casa':
    for q in O:
        if q.get('abre') is not None: q.animation_data_clear(); q.rotation_euler.z = q.get('base', 0)
t0 = time.time()
for f in (so or FR):
    fn = os.path.join(OUT, f'{parte}_{f:05d}.png')
    if not so and os.path.exists(fn) and os.path.getsize(fn) > 5000 and open(fn, 'rb').read()[-12:-4].endswith(b'IEND'): continue
    sc.frame_set(f); camara_obra(o, f); sc.cycles.seed = f; r.filepath = fn+'.tmp'; bpy.ops.render.render(write_still=True); os.replace(fn+'.tmp', fn); print('FOTO', parte, f, round(time.time()-t0, 1), flush=True)
print('FIM', parte)
