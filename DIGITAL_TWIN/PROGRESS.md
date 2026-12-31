# Estado do trabalho

## 2026-12-31 (00:20) — A correr

- Luz da visita (`SCRIPTS/17_visita.sh`) com focos novos, cobertura do churrasco, sala sem candeeiro e torre LG. Depois: 09, build, testes, fotografias das paredes e `TESTS/noite.mjs`; abrir a visita. Fotografias 4K continuam paradas a pedido; todas as de interior ficam desatualizadas.

## 2026-12-30 (22:30) — Churrasco coberto e painéis em nogueira
- Cobertura metálica de uma água (5°, 21 m²) sobre o churrasco, com 4 pilares próprios e chaminé até +4,10. Definição em `_src/v2/base.py` (`COBC`), cálculo MC1, artigo 17.9. Total 752 465 € sem IVA.
- Painéis de parede em nogueira (escolha do dono de obra gravada às 22:22).
- A correr: luz da visita (`SCRIPTS/17_visita.sh`). No fim: 09, build, testes e abrir a visita.
- Candeeiro de pé da sala retirado. Lavandaria com a torre LG WashTower bege da família (0,60 × 0,66 × 1,655 m, canto nascente) e bancada de 1,70 m com tanque. Código exato do modelo e número de fichas por confirmar.
- Em `RENDERS/fotos_novas`, apagar antes de recomeçar as que mostram a sala ou a lavandaria: 01_1, 01_2, 02_*, 14_5, 26_* e 05 a 07.
- **Fotografias 4K paradas a pedido do dono de obra (30/12): não recomeçar sem ele pedir.** As que já estão em `RENDERS/fotos_novas` servem; o comando de `fotos.py` faz só as que faltam (133 no total). `RENDERS/fotos_divisoes` continua com as 115 antigas.

## 2026-12-30 (noite) — Deck fechável, churrasco, porta da lavandaria, janela, sofá em L
Feito em fontes, desenhos, cálculos, mapa (obra 746 194 € sem IVA, preços novos estimados) e modelo. A correr: luz da visita (`SCRIPTS/17_visita.sh`) e fotografias em `RENDERS/fotos_novas` (133), que substituem `RENDERS/fotos_divisoes`; as antigas vão para `RENDERS/fotos_divisoes_antes`. Depois da luz: `09_acabamentos.py`, `npm run build`, testes, interruptor "Fechar o deck (inverno)" na visita.

## 2026-12-30 — Arrumo da escada e proposta da pérgola
Arrumo debaixo da escada feito nas fontes, desenhos, mapa (+1 150 €, estimado; obra 707 371 €) e modelo; luz da visita a recalcular (`SCRIPTS/17_visita.sh`), depois `09_acabamentos.py`, `npm run build` e testes. Pérgola fechável: proposta apresentada, à espera de resposta (`DOCUMENTATION/propostas/pergola_3d.py`), nada mudado no projeto.

## 2026-12-30 — Fotografias por divisão
115 fotografias 4K (23 grupos × 5) da versão atual em `RENDERS/fotos_divisoes`, todas na mesma pasta; revistas uma a uma, 16 refeitas.

Atualizado a 26/12/2026.

| Parte | Estado |
|---|---|
| Análise, base de dados e fonte de verdade | Feito |
| Modelo BIM (1636 elementos), IFC e GLB | Feito |
| Aplicação com 16 ecrãs | Feita e testada |
| Lareira de quatro faces e despensa | Feitas no modelo e na cena do filme; visita virtual atualizada |
| Estaleiro sem sobreposições | Feito e testado |
| Filme da construção | Feito e verificado (sem aquário) |
| Imagens em 4K | 29, feitas e revistas |
| Filme em 1080p e versão com som | Feitos e verificados (4K dispensado a 26/12/2026) |
| Documentos técnicos v2.1 (aquário) | Feitos; por validar pelo engenheiro de estruturas |
| Pacotes para enviar | Refeitos com a lareira nova, o aquário e o filme final; testados |

O estado exato dos renders está em [RENDER_STATUS.md](RENDER_STATUS.md).

## 2026-12-29 (noite): pontos do projeto de instalações na visita

- Luzes, tomadas, comandos, rede, sensores e bocas da VMC (272 peças) vêm todos de `_src/v2/instalacoes_resumo.json` por `../preview3d/_src/pontos3d.py`. Nunca pôr pontos à mão em `mobiliar.py`. Não modelados: motores de estores encastrados e ligações diretas de eletrodomésticos.
- As cinco couretes do projeto (CT1 a CT5) passaram a existir no 3D (`geometria.py`).
- Tijolo interior: só na lareira, como no projeto. Saiu das paredes da vidraça e do configurador.
- I.S. do r/c corrigida (estava espelhada); dois pendentes do hall acrescentados; quatro globos fora do projeto retirados.
- Projeto elétrico: candeeiros de madeira com ponto de luz próprio; iluminação da sala passou para a fase L1. Orçamento 706 221 € (mais 68 €). Interferências: 5 altas, 99 médias, 22 baixas.
- `EXP` de garagem, lavandaria, despensa, rouparia, closet e corredor reduzido. Intensidades acertadas a olho.
- Testes: motor 18/18, visita 20/20, aplicação 16/16, aquário 4/4, logística e percurso do jardim certos. `TESTS/vistas_pontos.mjs` fotografa os pontos.
- Depois de mexer em `geometria.py`, correr `python -X utf8 geometria.py` (gera `casa.json`) antes de `principal.py`; sem isso o 3D fica com as paredes antigas.
- Antes: `../arquivo_antes_pontos_eletricos/`.

## 2026-12-29: visita com luz de maior resolução

- Luz recalculada a 8192 pontos (63 min), equilíbrio de cor interior menos alaranjado (`WBq`, `WBd` em `motor.js`), árvores próximas com folhas mais finas, relva e ponta da sebe corrigidas.
- Testes: motor 18/18, visita 20/20, aplicação 16/16, aquário 4/4, logística certo, percurso do jardim certo. Carrega em cerca de 4,5 s e corre a 180 fps nesta máquina.
- Resolvido no mesmo dia: base do tijolo da garagem (fresta de 8 mm fechada com remate, `exterior3d.py`); relva sem filas (mais variantes, rodadas, densidade uniforme, sem passar das juntas); corredor e passadiço com os 7 focos do projeto elétrico (antes 5) e intensidade acertada a olho. `frestas.py`: 2 raios (limite 2). Falta: 0,002 m² sobrepostos no lambril (x 16,85). `EXP` em `motor.js` são passos de exposição (2^x); avaliar o passadiço à altura dos olhos, não por `vistas_divisoes`.
- Versão anterior guardada em `../arquivo_antes_qualidade/`. Comparação: `SCREENSHOTS/ad0_*` e `ad1_*`.

## 28/12/2026: acabamentos e paredes da visita

Paredes limpas (faces escondidas retiradas, luz recalculada e alisada por superfície com `BLENDER/visita/_src/alisa.py`). 980 acabamentos em 43 grupos, por divisão, com preço estimado no Orçamento 5D. Escolhas guardadas em `PROJECT_DATABASE/escolhas.json` e exportáveis.

## Retomar

Não há cálculos pendentes. O que falta decidir está em [TODO.md](TODO.md).

## 28/12/2026 (noite): mobília da família e parede alta da entrada
- Mesa, 6 cadeiras, cristaleira e cómoda publicadas; motor, visita, app e aquário sem falhas.
- `frestas.py` tinha sido substituído pelo próprio resultado: os "0 buracos" anteriores não eram válidos. Reposto e corrido.
- Corrigido: chapa dos telhados da garagem e da entrada à face da parede do hall (x 5,55 -> 5,45) e ranhura de 5 cm por cima do friso. Cozedura em curso; depois: frestas, coplanares, fotografias, testes, `npm run build`.
- Correr `geometria.py` antes de `principal.py` quando a geometria muda (gera `casa.json`).

## 29/12/2026: implantação A
- Fontes, documentos, modelo técnico e orçamento feitos. Visita publicada com quintal, pomar e galinheiro; testes sem falhas. Por afinar: capeamento em degraus do muro norte e mancha de relva mais clara junto à escada da piscina.

## 29/12/2026: lote num só nível
- Visita publicada com o jardim plano. Testes: motor 18, visita 20, aplicação 16, aquário 4, logística; percurso a pé (`TESTS/percurso_jardim.mjs`) sem falhas. Por afinar: topo preto da sebe junto ao acesso.
