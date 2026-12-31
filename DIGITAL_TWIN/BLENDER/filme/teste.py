"""Fotogramas de teste (início, meio e fim de cada plano) e colisões. blender -b CASA_MASTER.blend --python teste.py -- [w h amostras] [planos...]"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cena import *
A = sys.argv[sys.argv.index('--')+1:]; w, h, s = map(int, A[:3]); Q = A[3:]; OUT = os.path.join(DT, 'RENDERS', 'teste'); os.makedirs(OUT, exist_ok=True); sc = motor(w, h, s, .04, True); o = camara(); sc.camera = o; ult = None; m = os.environ.get('MOMENTOS', '0,.5,1')
for p in sorted(G.P, key=lambda p: p['luz']):
    if Q and p['id'] not in Q: continue
    if p['luz'] != ult: ceu(p['luz']); ult = p['luz']
    olha(p); o.data.dof.use_dof = False
    for t in map(float, m.split(',')):
        f = round(t*(p['n']-1)); ev, d = poe(o, p, f); portas(p, f); sc.view_settings.exposure = ev; sc.render.filepath = os.path.join(OUT, f"{p['id']}_{int(t*100):03d}.png"); t0 = time.time(); bpy.ops.render.render(write_still=True); print('TESTE', p['id'], t, round(time.time()-t0, 2), flush=True)
