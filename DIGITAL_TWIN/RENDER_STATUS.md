# Estado dos renders

## 2026-12-30 — Fotografias por divisão
Fotografias por divisão: 115/115 em 3840×2160. Retomar: `blender -b BLENDER/CASA_MASTER.blend --python BLENDER/fotos/fotos.py -- <pasta> 3840 2160 256`. Filme e fotos antigas (`RENDERS/fotos`) continuam na versão anterior da casa.

Gerado por `SCRIPTS/14_estado_render.py` em 26/12/2026 21:30, a contar os ficheiros no disco.

| Sequência | Prontas | Total | Estado |
|---|---|---|---|
| Pré-visualização 1280 × 720 | 4 029 | 4 836 | incompleta |
| Filme 1920 × 1080 | 4 836 | 4 836 | completa |
| Construção, modelo BIM | 1 680 | 1 680 | completa |
| Construção, casa pronta | 252 | 252 | completa |
| Imagens de arquitetura 4K | 29 | 29 | completa |

## Vídeos

Um vídeo só é criado quando a sequência está completa e só conta como válido depois de verificado com o FFprobe e descodificado do princípio ao fim.

| Ficheiro | Estado | Resolução | Imagens | Duração | Tamanho |
|---|---|---|---|---|---|
| CASA_WALKTHROUGH_1080P.mp4 | válido | 1920 × 1080 | 4 836 | 201,5 s | 451,9 MB |
| CASA_WALKTHROUGH_1080P_COM_SOM.mp4 | válido | 1920 × 1080 | 4 836 | 201,5 s | 458,4 MB |
| CASA_WALKTHROUGH_PREVIEW.mp4 | válido | 1280 × 720 | 4 836 | 201,5 s | 88,5 MB |
| CASA_CONSTRUCAO_4D.mp4 | válido | 1920 × 1080 | 1 896 | 79,0 s | 56,1 MB |
| CASA_CONSTRUCAO_4D_CLEAN.mp4 | válido | 1920 × 1080 | 1 896 | 79,0 s | 62,1 MB |

## Medições

Máquina: Ryzen 7 7800X3D, 31 GB de RAM, RTX 4080 SUPER (OptiX).

- Pré-visualização: 0,75 s por imagem.
- 4K, 64 amostras com limiar 0,03: 10,8 s por imagem no teste.
- 1080p com dois processos: cerca de 3,6 s por imagem.
- O filme em 4K foi dispensado a 26/12/2026; RENDER_WALKTHROUGH_4K.bat continua disponível.

## Retomar

`RESUME_RENDERING.bat` continua na primeira imagem em falta e monta os vídeos no fim.
