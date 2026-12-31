"""Procura superfícies sobrepostas que se veem de dentro (duas faces no mesmo plano a menos de 1,5 mm: cintilam na visita) e peças cortadas por paredes.
blender -b BLENDER/visita/cozido/cozer.blend --python sobrepostas.py"""
import bpy, json, math, random, os
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
random.seed(5); H = os.path.dirname(os.path.abspath(__file__)); K = json.load(open(H+'/../visita/_src/casa.json', encoding='utf8')); vs, fs, ma, pi = [], [], [], []
PID = json.load(open(H+'/../visita/cozido/pid.json', encoding='utf8')); print('PID', type(PID).__name__, len(PID), str(PID[:2] if isinstance(PID, list) else list(PID.items())[:2])[:160])
for o in bpy.data.objects:
    if o.type != 'MESH' or not o.name.startswith('COZ '): continue
    me = o.data; n = len(vs); vs += [o.matrix_world@v.co for v in me.vertices]; nm = [s.material.name.split('.')[0] if s.material else '?' for s in o.material_slots] or ['?']; at = me.attributes.get('pid')
    for p in me.polygons: fs.append([n+i for i in p.vertices]); ma.append(nm[p.material_index]); pi.append(at.data[p.index].value if at else -1)
B = BVHTree.FromPolygons(vs, fs); nome = lambda f: (str(PID[pi[f]]) if isinstance(PID, list) and 0 <= pi[f] < len(PID) else str(PID.get(str(pi[f]), pi[f])) if isinstance(PID, dict) else '?')[:46]+'/'+ma[f]; R = {}
for r, z in [(r, 0) for r in K['gf'] if r['t'] not in 'xo']+[(r, 3) for r in K['ff'] if r['t'] not in 'xo']+[(dict(n='passadico', r=[5.8, 1.7, 12.4, 3.2]), 3)]:
    x0, y0, x1, y1 = r['r']
    for i in range(5):
        e = V((random.uniform(x0+.4, x1-.4), -random.uniform(y0+.4, y1-.4), z+1.6))
        for k in range(7000):
            t = (k+.5)/7000; a = math.pi*(1+5**.5)*k; c = 1-2*t; s = (1-c*c)**.5; d = V((s*math.cos(a), s*math.sin(a), c)); p, n, f, L = B.ray_cast(e, d)
            if p is None or L > 9 or n.dot(d) >= 0: continue
            q = p-n*.0002; p2, n2, f2, L2 = B.ray_cast(q, -n, .0016)
            if p2 is None or n2.dot(n) < .98 or (pi[f] == pi[f2] and ma[f] == ma[f2]): continue
            c_ = (r['n'], *sorted((nome(f), nome(f2)))); g = R.setdefault(c_, [0, [9e9]*3, [-9e9]*3, 0]); g[0] += 1; w = (p.x, -p.y, p.z); g[1] = [min(a, b) for a, b in zip(g[1], w)]; g[2] = [max(a, b) for a, b in zip(g[2], w)]; g[3] = round((p-p2).length*1000, 2)
for k, v in sorted(R.items(), key=lambda t: -t[1][0])[:70]: print('SB', v[0], *k, [round(x, 2) for x in v[1]], [round(x, 2) for x in v[2]], v[3], 'mm')
print('SBT', len(R))
