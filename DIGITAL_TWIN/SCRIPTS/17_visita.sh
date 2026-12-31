#!/bin/bash
# Volta a cozer a luz da visita virtual depois de uma alteração à cena (correcoes.py). Trabalha em BLENDER/visita; os originais de preview3d não são tocados.
cd "$(dirname "$0")/../BLENDER/visita"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; V=../../APPLICATION/public/visita; L="$PWD/coze.log"; : > "$L"; f() { echo "FALHOU $1"; tail -5 "$L"; exit 1; }
# RETOMA=1: aproveita a cena preparada e os mapas já feitos depois dela
if [ -z "$RETOMA" ]; then
cp ../../../preview3d/_src/casa.json _src/casa.json || f "lista de divisões"  # as zonas da visita seguem sempre a planta em vigor
"$B" -b ../../../preview3d/casa_prairie_v2.blend --python ../scripts/so_correcoes.py --python _src/cozer.py -- prepara >> "$L" 2>&1; [ -s cozido/cozer.blend ] || f prepara
python -X utf8 - <<'P' || f materiais
import json; M = json.load(open('cozido/materiais.json', encoding='utf8')); S = json.load(open('../scripts/separa.json', encoding='utf8'))
import os; H = '../../../preview3d/_src'; s = open(H + '/materiais_json.py', encoding='utf8').read(); g = {'__file__': os.path.abspath(H + '/materiais_json.py')}; exec(s[:s.rindex('json.dump(R')], g)
for n, d in g['R'].items(): M.setdefault(n, d)  # materiais novos na fonte
for n, (de, _) in S.items(): M[n] = {**M[de], 'base': de}
json.dump(M, open('cozido/materiais.json', 'w', encoding='utf8'), indent=0)
P
fi
for c in int1 int2 "mob ext lote" "vert passa"; do
  falta=; for k in $c; do [ cozido/luz_$k.npy -nt cozido/cozer.blend ] || falta="$falta $k"; done; [ -n "$RETOMA" ] && [ -z "$falta" ] && continue
  SPP=$(case "$c" in int1) echo 1024;; int2) echo 512;; *) echo 384;; esac) "$B" -b cozido/cozer.blend --python _src/cozer.py -- coze $c >> "$L" 2>&1; done; for c in int1 int2 mob ext lote vert passa; do [ cozido/luz_$c.npy -nt cozido/cozer.blend ] || f "coze $c"; done
"$B" -b cozido/cozer.blend --python _src/cozer.py -- pano >> "$L" 2>&1; [ -s cozido/pano_ceu.npy ] || f pano
"$B" -b cozido/cozer.blend --python _src/cozer.py -- geo >> "$L" 2>&1; [ -s cozido/geo.json ] || f geo
python -X utf8 ../scripts/coplanares.py corrige >> "$L" 2>&1 || f coplanares
export PYTHONDONTWRITEBYTECODE=1; (cd _src && (python -X utf8 alisa.py int1 int2 mob ext) && for c in int1 int2 mob ext; do [ ../cozido/luz_$c.antes.npy -nt ../cozido/geo.json ] || exit 1; done && python -X utf8 luzes_ktx.py int1 int2 mob ext lote && python -X utf8 panos_web.py) >> "$L" 2>&1 || f hdr
cd web/_build; python - <<'P'
import json
T = [dict(**{'in': f'../../cozido/{n}_p.hdr'}, out=f'../luz_m/{n}.ktx2', tipo='hdr') for n in ('int1','int2','mob','ext','lote')]+[dict(**{'in': f'../../cozido/{n}_{i}{j}.hdr'}, out=f'../luz/{n}_{i}{j}.ktx2', tipo='hdr') for n in ('int1','int2','mob','ext','lote') for i in range(4) for j in range(4)]
for k in range(10): json.dump(T[k::10], open(f'l_{k}.json','w'))
json.dump([dict(**{'in': '../../cozido/ceu.hdr'}, out='../pano/ceu.ktx2', tipo='hdr')], open('l_ceu.json','w'))
P
rm -f ../luz/*.ktx2 ../luz_m/*.ktx2 ../pano/ceu.ktx2; for n in 0 1 2 3 4 5 6 7 8 9 ceu; do node tex.mjs l_$n.json >> "$L" 2>&1 & done; wait; node empacota.mjs >> "$L" 2>&1 || f empacota
cd ../..; for n in int1 int2 mob ext lote; do [ $(ls web/luz/${n}_??.ktx2 | wc -l) = 16 ] && [ -s web/luz_m/$n.ktx2 ] || f "ktx $n"; done
python -c "import json; json.dump({'zonas': json.load(open('cozido/geo.json', encoding='utf8'))['zonas']}, open('../../APPLICATION/public/visita/modelos/zonas.json', 'w'))" || f zonas  # as divisões têm de bater certo com as sondas de pano/sol.json
[ -s web/modelos/estrutura.glb ] && rm -f ../../APPLICATION/public/visita/luz/*.ktx2 && cp web/luz/*.ktx2 ../../APPLICATION/public/visita/luz/ && cp web/luz_m/*.ktx2 ../../APPLICATION/public/visita/luz_m/ && cp web/pano/* ../../APPLICATION/public/visita/pano/ && cp web/modelos/*.glb web/modelos/{instancias,materiais}.json ../../APPLICATION/public/visita/modelos/ && echo "VISITA ATUALIZADA"
