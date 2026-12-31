"""Documentos em tabela gerados a partir dos dados: materiais, licenças e guião do filme."""
import json, sqlite3, sys, os
from pathlib import Path
R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R/'BLENDER/filme'))
J = lambda p: json.loads((R/p).read_text(encoding='utf8'))
n = lambda v, d=2: f'{v:,.{d}f}'.replace(',', ' ').replace('.', ',')
G = 'Gerado por `SCRIPTS/11_documentos.py`; não editar à mão.\n\n'

mat, ac = J('PROJECT_DATABASE/materiais.json'), J('APPLICATION/public/dados/acabamentos.json')
db = sqlite3.connect(R/'PROJECT_DATABASE/prairie.sqlite')
cols = [c[1] for c in db.execute('pragma table_info(elemento)')]
cm = next(c for c in cols if c.lower().startswith('mat'))
q = {r[0]: r[1] for r in db.execute(f'select {cm}, count(*) from elemento group by 1')}
t = '# Mapa de materiais\n\n' + G + '## Materiais do modelo BIM\n\n| Código | Material | Elementos |\n|---|---|---|\n'
t += ''.join(f'| {k} | {v["n"]} | {q.get(k, 0)} |\n' for k, v in mat.items())
t += '\n## Acabamentos e alternativas\n\nA primeira opção de cada grupo é a do projeto. As outras são **propostas** desta plataforma; os preços na aplicação são estimativas.\n\n| Zona | Acabamento | Artigo do orçamento | Projeto | Alternativas |\n|---|---|---|---|---|\n'
t += ''.join(f'| {g["grupo"]} | {g["nome"]} | {g.get("art") or "sem artigo próprio"} | {g["ops"][0]["nome"]} | {"; ".join(o["nome"] for o in g["ops"][1:])} |\n' for g in ac['grupos'])
(R/'MATERIAL_SCHEDULE.md').write_text(t, encoding='utf8')

o = json.loads((R.parent/'preview3d/ativos/ORIGEM.json').read_text(encoding='utf8'))
for i in sorted((R/'TEXTURES/acabamentos/_origem').glob('*/info.json')): v = json.loads(i.read_text(encoding='utf8')); o[i.parent.name] = {'tipo': 'tex', 'licenca': 'CC0', 'autores': v.get('autores', []), 'url': v['url']}  # acabamentos do configurador
T = {'tex': 'Textura', 'mod': 'Modelo 3D', 'hdr': 'Céu HDRI'}
t = '# Licenças dos recursos\n\n' + G + 'Todos os recursos de terceiros têm licença CC0 (domínio público, sem obrigação de atribuição). Nenhum foi comprado. O mobiliário que não está na lista foi modelado de raiz no ficheiro mestre do projeto.\n\n| Recurso | Tipo | Licença | Autores | Origem |\n|---|---|---|---|---|\n'
t += ''.join(f'| {k} | {T.get(v["tipo"], v["tipo"])} | {v["licenca"]} | {", ".join(v.get("autores", []))} | {v["url"]} |\n' for k, v in o.items())
for h in sorted((R/'ASSETS/hdri').glob('*')):
    s = h.name.rsplit('_4k', 1)[0].rsplit('.', 1)[0]
    t += f'| {h.name} | Céu HDRI do filme | CC0 | ver a página de origem | https://polyhaven.com/a/{s} |\n'
t += '\n## Tipos de letra\n\nHanken Grotesk e Newsreader, SIL Open Font License 1.1, incluídos na aplicação.\n\n## Bibliotecas\n\nAs dependências e as versões estão em `APPLICATION/package.json`; as licenças acompanham cada pacote em `APPLICATION/node_modules`.\n'
(R/'ASSET_LICENSES.md').write_text(t, encoding='utf8')

import guiao
L = {'manha': 'manhã', 'tarde': 'tarde', 'dourada': 'hora dourada', 'azul': 'hora azul', 'noite': 'noite'}
C = {1: 'Aproximação aérea', 2: 'Arquitetura exterior', 3: 'Chegada', 4: 'Entrada e circulação', 5: 'Zona social', 6: 'Cozinha', 7: 'Zona privada', 8: 'Circulação vertical', 9: 'Outros espaços', 10: 'Vida exterior', 11: 'Hora dourada', 12: 'Noite', 13: 'Final aéreo'}
t = f'# Guião do filme\n\n{G}{len(guiao.P)} planos, {guiao.TOTAL} imagens a {guiao.FPS} por segundo, {n(guiao.TOTAL/guiao.FPS,1)} s. A luz segue um único dia, 15 de outubro de 2027, com a posição real do Sol no local.\n\n| Plano | Cena | Título | Duração (s) | Luz | Lente (mm) | Portas que abrem |\n|---|---|---|---|---|---|---|\n'
for p in guiao.P:
    le = sorted({k[2] for k in p['chaves']})
    t += f'| {p["id"]} | {p["cena"]}. {C[p["cena"]]} | {p["nome"]} | {n(p["n"]/guiao.FPS,1)} | {L[p["luz"]]} | {"–".join(map(str, le))} | {len(p["portas"]) or "–"} |\n'
t += '\nA casa não tem cave nem sala secundária: essas cenas do guião de referência não existem aqui.\n\nOs percursos das câmaras foram verificados contra a geometria: `REPORTS/validacao_camaras.json`.\n'
(R/'DOCUMENTATION').mkdir(exist_ok=True); (R/'DOCUMENTATION/STORYBOARD.md').write_text(t, encoding='utf8')
print('ok', len(o), len(mat), guiao.TOTAL)
