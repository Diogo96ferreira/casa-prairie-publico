#!/bin/bash
# Só volta a exportar a geometria da visita (sem recalcular a luz): segundos em vez de minutos.
cd "$(dirname "$0")/../BLENDER/visita"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; P=../../APPLICATION/public/visita/modelos
"$B" -b cozido/cozer.blend --python _src/cozer.py -- geo > geo.log 2>&1; grep "cadeira\|Error\|malhas" geo.log | tail -14; grep -q "Error" geo.log && exit 1
(cd web/_build && node empacota.mjs >> ../../geo.log 2>&1) || { tail -5 geo.log; exit 1; }
cp web/modelos/*.glb web/modelos/{instancias,materiais}.json $P/ && python -c "import json; json.dump({'zonas': json.load(open('cozido/geo.json', encoding='utf8'))['zonas']}, open('$P/zonas.json', 'w'))" && echo GEOMETRIA ATUALIZADA
