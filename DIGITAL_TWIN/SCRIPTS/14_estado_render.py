"""Escreve RENDER_STATUS.md a partir do que existe no disco."""
import json, sys, datetime
from pathlib import Path
R = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R/'BLENDER/filme')); import guiao as G
c = lambda p, g: len(list((R/p).glob(g))) if (R/p).exists() else 0
v = json.loads((R/'REPORTS/validacao_videos.json').read_text(encoding='utf8')) if (R/'REPORTS/validacao_videos.json').exists() else {}
N = lambda x: f'{x:,}'.replace(',', ' ')
S = [('Pré-visualização 1280 × 720', c('RENDERS/filme/previa', '*.jpg'), G.TOTAL), ('Filme 1920 × 1080', c('RENDERS/filme/1080', '*.jpg'), G.TOTAL), ('Construção, modelo BIM', c('RENDERS/obra', 'obra_*.png'), 1680), ('Construção, casa pronta', c('RENDERS/obra', 'casa_*.png'), 252), ('Imagens de arquitetura 4K', c('RENDERS/fotos', '*.png'), 29)]
t = f'# Estado dos renders\n\nGerado por `SCRIPTS/14_estado_render.py` em {datetime.datetime.now():%d/%m/%Y %H:%M}, a contar os ficheiros no disco.\n\n| Sequência | Prontas | Total | Estado |\n|---|---|---|---|\n'
t += ''.join(f'| {n} | {N(a)} | {N(b)} | {"completa" if a >= b else "por começar" if not a else "incompleta"} |\n' for n, a, b in S)
t += '\n## Vídeos\n\nUm vídeo só é criado quando a sequência está completa e só conta como válido depois de verificado com o FFprobe e descodificado do princípio ao fim.\n\n| Ficheiro | Estado | Resolução | Imagens | Duração | Tamanho |\n|---|---|---|---|---|---|\n'
for n in ('CASA_WALKTHROUGH_1080P.mp4', 'CASA_WALKTHROUGH_1080P_COM_SOM.mp4', 'CASA_WALKTHROUGH_PREVIEW.mp4', 'CASA_CONSTRUCAO_4D.mp4', 'CASA_CONSTRUCAO_4D_CLEAN.mp4'):
    d = v.get(n) if (R/'VIDEOS'/n).exists() else None
    t += f'| {n} | {"válido" if d and d["ok"] else "com erros" if d else "por fazer"} | '+(f'{d["largura"]} × {d["altura"]} | {N(d["fotogramas"])} | {d["duracao"]:.1f} s | {d["MB"]} MB |'.replace('.', ',') if d else '– | – | – | – |')+'\n'
t += '\n## Medições\n\nMáquina: Ryzen 7 7800X3D, 31 GB de RAM, RTX 4080 SUPER (OptiX).\n\n- Pré-visualização: 0,75 s por imagem.\n- 4K, 64 amostras com limiar 0,03: 10,8 s por imagem no teste.\n- 1080p com dois processos: cerca de 3,6 s por imagem.\n- O filme em 4K foi dispensado a 26/12/2026; RENDER_WALKTHROUGH_4K.bat continua disponível.\n\n## Retomar\n\n`RESUME_RENDERING.bat` continua na primeira imagem em falta e monta os vídeos no fim.\n'
(R/'RENDER_STATUS.md').write_text(t, encoding='utf8'); print(*S, sep='\n')
