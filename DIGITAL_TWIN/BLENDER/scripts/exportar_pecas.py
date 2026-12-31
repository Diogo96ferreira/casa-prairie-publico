"""Exporta as peças visíveis do modelo mestre (exceto vegetação, terreno e paredes) para pecas.npz, em coordenadas da planta (x E, y S, z cima)."""
import bpy, sys, re, json, numpy as np
OUT = sys.argv[-1]; FORA = re.compile(r'^(casa |relva|relvado|prado|longe|sebe|árvore|alfazema|hortícola|pequenos frutos|rua$|chamas|brasas|cinza|lenha|pátio$|terra$|embasamento)')
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import correcoes; correcoes.aplicar(); dg = bpy.context.evaluated_depsgraph_get(); D = {}; M = []
for o in list(bpy.context.scene.objects):
    if o.type != 'MESH' or FORA.match(o.name) or o.location.z < -50: continue
    n = len(o.data.polygons); alvo = 900 if re.match(r'^(latada folhas|planta|potted|wicker|jarro)', o.name) else 3500
    m = None
    if n > alvo: m = o.modifiers.new('dec', 'DECIMATE'); m.ratio = max(.004, alvo/n/1.6)
    dg.update(); e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); nv = len(me.vertices); nt = len(me.loop_triangles)
    v = np.empty(nv*3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); mw = np.array(o.matrix_world); v = v@mw[:3, :3].T+mw[:3, 3]; v = v*[1, -1, 1]
    t = np.empty(nt*3, 'i4'); me.loop_triangles.foreach_get('vertices', t); t = t.reshape(-1, 3)[:, ::-1]; mi = np.empty(nt, 'i4'); me.loop_triangles.foreach_get('material_index', mi)
    k = f'p{len(M)}'; D[k+'v'] = v.astype('f4'); D[k+'t'] = t; D[k+'m'] = mi; M.append(dict(n=o.name, mats=[s.material.name if s.material else '' for s in o.material_slots], tri=nt)); e.to_mesh_clear()
    if m: o.modifiers.remove(m)
D['meta'] = np.frombuffer(json.dumps(M).encode(), 'u1'); np.savez_compressed(OUT, **D); print('PECAS', len(M), sum(x['tri'] for x in M))
