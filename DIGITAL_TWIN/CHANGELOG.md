# Alterações

## 2026-12-31 (00:20) — Iluminação redimensionada

- `_src/v2/eletrica.py`: 107 pontos de luz interiores (eram 83), luminárias com W e lm por tipo (`pot`), lux por divisão (`lux`, `LUX`); o gerador para se alguma divisão ficar abaixo do pretendido. 3 circuitos de iluminação novos.
- Total 754 358 € sem IVA. Cópia anterior em `../arquivo_antes_iluminacao/`.
- A lux é estimada pelo método dos lúmenes; confirmar com o fornecedor.

## 2026-12-30 (23:50) — Luz da noite por foco

- A visita usava uma só luz no centro de cada divisão. Usa agora os 82 pontos de luz do projeto, na posição real, com a força equilibrada por divisão.
- Estufa deixou de brilhar a branco à noite.
- Candeeiro de pé retirado da sala; torre LG bege na lavandaria.

## 2026-12-30 — Churrasco coberto
Cobertura metálica com pilares próprios, chaminé prolongada, dois focos, artigo 17.9 e cálculo MC1.

## 2026-12-30 (noite) — Deck fechável, churrasco, porta da lavandaria, janela, sofá em L
- `base.py`: porta da lavandaria (c=17,0), janela da I.S. dos quartos, `DECK`, `CHURR`, `TELAS`, sofá em L e consola. `lote.py`: compostores e C2 afastados.
- `exterior3d.churrasco()`, `fogo_ext()`, `mob_ext()`; `moveis3d.sofa_canto()`; `casa3d.py`: caixas das telas. Visita: `telas()` em `motor.js`, dados em `public/dados/pergola.json` (escrito por `08_postos.py`).
- Acabamentos: grupo novo `frisos`, separado de `lambril`. Escolhas sem `v: 2` herdam a madeira do lambrim ou do rodapé (`comFrisos` na app, mesma regra em `acabar.py`).
- Fotografias: opção `telas=1` e grupos 24 a 27 em `vistas.py`.
- Mapa: linhas novas sempre no fim do capítulo, senão a numeração dos artigos muda e `02_modelo.py` falha.
- Cópia de segurança: `../arquivo_antes_porta_lavandaria/`.

## 2026-12-30 — Arrumo da escada e proposta da pérgola
`base.ARRUMO`, `casa3d.arrumo()`: porta 0,90×1,98 em y = 0,67. `acabar.py` aceita ACABAMENTOS=<ficheiro>. Cópia de segurança: `../arquivo_antes_arrumo_escada/`.

## 2026-12-30 — Fotografias por divisão
`BLENDER/fotos/`: fotografias Cycles com os acabamentos escolhidos na app. Prado do vizinho escurecido e sem brilho só nas vistas dos quartos 2 e 3 (parecia neve).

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

## 29/12/2026: lote todo num só nível

- Jardim, piscina, horta, canil, estufa e pomar ficam todos à mesma cota (0,20 m abaixo do piso da casa). Saem a escada da piscina e a guarda do relvado; a piscina mantém a posição, a vedação e o portão.
- Terreno natural: passa a hipótese suave (4,5 % e 2,7 %, 3,6 m de canto a canto), tirada das fotografias da rua. Antes: EU-DEM (10 m). Nenhuma das duas foi medida.
- Muros no perímetro, 180 m, até 2,0 m (MS1 e MS2 redimensionados). Orçamento: 706 154 € (mais 29 389 €).
- 3D: vala de 40 cm junto à parede poente fechada, topo dos muros contínuo, relva até às bordas. Cópia anterior em `arquivo_antes_terreno_plano/`.

## 29/12/2026: galinheiro e saída da macieira Reineta

- Galinheiro para 6 poedeiras na faixa livre do pomar, junto à sebe da rua: casota de 2,0 × 1,5 m e parque de 45,6 m². Artigo F2.10 (2 600 €, estimativa). Fase 2: 81 392 €.
- Sai a macieira Reineta; a Fuji passa para junto da Gala. Pomar com 18 árvores.

## 29/12/2026: pomar escolhido pela família

- De 26 para 19 árvores: 4 laranjeiras, limoeiro, lima caviar, tangerineira, tangor, nespereira, 2 figueiras, 2 nashis, 3 macieiras, cerejeira, 2 ameixeiras. Latada só com kiwi amarelo. Framboesa, mirtilo, amora e morango já estavam na horta e ficam.
- Saem: abacate, romã, dióspiro, marmelo, damasco, pêssego, nectarina, feijoa, noz e uva de mesa.
- Entram por polinização (a confirmar no viveiro): macieira Fuji e ameixeira Rainha Cláudia de Oullins.

## 29/12/2026: implantação A e quintal novo

- Casa igual, 2,4 m mais para norte no lote (a casa mantém as coordenadas; o lote desliza para sul). Acesso dos carros com 3,5 m; canil junto a ele; relvado plano de 18 × 8 m; piscina a 17,6 m da casa, vedada e com portão; escada de 14 degraus; estufa e horta em plataformas planas.
- Alterado em `_src/lote.py`, `base.py`, instalações, estruturas (MS1, MS2), desenhos, medições, `exterior3d.py`, SCRIPTS 02, 06 e 08, `terreno.ts`, Logística e visita.
- Tubos de queda TP2 e TP3 desviados dos maciços da pérgola: interferências graves passam de 8 para 5.
- Orçamento: 676 765 € (mais 14 939 €). Fase 2: 78 908 €, já com o pomar novo. Cópia anterior em `arquivo_antes_implantacao_A/`.

## 28/12/2026: casa de banho da suite e parede da entrada

- Sai a banheira; duche de 2,19 × 1,10 m com dois chuveiros, bidé ao lado da sanita. Alterado em `base.py`, instalações, desenhos, medições (preço por rever), `mobiliar.py` (`bide`, `duche_duplo`) e visita. Rodapés de madeira retirados de dentro dos três duches.
- Parede alta da entrada: chapa dos telhados recuada para dentro da parede e ranhura fechada.
- Orçamento: 661 826 € (mais 9 €, comprimentos de tubo).

## 28/12/2026: mesa de jantar comprida e menos travertino

- Mesa de jantar: passa de redonda (1,50 m) a comprida, 2,20 × 1,00 m, 3 lugares de cada lado, paralela à vidraça; candeeiro comprido por cima. Alterada em `base.py` (`mesa_j`), desenhos, relatórios, `wright.mesa_comprida` e `mobiliar.py`.
- A mesa e as cadeiras são as existentes, modeladas por fotografia (`wright.mesa_familia`, `cadeira_familia`): mogno, cantos cortados, filetes, assento dourado. Pernas e medidas (2,20 × 1,00 m) por confirmar. Opção nova de madeira «Mogno escuro».
- Cristaleira (1,30 × 0,42 × 2,1 m, no lugar do louceiro) e cómoda (1,60 × 0,42 × 0,80 m, no lugar do aparador), também da família, sem fotografia: desenho e medidas por confirmar. Mesas de centro, móveis de televisão e mesas de cabeceira com os mesmos filetes; madeira dos móveis em mogno.
- Travertino: sai da bancada (quartzo compacto branco) e dos parapeitos (chapa lacada preta) nas escolhas do dono de obra; nas casas de banho entra em placas nas paredes (opção nova `pl_travertino`) e fica nos tampos. Poros mais discretos.
- Os dois estilos prontos seguem a mesma regra na cozinha e nas casas de banho. Cópia anterior em `../arquivo_antes_mesa/`.

## 28/12/2026: interiores Prairie contemporâneos

- Novo `../preview3d/_src/wright.py`: painéis em tábuas horizontais, friso corrido à altura das portas, molduras de teto, candeeiros em caixa de madeira e papel, cadeiras de costas altas, tapetes e painéis de vidro geométricos. Desenho próprio; proposta de decoração, fora do orçamento da obra.
- Lareira com três faixas de travertino (`BLENDER/scripts/correcoes.py`).
- Materiais: estilos de interior com um clique (`estilos` em `acabamentos.json`, definidos em `SCRIPTS/09_acabamentos.py`). As escolhas anteriores ficam como alternativa.
- Visita: `cozer.py` parte as paredes no limite de cada divisão (`corta`) e fecha a junta com o teto (`sobe`).
- Cópia de tudo antes desta alteração: `../arquivo_antes_wright/`.

## 2026-12-28 · Paredes e remates da visita, segunda ronda

- Rodapés param no aro das portas; batentes em todas as portas; soleiras de soalho no piso 1; tetos e chãos separados por divisão; interior do portão da garagem em branco.
- `alisa.py` (ruído da luz), `arestas()` e `escondidas()` em `cozer.py`: arestas e topos de portas deixam de ficar pretos.
- `BLENDER/scripts/coplanares.py corrige`: separa peças no mesmo plano (o aro do portão tremia com a parede). Corre dentro de `17_visita.sh`.
- Teto de madeira da sala e do passadiço com um só reflexo; espelhos e metais acompanham a luz acesa nas divisões sem janela.
- `http://127.0.0.1:5200/#visita` abre logo a visita virtual.
- Verificação: 84 fotografias (`TESTS/vistas_divisoes.mjs`), `frestas.py`, `sobrepostas.py`, `coplanares.py`.

## 28/12/2026: remates da entrada e luz entre divisões

- Fechadas duas frestas de 10 cm: topo da parede Norte da entrada e topo da vidraça da sala (`geometria.py`).
- Painéis da entrada e do hall alinhados e fechados contra o teto; testa do teto falso nas passagens (`mobiliar.py`, `geometria.py`).
- Retirado o rodapé do piso 1 que corria a meio das paredes dos vazios (`casa3d.py`).
- Visita: a luz das divisões já não atravessa paredes nem depende do sentido do olhar (`materiais.js`, `motor.js`).
- Novos testes: `BLENDER/scripts/frestas.py` (varre a casa à procura de frestas) e `TESTS/vistas_cantos.mjs` (fotografa os cantos altos).
- Versões anteriores em `../arquivo_antes_remates/`.

## 28/12/2026: acabamentos

- Visita virtual: paredes refeitas. Faces duplicadas e cortes escondidos retirados, faces soldadas e luz calculada com 3072 amostras no interior. O tijolo deixou de aparecer por dentro, por cima das janelas dos quartos.
- Configurador: 43 grupos e 980 opções (antes 14 grupos), com amostra visual, filtro por tipo e, nos pavimentos, paredes e tetos, escolha para a casa toda ou para uma só divisão.
- 119 texturas novas em `TEXTURES/acabamentos` (`SCRIPTS/20_texturas_acabamentos.py`), à escala real. As de terceiros são CC0.
- Preços: cada opção tem uma diferença estimada para o projeto, que entra no Orçamento 5D como linha própria. O mobiliário fica à parte. Quem usa pode escrever o valor real.
- Memória: as escolhas gravam-se sozinhas em `PROJECT_DATABASE/escolhas.json` e no navegador. Podem ser guardadas e abertas em ficheiro, e os pacotes para enviar abrem com elas.

## 27/12/2026: revisão v2.3, cozinha maior

- A garagem recua 2,0 m para norte e a cozinha avança até y = −2,0: cerca de 23 m² de área real.
- Bancada corrida de 6,1 m a poente, com janela de 2,40 m em vez da porta da rua, e 1,3 m a norte. Ilha de 0,95 × 2,80 m. Frigorífico, fornos e armário numa parede a nascente.
- A despensa abre para a cozinha. A porta antiga fecha: prateleiras de um lado, louceiro do outro.
- Duche do cão e casacos num recanto da garagem, atrás da despensa.
- Estrutura: viga nova V7 (HEA 220, vão 3,90 m) no lugar da parede resistente retirada.
- Revisão por três agentes, com correções: ilha 0,20 m mais a sul e armário com 0,35 m de fundo (passagem de 0,90 m); placa com extração integrada e candeeiros fora da placa; água do lava-loiça fora da janela; carros centrados no portão; armário técnico desenhado na despensa; prateleiras fora dos coletores.
- Pilares PC1 e PC2: HEB 220 (antes HEB 200). O artigo do HEB 200 sai e os 3.20 em diante descem um número.
- Conta do IVA corrigida: a obra excede o limite usado no relatório. Áreas, custos por m² e dados térmicos da aplicação passam a vir do projeto.
- `SCRIPTS/15_pacote.py`: o filtro da conta privada lê os valores em vigor.
- Numeração do mapa de quantidades: os artigos 3.13 em diante e 7.7 em diante mudaram.
- Versão anterior em `../arquivo_v2_antes_cozinha_maior/`.

## 27/12/2026 — bancada maior, duche do cão e casacos na garagem
- Cozinha: bancada nascente de 1,60 m para 2,89 m; frigorífico na parede norte; fornos numa só coluna.
- Garagem: duche do cão 0,90 × 0,90 m, banco de 1,70 m com cabides; chão em betão liso.
- Visita: a lista de divisões (`zonas.json`) passou a ser gerada em `SCRIPTS/17_visita.sh`; estava desatualizada e impedia a visita de abrir. Divisões sem janela abrem com luz acesa. Travessas das cadeiras corrigidas. `SCRIPTS/17b_visita_geometria.sh` reexporta só a geometria.

## 27/12/2026: revisão v2.2

- Cozinha e jantar passam a duas divisões, como na Mainça, versão B. A cozinha fica a norte, no lugar do mudroom, com bancada em L e ilha; o jantar fica a sul, com mesa redonda.
- Parede resistente nova em y = 4,34 com verga HEA 120 (V6) sobre a passagem de 1,80 m.
- Porta da rua da cozinha passa a envidraçada. Sai o mudroom; o banco com cabides e o duche dos cães passam para o topo sul da garagem.
- Mais bancada: o frio passa para junto da porta da garagem, os fornos ficam numa coluna e a bancada nascente cresce de 1,60 para 2,89 m.
- Janela do escritório com 2,20 m (y 5,60 a 7,80), afastada do aquário.
- Atualizadas todas as fontes: `_src/v2`, `documentos_tecnicos/v2`, `preview3d` e este gémeo digital. O aquário entra nas peças v2. Versões anteriores em `../arquivo_v2_antes_cozinha/`.

## 26/12/2026

- Base de dados, modelo BIM de 1633 elementos, IFC e GLB.
- Aplicação com 16 ecrãs, servidor local, relatórios em PDF e Excel.
- Filme: guião de 31 planos, câmaras verificadas contra a geometria.
- Construção: sequência de 79 s ligada ao programa e aos custos.
- Vistas técnicas em 4K: explodida, estrutura e instalações.
- Banda sonora original sintetizada, em ficheiro separado.

- Lareira visível dos quatro lados, com porta a norte e a sul (filme, modelo BIM e visita).
- Aquário de parede inteira no escritório; sofá-cama e secretária mudam de lugar.
- Revisão v2.1 dos documentos técnicos: laje, base, sismo, vidro e instalações do aquário. Os originais v2 não mudaram.
- Filme em 4K retirado da fila a pedido do dono de obra.
- Visita virtual: escritório com aquário, luz recalculada, cores do aquário e teste próprio (`TESTS/aquario.test.mjs`).
- Filme calculado por dois processos em paralelo.
- Equipamentos com nome em Especialidades.
- Pacotes para enviar, com e sem preços, que abrem sem instalar nada.
- Interferências entre equipamentos e móveis.

### Corrigido

- Camiões e gruas em cima da horta, de muros e uns dos outros: o estaleiro respeita o terreno e a fase da obra.
- Prateleiras da despensa no lugar do armário técnico.

- Modelo BIM rodado no visualizador.
- Fórmulas do Excel com sinal de igual a dobrar.
- Câmara presa à última interferência ao mudar de ecrã.
- Controlos do tempo por baixo do painel em ecrãs de 1024 px.
