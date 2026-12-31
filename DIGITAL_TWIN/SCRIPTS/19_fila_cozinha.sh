#!/bin/bash
# Refaz filme, construção e imagens depois de uma alteração à casa. Cada passo retoma onde parou. Não gera os ZIP (15_pacote.py), que só saem depois dos testes.
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export PYTHONUTF8=1; n() { ls "$1" 2>/dev/null | grep -cE "$2"; }
for k in 1 2 3; do for i in 0 1; do PARTE=$i/2 "$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/filme/render.py -- 1080 1920 1080 48 .04 > RENDERS/filme_1080_p$i.log 2>&1 & sleep 8; done; wait; [ "$(n RENDERS/filme/1080 '^[0-9]{5}[.]jpg$')" -ge 4836 ] && break; done
( python BLENDER/filme/montar.py 1080d && python BLENDER/filme/montar.py som && python BLENDER/filme/montar.py previaf; echo "filme montado $?" ) &
"$B" -b --factory-startup --python BLENDER/obra/obra.py -- obra 1920 1080 32 > RENDERS/obra_obra.log 2>&1 &
"$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/obra/obra.py -- casa 1920 1080 48 > RENDERS/obra_casa.log 2>&1; "$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/filme/fotos.py -- fotos 3840 2160 192 > RENDERS/fotos.log 2>&1; wait
python BLENDER/filme/montar.py obra; echo "construção montada $?"
"$B" -b --factory-startup --python BLENDER/obra/tecnicas.py -- 3840 2160 96 > RENDERS/tecnicas.log 2>&1
rm -f BLENDER/visita/web/foto/*.jpg; "$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/visita/_src/fotos.py -- entrada sala cozinha passadico > RENDERS/visita360.log 2>&1; python -c "
from PIL import Image; import glob, os
for f in glob.glob('BLENDER/visita/web/foto/*.jpg'):
    i = Image.open(f); d = 'APPLICATION/public/visita/foto/'+os.path.basename(f); i.save(d, quality=90); i.resize((4096, 2048), 1).save(d[:-4]+'_m.jpg', quality=88); print(d)"
python SCRIPTS/13_web.py; python SCRIPTS/14_estado_render.py; echo "FILA ACABADA"
