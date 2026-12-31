# DIGITAL_TWIN: notas para retomar o trabalho

Gémeo digital da casa Prairie v2. Interface e relatórios em português europeu. Ler primeiro `PROGRESS.md`, `TODO.md` e `RENDER_STATUS.md`.

## Regras

- Os originais estão na pasta acima e são só de leitura. Tudo o que é novo fica aqui dentro.
- Não misturar outras casas (Neutra, Breuer, Bawa14). Ver `SOURCE_OF_TRUTH.md`.
- **No máximo dois Blender pesados, três por pouco tempo.** Dois já ocupam a placa gráfica a 99 %. Cada instância da cena mestra ocupa cerca de 4,5 GB de RAM; quatro ao mesmo tempo bloquearam a máquina.
- Antes de colocar ou mover mobiliário, usar a skill `revisao-interiores`.

## Coordenadas

- Planta: x para nascente, y para **sul**, z para cima, metros, origem na cota +172,50.
- Blender = (x, −y, z). Three.js = (x, z, y).
- `bim.bin` já vem na ordem do Three.js; as caixas `bb` vêm na ordem da planta.

## Comandos

Python do projeto: `SCRIPTS/.venv/Scripts/python.exe -X utf8`.

- Dados e modelo: `SCRIPTS/02` a `11`, por ordem numérica (`GENERATE_MODELS.bat`).
- Aplicação: em `APPLICATION`, `npm run build` e `node servir.mjs` (porta 5200, só nesta máquina).
- Testes: `node --test ../TESTS/motor.test.ts` a partir de `APPLICATION`; com o servidor ligado, `node TESTS/visita.test.mjs`, `node TESTS/app.test.mjs` e `node TESTS/ecras.mjs [largura altura prefixo ecrãs…]`.
- Filme: `BLENDER/filme/guiao.py` (planos), `render.py` (retoma), `colisoes.py`, `folha_previa.py`, `montar.py <previa|4k|1080|obra>`.
- Imagens: `BLENDER/filme/fotos.py`, `BLENDER/obra/tecnicas.py`.
- Construção: `SCRIPTS/10_timelapse.ts`, depois `BLENDER/obra/obra.py`.

- Alterações à planta: `../_src/v2/base.py`, depois os geradores de `_src/v2`, `../preview3d/_src/principal.py -- . gravar` e `SCRIPTS/01_extrair.py`. Alterações à cena (lareira, aquário): `BLENDER/scripts/correcoes.py` e `aquario.py`. Depois: `preparar.py`, `exportar_pecas.py -- <caminho>/BLENDER/cache/pecas.npz` (a partir de `preview3d/casa_prairie_v2.blend`, nunca do MASTER), `SCRIPTS/02` a `11`, `SCRIPTS/17_visita.sh` (luz da visita) e `npm run build`.
- Documentos técnicos em vigor: v2.3, em `../documentos_tecnicos/v2`, gerados por `../_src/v2`. Ordem: `base, calc_termica, calc_estrutura, gerar_instalacoes, cad_arquitetura, cad_png, arquitetura, aquario_pagina, medicoes, caderno, relatorio_final, make_pdf`. `cad_png` precisa de argumentos: `cad_png.py x <v2/cad> <v2/cad/png> pdf`. Copiar depois `_src/v2` para `PROJECT_DATABASE/fonte/_src/v2` e os documentos para `PROJECT_DATABASE/fonte/documentos_tecnicos/v2`, e correr `SCRIPTS/01` a `08`. A v2.1 está substituída; antes da cozinha nova: `../arquivo_v2_antes_cozinha/`; antes da cozinha maior: `../arquivo_v2_antes_cozinha_maior/`.
- Acabamentos do configurador: `SCRIPTS/20_texturas_acabamentos.py` (texturas), compressão com `BLENDER/visita/web/_build/tex.mjs`, `SCRIPTS/09_acabamentos.py` (opções e preços estimados; precisa de `BLENDER/visita/cozido/geo.json` atual), `npm run build`. As escolhas de quem usa ficam em `PROJECT_DATABASE/escolhas.json`: **não apagar nem escrever por cima**. Testes sempre num servidor à parte: `PORTA=5299 ESCOLHAS=<ficheiro temporário> node APPLICATION/servir.mjs` e `BASE=http://127.0.0.1:5299/`.
- Paredes do modelo 3D: `preview3d/_src/geometria.py`, função `escondido()`, retira o que fica por cima dos tetos. Depois de mexer em paredes ou tetos, correr `BLENDER/scripts/frestas.py` sobre `BLENDER/visita/cozido/cozer.blend` (deve dar no máximo 2 raios) e ver as fotografias de `TESTS/vistas_cantos.mjs`.
- Interiores (carpintaria, candeeiros, tapetes, cadeiras): `../preview3d/_src/wright.py`, chamado por `mobiliar.py` e `principal.py`. Peças novas com madeira configurável entram em `BLENDER/scripts/separa.json`; papel de candeeiro sempre com `_papel()` (malha miúda), senão fica preto na visita. Estilos prontos: lista `ES` em `SCRIPTS/09_acabamentos.py`.
- Depois de cada cozedura da visita: `python -X utf8 BLENDER/scripts/coplanares.py` (não deve listar nada), `sobrepostas.py` e `node TESTS/vistas_divisoes.mjs <prefixo> <0|1>` (fotografa as quatro paredes de cada divisão; ver todas).
- Mesa e cadeiras de jantar: mobília existente (`mesa_familia`, `cadeira_familia`), com materiais próprios (`mogno*`, `tecido_dourado`) que não mudam no configurador. Medidas por confirmar.
- Refazer filme e imagens: `bash SCRIPTS/19_fila_cozinha.sh`.
- Fila final: `bash SCRIPTS/16_fila.sh` (retoma onde parou).

`montar.py` recusa montar se faltar ou estiver danificada alguma imagem.
- Luz da visita: calculada a 8192 pontos (`LADO`), gravada em 16 mosaicos de 2048 por mapa (`public/visita/luz/<mapa>_<linha><coluna>.ktx2`) e junta ao carregar (`mosaicos()` em `motor.js`). O codificador falha acima de 3456 de uma vez. Comparar sempre antes e depois: `node TESTS/antes_depois.mjs <prefixo>`.
- Pontos elétricos e VMC no 3D: `../preview3d/_src/pontos3d.py`, sempre a partir de `_src/v2/instalacoes_resumo.json`. Paredes e couretes: `../preview3d/_src/geometria.py`, que é preciso correr (gera `casa.json`) antes de `principal.py -- . gravar`.
- Deck fechável: telas em `APPLICATION/public/dados/pergola.json` (gerado por `SCRIPTS/08_postos.py`), movidas por `fazTelas`/`mexeTelas` em `motor.js`; nas fotografias, opção `telas=1` em `BLENDER/fotos/vistas.py`. Teste: `node TESTS/deck.test.mjs`.
- Acabamentos: "Frisos e molduras" (`frisos`) é um grupo separado de "Painéis de parede" (`lambril`). Gravações antigas são convertidas em `lePacote` e em `BLENDER/fotos/acabar.py`.
- Orçamento: artigos novos sempre no fim do capítulo, senão a numeração muda. Depois de mudar o total, atualizar os valores em `TESTS/motor.test.ts`.
- `frestas.py`: resultados todos do mesmo ponto em `roup` ou `isp` (5,08; 0,56 ou 7,77) são um ponto que calhou dentro da courete CT1, não uma fresta.
- Fotografias 4K: `BLENDER/fotos/fotos.py -- <pasta> 3840 2160 256`; salta as que já existem.
- Luz da noite na visita: não vem do cálculo do Blender. `SCRIPTS/21_luzes.py` lê a posição de cada foco e equilibra a força (gera `dados/luzes.json`); a fórmula está repetida em `APPLICATION/src/visita/materiais.js` e as duas têm de ser iguais. Comparar com `node TESTS/noite.mjs <prefixo> [parte/total]`.
- Contexto completo para outras conversas: `../CONTEXTO_CASA.md`, gerado por `python -X utf8 SCRIPTS/22_contexto.py` a partir dos dados e documentos em vigor. Não editar à mão: o resumo está em `DOCUMENTATION/contexto_resumo.md` e os pedidos do dono em `DOCUMENTATION/contexto_pedidos.md`. Correr no fim de cada alteração ao projeto.
