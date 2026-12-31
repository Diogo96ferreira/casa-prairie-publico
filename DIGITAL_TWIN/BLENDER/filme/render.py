"""Render retomável do filme, fotograma a fotograma, em Cycles/OptiX.
blender -b BLENDER/CASA_MASTER.blend --python BLENDER/filme/render.py -- <pasta> <largura> <altura> <amostras> <limiar> [passo] [segundos máx.]
Salta fotogramas já válidos; grava para .tmp e só depois muda o nome, por isso uma interrupção nunca deixa um fotograma meio escrito."""
import sys, os, time, glob; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cena import *
A = sys.argv[sys.argv.index('--')+1:]; pasta, w, h, s, lim = A[0], int(A[1]), int(A[2]), int(A[3]), float(A[4]); passo = int(A[5]) if len(A) > 5 else 1; maxs = float(A[6]) if len(A) > 6 else 1e12
OUT = os.path.join(DT, 'RENDERS', 'filme', pasta); os.makedirs(OUT, exist_ok=True); sc = motor(w, h, s, lim, w < 2000); sc.cycles.seed = 0; o = camara(); sc.camera = o; r = sc.render; r.image_settings.file_format = 'JPEG' if w < 2000 else 'PNG'; r.image_settings.quality = 98 if w >= 1900 else 94; ext = '.jpg' if w < 2000 else '.png'
r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_overwrite = True; r.use_file_extension = False
def bom(fn):
    try:
        b = open(fn, 'rb'); b.seek(0, 2); n = b.tell(); b.seek(max(0, n-16)); f = b.read(); return n > 5000 and (b'IEND' in f or f.endswith(b'\xff\xd9'))
    except OSError: return False
# PARTE=k/N: N processos em paralelo; cada um começa num ponto diferente do filme e, quando acaba, ajuda os outros. Um ficheiro .v reserva o fotograma.
K, N = map(int, os.environ.get('PARTE', '0/1').split('/')); t0 = time.time(); base = 0; feitos = tot = 0; ult = None; T = []; PL = []
def reserva(v):
    try:
        if os.path.exists(v) and time.time()-os.path.getmtime(v) > 240: os.remove(v)
        os.close(os.open(v, os.O_CREAT | os.O_EXCL)); return True
    except OSError: return False
for p in G.P: PL.append((base, p)); base += p['n']
ini = next(i for i, (q, p) in enumerate(PL) if q+p['n'] > G.TOTAL*K/N); PL = PL[ini:]+PL[:ini]
for volta in range(2):
    for base, p in PL:
        if p['id'] in os.environ.get('SALTA', '').split(','): continue  # planos à espera de uma alteração à cena
        falta = [f for f in range(0, p['n'], passo) if not bom(os.path.join(OUT, f"{base+f:05d}{ext}"))]; ev = None
        for f in falta:
            if time.time()-t0 > maxs: break
            fn = os.path.join(OUT, f"{base+f:05d}{ext}"); v = fn+'.v'
            if bom(fn) or not reserva(v): continue
            if ev is None:
                if p['luz'] != ult: ceu(p['luz']); ult = p['luz']
                olha(p); ev = anima(o, p)
            t1 = time.time(); sc.frame_set(f+1); sc.view_settings.exposure = ev[f+1]; sc.cycles.seed = base+f; tmp = f'{fn}.{K}.tmp'; r.filepath = tmp; bpy.ops.render.render(write_still=True)
            os.replace(tmp, fn); os.remove(v); T.append(time.time()-t1); m = sum(T[-40:])/len(T[-40:]); json.dump(dict(pasta=pasta, w=w, h=h, amostras=s, feitos=len(glob.glob(os.path.join(OUT, '[0-9]*'+ext))), plano=p['id'], seg_fotograma=round(m, 2), processos=N, quando=time.strftime('%Y-%m-%d %H:%M:%S')), open(os.path.join(OUT, 'estado.json' if K == 0 else f'estado{K}.json'), 'w')); print('FOTO', p['id'], base+f, round(T[-1], 2), 'media', round(m, 2), flush=True)
tot = len(range(0, G.TOTAL)); feitos = sum(bom(os.path.join(OUT, f'{i:05d}{ext}')) for i in range(G.TOTAL))
print('FIM', feitos, 'de', tot, 'em', round(time.time()-t0), 's')
