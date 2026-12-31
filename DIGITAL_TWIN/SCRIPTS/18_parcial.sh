#!/bin/bash
# Filme 1080p, só os planos que não dependem de alterações por fechar. uso: SALTA=01,02 bash SCRIPTS/18_parcial.sh <processos>
cd "$(dirname "$0")/.."; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; export PYTHONUTF8=1 SALTA; N=${1:-2}
for ((i=0; i<N; i++)); do PARTE=$i/$N "$B" -b BLENDER/CASA_MASTER.blend --python BLENDER/filme/render.py -- 1080 1920 1080 48 .04 > RENDERS/filme_1080_p$i.log 2>&1 & sleep 8; done; wait
