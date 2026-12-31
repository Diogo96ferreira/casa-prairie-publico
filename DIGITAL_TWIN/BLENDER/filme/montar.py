"""Montagem com FFmpeg. uso: python montar.py <previa|4k|1080|obra|som>. Recusa montar se faltar um só fotograma."""
import sys, os, json, subprocess, datetime; sys.dont_write_bytecode = True; A = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, A); import guiao as G; DT = os.path.dirname(os.path.dirname(A)); V = os.path.join(DT, 'VIDEOS'); os.makedirs(V, exist_ok=True); q = sys.argv[1]
def fim(fn):
    with open(fn, 'rb') as b: b.seek(0, 2); n = b.tell(); b.seek(max(0, n-16)); f = b.read()
    return n > 5000 and (b'IEND' in f or f.endswith(b'\xff\xd9'))
def verifica(L):
    m = [f for f in L if not os.path.exists(f) or not fim(f)]
    if m: print(f'INCOMPLETO: faltam ou estão danificados {len(m)} de {len(L)} fotogramas, o primeiro é {os.path.basename(m[0])}. O vídeo não foi criado.'); sys.exit(2)
def prova(fn, w, h, n):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v', '-show_entries', 'stream=width,height,avg_frame_rate,nb_read_frames,codec_name:format=duration,size', '-of', 'json', fn], capture_output=True, text=True, check=True).stdout); s = j['streams'][0]; ok = (s['width'], s['height'], int(s['nb_read_frames']), s['avg_frame_rate']) == (w, h, n, '24/1'); e = subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-f', 'null', '-'], capture_output=True, text=True).stderr.strip()
    R = os.path.join(DT, 'REPORTS', 'validacao_videos.json'); d = json.load(open(R, encoding='utf8')) if os.path.exists(R) else {}; d[os.path.basename(fn)] = dict(ok=ok and not e, largura=s['width'], altura=s['height'], fotogramas=int(s['nb_read_frames']), fps=24, duracao=float(j['format']['duration']), MB=round(int(j['format']['size'])/1e6, 1), codec=s['codec_name'], erros=e, quando=datetime.datetime.now().isoformat(timespec='seconds')); json.dump(d, open(R, 'w', encoding='utf8'), ensure_ascii=False, indent=1); print(d[os.path.basename(fn)]); sys.exit(0 if ok and not e else 1)
COR = ['-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart']; ff = lambda *a: subprocess.run(['ffmpeg', '-y', '-v', 'error', *a], check=True); FADE = f'fade=t=in:st=0:d=0.8,fade=t=out:st={G.TOTAL/24-2.5}:d=2.5'; M = 'scale=out_color_matrix=bt709:out_range=tv'
if q in ('previa', '4k'):
    p, x, w, h, nome = ('previa', 'jpg', 1280, 720, 'CASA_WALKTHROUGH_PREVIEW.mp4') if q == 'previa' else ('4k', 'png', 3840, 2160, 'CASA_WALKTHROUGH_4K.mp4'); D = os.path.join(DT, 'RENDERS', 'filme', p); verifica([os.path.join(D, f'{i:05d}.{x}') for i in range(G.TOTAL)]); o = os.path.join(V, nome); ff('-framerate', '24', '-i', os.path.join(D, f'%05d.{x}'), '-vf', FADE+','+M, '-c:v', 'libx264', '-preset', 'slow', '-crf', '17' if q == '4k' else '19', *COR, o); prova(o, w, h, G.TOTAL)
elif q == '1080d':  # 1080p calculado à parte, antes do 4K (RENDERS/filme/1080)
    D = os.path.join(DT, 'RENDERS', 'filme', '1080'); verifica([os.path.join(D, f'{i:05d}.jpg') for i in range(G.TOTAL)]); o = os.path.join(V, 'CASA_WALKTHROUGH_1080P.mp4')
    ff('-framerate', '24', '-i', os.path.join(D, '%05d.jpg'), '-vf', FADE+','+M, '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', *COR, o); prova(o, 1920, 1080, G.TOTAL)
elif q == 'previaf':  # pré-visualização tirada do filme 1080p, para as versões serem iguais
    a = os.path.join(V, 'CASA_WALKTHROUGH_1080P.mp4')
    if not os.path.exists(a): print('INCOMPLETO: o filme 1080p ainda não existe.'); sys.exit(2)
    o = os.path.join(V, 'CASA_WALKTHROUGH_PREVIEW.mp4'); ff('-i', a, '-vf', 'scale=1280:720:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', *COR, o); prova(o, 1280, 720, G.TOTAL)
elif q == '1080':
    a = os.path.join(V, 'CASA_WALKTHROUGH_4K.mp4')
    if not os.path.exists(a): print('INCOMPLETO: a versão 1080p faz-se a partir do filme 4K, que ainda não existe.'); sys.exit(2)
    o = os.path.join(V, 'CASA_WALKTHROUGH_1080P.mp4'); ff('-i', a, '-vf', 'scale=1920:1080:flags=lanczos', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', *COR, o); prova(o, 1920, 1080, G.TOTAL)
elif q == 'som':
    a, m = os.path.join(V, 'CASA_WALKTHROUGH_1080P.mp4'), os.path.join(V, 'som', 'mistura.wav')
    if not os.path.exists(a) or not os.path.exists(m): print('INCOMPLETO: falta o filme 1080p ou a banda sonora (som.py).'); sys.exit(2)
    o = os.path.join(V, 'CASA_WALKTHROUGH_1080P_COM_SOM.mp4'); ff('-i', a, '-i', m, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', o); prova(o, 1920, 1080, G.TOTAL)
elif q == 'obra':
    from PIL import Image, ImageDraw, ImageFont; T = json.load(open(os.path.join(DT, 'PROJECT_DATABASE/saida/timelapse.json'), encoding='utf8')); N, C, S = T['N'], 252, 36; TOT = N+C-S; D = os.path.join(DT, 'RENDERS', 'obra'); a = lambda i: os.path.join(D, f'obra_{i:05d}.png'); b = lambda i: os.path.join(D, f'casa_{i:05d}.png'); verifica([a(i) for i in range(N)]+[b(i) for i in range(N-S, TOT)])
    ft = lambda t, bold=False: ImageFont.truetype('C:/Windows/Fonts/'+('seguisb.ttf' if bold else 'segoeui.ttf'), t); F1, F2, F3 = ft(40, True), ft(25), ft(19); eur = lambda v: f'{v:,.0f}'.replace(',', ' ')+' €'; nomes = ['CASA_CONSTRUCAO_4D.mp4', 'CASA_CONSTRUCAO_4D_CLEAN.mp4']; P = [subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', '24', '-i', '-', '-vf', f'fade=t=in:st=0:d=0.6,fade=t=out:st={TOT/24-1.5}:d=1.5,'+M, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', *COR, os.path.join(V, n)], stdin=subprocess.PIPE) for n in nomes]; vel = Image.new('L', (1, 330)); vel.putdata([int(205*(i/329)**1.4) for i in range(330)]); vel = vel.resize((1920, 330)); escuro = Image.new('RGB', (1920, 330), (14, 12, 10))
    for i in range(TOT):
        m = Image.open(a(i)).convert('RGB') if i < N-S else Image.open(b(i)).convert('RGB') if i >= N else Image.blend(Image.open(a(i)).convert('RGB'), Image.open(b(i)).convert('RGB'), (lambda t: t*t*(3-2*t))((i-N+S)/S)); P[1].stdin.write(m.tobytes()); Q = T['Q'][min(i, N-1)]; m.paste(escuro, (0, 750), vel); d = ImageDraw.Draw(m); pc = Q['g']/T['total']; fase = ' · '.join(Q['f']) if Q['f'] else ('Casa concluída' if pc > .99 else ''); 
        while fase and d.textlength(fase, F1) > 1720: fase = fase.split(' · ')[0] if ' · ' in fase else fase[:-2]
        d.text((96, 880), fase, 'white', F1); d.text((96, 936), f"Semana {Q['s']} · {Q['d'][8:]}/{Q['d'][5:7]}/{Q['d'][:4]}", (232, 226, 216), F2); d.text((1824, 936), f"{pc*100:.0f} % · gasto {eur(Q['g'])} · por gastar {eur(T['total']-Q['g'])}", (232, 226, 216), F2, anchor='ra'); d.rectangle((96, 985, 1824, 988), (110, 104, 96)); d.rectangle((96, 985, 96+int(1728*pc), 988), (224, 128, 96)); d.text((96, 1004), 'Plano e custos preliminares, sem IVA. Início assumido em 01/03/2027. Inclui a fase 2, opcional. Preços de referência do projetista.', (190, 183, 172), F3); P[0].stdin.write(m.tobytes())
    for p in P: p.stdin.close(); p.wait()
    import multiprocessing; R = [subprocess.run([sys.executable, '-c', f"import sys;sys.argv=['x','nada'];sys.path.insert(0,r'{A}');import montar;montar.prova(r'{os.path.join(V, n)}',1920,1080,{TOT})"]).returncode for n in nomes]; sys.exit(max(R))
