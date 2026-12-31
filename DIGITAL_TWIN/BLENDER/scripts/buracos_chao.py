"""Procura fendas no chão do lote (sem superfície por baixo ou com queda para o vazio): blender -b CASA.blend --python buracos_chao.py"""
import bpy, os, sys, collections
from mathutils import Vector as V
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../_src')); import lote as LT
s = bpy.context.scene; d = bpy.context.evaluated_depsgraph_get(); (x0, y0), _, (x1, y1), _ = LT.LOT; F = []
for o in s.objects:
    if o.get('inst'): o.hide_viewport = True
d = bpy.context.evaluated_depsgraph_get(); st = .05; q = [(x0+.03+i*st, y0+.03+j*st) for i in range(int((x1-x0)/st)) for j in range(int((y1-y0)/st))]
for x, y in q:
    g = LT.ground(x, y); h = s.ray_cast(d, V((x, -y, 9)), V((0, 0, -1)), distance=30)
    if not h[0] or h[1].z < g-1.0: F.append((x, y))
C = {}
for x, y in F: C.setdefault((round(x), round(y)), []).append((x, y))
print('FENDAS', len(F)); [print('F', k, len(v), 'x %.2f..%.2f y %.2f..%.2f' % (min(a for a, _ in v), max(a for a, _ in v), min(b for _, b in v), max(b for _, b in v))) for k, v in sorted(C.items())[:60]]
