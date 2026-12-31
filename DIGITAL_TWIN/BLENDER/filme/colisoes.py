"""Valida todas as trajetórias: em cada fotograma, distância mínima da câmara a qualquer superfície (26 raios) e travessia de superfícies entre fotogramas. Escreve REPORTS/validacao_camaras.json"""
import sys, os, itertools; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cena import *
sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); D = [Vector(d).normalized() for d in itertools.product((-1, 0, 1), repeat=3) if any(d)]; R = []; mau = 0
for p in G.P:
    mn = (9, 0, ''); tr = []; ant = None; vm = 0
    for f in range(0, p['n'], 2):
        a = W(*G.camara(p, f)[0]); portas(p, f); bpy.context.view_layer.update() if p['portas'] else None; dg = bpy.context.evaluated_depsgraph_get()
        for d in D:
            ok, h, _, _, o, _ = sc.ray_cast(dg, a, d, distance=1.2)
            if ok and (h-a).length < mn[0]: mn = ((h-a).length, f, o.name)
        if ant is not None and (a-ant).length > 1e-5:
            v = a-ant; vm = max(vm, v.length*G.FPS/2); ok, h, _, _, o, _ = sc.ray_cast(dg, ant, v.normalized(), distance=v.length)
            if ok: tr.append([f, o.name])
        ant = a
    bom = mn[0] >= .10 and not tr; mau += not bom; R.append(dict(plano=p['id'], nome=p['nome'], dist_min_m=round(mn[0], 3) if mn[0] < 9 else None, fotograma=mn[1], objeto=mn[2], travessias=tr[:6], vel_max_ms=round(vm, 2), ok=bom)); print('COL', R[-1], flush=True)
json.dump(R, open(os.path.join(DT, 'REPORTS', 'validacao_camaras.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1); print('MAUS', mau)
