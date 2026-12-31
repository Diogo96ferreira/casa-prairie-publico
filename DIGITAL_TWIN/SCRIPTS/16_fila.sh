#!/bin/bash
# Fila final, um Blender de cada vez. Cada passo retoma onde parou; os vídeos só se montam com todas as imagens.
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export PYTHONUTF8=1; n() { ls "$1" 2>/dev/null | grep -cE "$2"; }
filme() { local N=$1 i; shift; for ((i=0; i<N; i++)); do PARTE=$i/$N "$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/filme/render.py -- "$@" > RENDERS/filme_$1_p$i.log 2>&1 & sleep 8; done; wait; }  # N processos em paralelo (cada um ~4 GB de RAM; não passar de 3)
T0=$(date +%s); until [ "$(n RENDERS/obra '^casa_[0-9]+\.png$')" -ge 252 ] && [ "$(n RENDERS/obra '^obra_[0-9]+\.png$')" -ge 1680 ]; do sleep 20; [ $(( $(date +%s) - T0 )) -gt 14400 ] && { echo "a construção não acabou em 4 h"; break; }; done; sleep 15
echo "== filme 1080p"; for k in 1 2 3; do filme ${P1080:-2} 1080 1920 1080 48 .04; [ "$(n RENDERS/filme/1080 '^[0-9]{5}[.]jpg$')" -ge 4836 ] && break; done
python BLENDER/filme/montar.py 1080d && python BLENDER/filme/montar.py som && python BLENDER/filme/montar.py previaf
echo "== vistas técnicas"; "$B" -b --factory-startup --python BLENDER/obra/tecnicas.py -- 3840 2160 96 > RENDERS/tecnicas.log 2>&1
echo "== fotografias 360 da visita"; rm -f BLENDER/visita/web/foto/*.jpg; "$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/visita/_src/fotos.py -- entrada sala cozinha passadico > RENDERS/visita360.log 2>&1; python -c "
from PIL import Image; import glob, os
for f in glob.glob('BLENDER/visita/web/foto/*.jpg'):
    i = Image.open(f); d = 'APPLICATION/public/visita/foto/'+os.path.basename(f); i.save(d, quality=90); i.resize((4096, 2048), 1).save(d[:-4]+'_m.jpg', quality=88); print(d)"; (cd APPLICATION && npm run build > /dev/null 2>&1)
echo "== pacotes com o filme 1080p"; python SCRIPTS/14_estado_render.py; python SCRIPTS/15_pacote.py completo construtores
echo "== imagens 4K"; "$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/filme/fotos.py -- fotos 3840 2160 192 > RENDERS/fotos.log 2>&1; python SCRIPTS/13_web.py
# o filme em 4K saiu da fila a pedido do dono de obra (26/12/2026). Para o fazer: RENDER_WALKTHROUGH_4K.bat
python SCRIPTS/14_estado_render.py; python SCRIPTS/15_pacote.py completo construtores
