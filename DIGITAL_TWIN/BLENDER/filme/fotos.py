"""Imagens finais em 4K e comparações com as referências.
blender -b BLENDER/CASA_MASTER.blend --python BLENDER/filme/fotos.py -- <fotos|refs> <w> <h> <amostras> [filtro]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cena import *
A = sys.argv[sys.argv.index('--')+1:]; modo, w, h, s = A[0], int(A[1]), int(A[2]), int(A[3]); filtro = A[4].split(',') if len(A) > 4 else None; X = {p['id']: p for p in G.P}
F = lambda n, pl, k: dict(n=n, pl=pl, k=k)
C = lambda n, luz, de, para, l, ev, wb=5900, **q: dict(n=n, luz=luz, de=de, para=para, l=l, ev=ev, wb=wb, **q)
FOTOS = [F('01_Fachada_sul_e_piscina', '02', .02), F('02_Vista_aerea', '01', .97), F('03_Fachada_norte_e_patio', '04', .1), C('04_Fachada_nascente', 'manha', (31, 6.5, 1.6), (15, 3.6, 2.6), 32, None), C('05_Fachada_poente', 'tarde', (-17, 13, 6.6), (1.5, 2.2, 2.3), 30, -.1, 5600), F('06_Porta_de_entrada', '04', .97), F('07_Sala', '07', .15), F('08_Sala_e_passadico', '08', .02), F('09_Lareira', '05', .985), F('10_Jantar', '09', .1), F('11_Cozinha', '10', .1), F('12_Escritorio', '11', .1), F('13_Escada', '12', .5), F('14_Passadico', '12', .98), F('15_Suite_principal', '14', .4), F('16_Casa_de_banho_da_suite', '15', .4), F('17_Closet', '16', .4), F('18_Quarto_2', '17', .4), F('19_Quarto_3', '18', .4), F('20_Casa_de_banho_do_piso_1', '19', .4), F('21_Terraco', '23', .4), F('22_Espaco_dos_caes', '24', .5), F('23_Horta_e_estufa', '25', .5), F('24_Hora_dourada', '26', .5), F('25_Hora_azul', '28', .5), F('26_Entrada_a_noite', '29', .5)]
REFS = [C('ref_entrada_obrigatoria', 'tarde', (8.8, -4.2, 1.62), (8.8, 3.4, 1.93), 28.3, 1.75, 4400, perto=2.17, abre=1), C('ref_exterior', 'dourada', (8.6, 23.6, 1.0), (8.6, 8.5, 1.9), 24, None), C('ref_cozinha', 'tarde', (2.05, 3.95, 1.65), (.2, -1.0, 1.0), 18, .35, 4400), C('ref_sala_lareira', 'tarde', (6.1, 6.3, 1.6), (11.6, 5.2, 1.7), 20, .35, 4400)]
OUT = os.path.join(DT, 'RENDERS', 'fotos' if modo == 'fotos' and w >= 3840 else 'teste'); os.makedirs(OUT, exist_ok=True); sc = motor(w, h, s, .012 if w >= 3840 else .04, False); o = camara(); sc.camera = o; r = sc.render; r.use_motion_blur = False; r.use_file_extension = False; ult = None; sc.cycles.seed = 7
ORD = ['manha', 'tarde', 'dourada', 'azul', 'noite']; L = [q for q in (FOTOS if modo == 'fotos' else REFS) if not filtro or any(f in q['n'] for f in filtro)]; L.sort(key=lambda q: ORD.index(q.get('luz') or X[q['pl']]['luz']))
for q in L:
    fn = os.path.join(OUT, q['n']+'.png')
    if w >= 3840 and os.path.exists(fn) and os.path.getsize(fn) > 1e6: continue
    luz = q.get('luz') or X[q['pl']]['luz']
    if luz != ult: ceu(luz); ult = luz
    o.data.clip_start = q.get('perto', .06)
    if 'pl' in q: p = X[q['pl']]; f = int(p['n']*q['k']); olha(p); ev, d = poe(o, p, f); portas(p, f)
    else:
        ex = next(p for p in G.P if p['luz'] == luz and p['wb'] > 5000) if q['ev'] is None else None; p = dict(ex or X['07']); ev = q['ev'] if ex is None else G.camara(ex, ex['n']//2)[3]; olha(p); a, b = Vector(q['de']), Vector(q['para']); hh = math.hypot(b.x-a.x, b.y-a.y); o.location = W(*a); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (W(b.x, b.y, a.z)-o.location).to_track_quat('-Z', 'Y'); o.data.lens = q['l']; o.data.shift_y = (b.z-a.z)/hh*q['l']/36; d = (b-a).length; portas(dict(p, portas={}), 0)
        for k in O:
            if q.get('abre') and k.name.lower().startswith('porta') and 'entrada' in k.name.lower(): k.hide_render = True
    o.data.dof.use_dof = bool('pl' in q and p['foco'] is not None)
    if o.data.dof.use_dof: o.data.dof.focus_distance = d if p['foco'] == 0 else p['foco']; o.data.dof.aperture_fstop = max(p['f'], 4)
    sc.view_settings.exposure = ev; r.filepath = fn+'.tmp'; bpy.ops.render.render(write_still=True); os.replace(fn+'.tmp', fn); print('FOTO', q['n'], flush=True)
print('FIM')
