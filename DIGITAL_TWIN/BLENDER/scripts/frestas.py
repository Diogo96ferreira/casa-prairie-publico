"""Procura frestas: de vários pontos de cada divisão lança raios em todas as direções e regista os que veem o avesso de uma parede ou fogem para o céu sem passar por vidro.
blender -b BLENDER/visita/cozido/cozer.blend --python frestas.py -- <saida.json>"""
import bpy, sys, json, math, random, os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
random.seed(3); H = os.path.dirname(os.path.abspath(__file__)); K = json.load(open(H+'/../visita/_src/casa.json', encoding='utf8')); vs, fs, ma, ob = [], [], [], []
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.name.startswith('COZ '): continue
    me = o.data; n = len(vs); vs += [o.matrix_world@v.co for v in me.vertices]; nm = [s.material.name if s.material else '?' for s in o.material_slots] or ['?']
    for p in me.polygons: fs.append([n+i for i in p.vertices]); ma.append(nm[p.material_index]); ob.append(o.name[4:])
B = BVHTree.FromPolygons(vs, fs); print('faces', len(fs)); R = {}
for r, z in [(r, 0) for r in K['gf'] if r['t'] not in 'xo']+[(r, 3) for r in K['ff'] if r['t'] not in 'xo']+[(dict(n='passadico', r=[5.8, 1.7, 12.4, 3.2]), 3)]:
    x0, y0, x1, y1 = r['r']
    for i in range(6):
        e = V((random.uniform(x0+.4, x1-.4), -random.uniform(y0+.4, y1-.4), z+1.6))
        if B.ray_cast(e, V((0, 0, -1)), 1.75)[0] is None: continue
        for k in range(9000):
            t = (k+.5)/9000; a = math.pi*(1+5**.5)*k; c = 1-2*t; s = (1-c*c)**.5; d = V((s*math.cos(a), s*math.sin(a), c)); p, n, f, L = B.ray_cast(e, d)
            if p is None: q, tipo = e+d*3, 'CEU'; q = None if d.z < 0 else q
            elif n.dot(d) > 1e-3 and ob[f] in ('int1', 'int2', 'ext'): q, tipo = p, 'AVESSO '+ma[f]
            else: continue
            if q is None: continue
            # recua até à última parede: posição arredondada a 0,5 m
            c_ = (r['n'], tipo, *[round(v*2)/2 for v in (q.x, -q.y, q.z)]); g = R.setdefault(c_, [0, None]); g[0] += 1; g[1] = [[round(v, 2) for v in (e.x, -e.y, e.z)], [round(v, 2) for v in (q.x, -q.y, q.z)]]
O = sorted(([v[0], *k, *v[1]] for k, v in R.items()), key=lambda r: -r[0]); json.dump(O, open(sys.argv[-1], 'w')) if '--' in sys.argv and sys.argv[-1].endswith('.json') else None; print('grupos', len(O))
T = {}
for r in O: T[(r[1], r[2])] = T.get((r[1], r[2]), 0)+r[0]
for k, v in sorted(T.items(), key=lambda t: -t[1])[:40]: print('RES', v, *k)
for r in O[:45]: print('DET', r)
