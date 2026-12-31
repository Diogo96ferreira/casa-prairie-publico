# Parte 10. Estado, conflitos e pendentes

## Fontes e prioridade (SOURCE_OF_TRUTH.md)

**A casa é a Prairie v2, na revisão de 22/12/2026.** Tudo o que contradiga essa revisão está ultrapassado.

### Hierarquia

1. Decisões do dono de obra: 22/12/2026 (entrada nova, teto inclinado, guarda de varões verticais) e 26/12/2026 (lareira visível dos quatro lados, com porta só a norte e a sul; aquário na parede norte do escritório) e 27/12/2026 (cozinha e jantar separados como na Mainça, versão B; janela do escritório mais curta).
2. `_src/v2/base.py`: cotas, paredes, vãos e divisões. É daqui que saem os desenhos.
3. `documentos_tecnicos/v2/`: peças desenhadas (DXF e PDF), estrutura, instalações, caderno e mapa de quantidades.
   - `DIGITAL_TWIN/DOCUMENTATION/tecnicos_v2.1/` substitui, por causa do aquário: estudo de estabilidade, `Prairie_estrutura.dxf`, caderno, mapas, relatório final e pacote do construtor. O resto da v2 continua em vigor.
4. `preview3d/casa_prairie_v2.blend`: mobiliário, materiais e luz. Não manda na geometria.
5. `render/referencia/`: imagens de intenção estética. `entrada_obrigatoria.png` é a composição aprovada da entrada.
6. `video_imobiliario/final/V3/`: só ambiente e ritmo.

### Fora de uso

`cad/`, `documentos_tecnicos/00` a `13`, `arquivo_v2_antes_entrada/`, `prairie_v2/`, `Prairie_RELATORIO_FINAL.*` e `Casa_Prairie_*`.

### Outras casas

Neutra, Breuer e Bawa14 são propostas diferentes. Nenhum dado delas entra neste modelo.

### Por assunto

| Assunto | Fonte | Estado |
|---|---|---|
| Geometria e áreas | `base.py` e DXF v2 | Confirmado |
| Estrutura LSF e fundações | cálculo e desenhos v2.3 (aquário e parede nova da cozinha incluídos; lareira de quatro faces não) | Proposto: falta projeto assinado por engenheiro |
| Instalações | desenhos e tabelas v2 | Proposto: traçados preliminares |
| Preços | mapa de quantidades v2 | Estimado: referências de mercado ±15 a 20 %, sem propostas |
| Prazo | programa de 66 semanas | Estimado |
| Terreno | Hipótese suave das fotografias da rua (EU-DEM indica mais declive) | Por verificar: não há levantamento topográfico |
| Solo | sem estudo geotécnico | Em falta |

A lista completa dos 454 documentos está em [PROJECT_INVENTORY.md](PROJECT_INVENTORY.md).

## Pressupostos (ASSUMPTIONS.md)

Nenhum destes valores é confirmado. Os do planeamento, dos custos e da logística são editáveis na aplicação.

| N.º | Pressuposto | Origem | O que o confirma |
|---|---|---|---|
| P1 | Terreno natural suave (4,5 % e 2,7 %), aplanado num só nível | Fotografias da rua; o EU-DEM indica cerca do triplo | Levantamento topográfico |
| P2 | Volumes de escavação e aterro calculados sobre P1 | Derivado | Levantamento e projeto de terras |
| P3 | Capacidade do solo do cálculo estrutural | Hipótese do cálculo v2 | Estudo geotécnico |
| P4 | Início da obra a 1/03/2027, fim a 3/07/2028 | Programa de 66 semanas | Licença e contrato |
| P5 | Dependências e durações das atividades | Programa v2, detalhado aqui | Empreiteiro |
| P6 | Custo por semana de atraso | Valor editável | Contrato |
| P7 | Preços unitários de mercado, ±15 a 20 % | Mapa v2 | Propostas de empreiteiros |
| P8 | A fase 2 (81 392 €) decorre depois da entrega | Relatório de custos v2 | Dono de obra |
| P9 | A pavimentação em volta da piscina pertence à fase 1 | Interpretação do mapa | Dono de obra |
| P10 | Posição e alcance das gruas e dos camiões | Exemplo inicial editável, sem sobreposições em cada fase | Fabricante e plano de estaleiro |
| P11 | Alternativas de acabamento do configurador | Proposta desta plataforma | Escolha do dono de obra |
| P12 | O filme passa-se a 15/10/2027 | Escolha artística | Não aplicável |
| P14 | Medidas dos vidros da lareira de quatro faces, faixa de pedra e recuo dos móveis | Proposta desta plataforma | Fabricante e engenheiro de estruturas |
| P15 | Posição, medidas, peso e recheio do aquário do escritório | Proposta desta plataforma | Fabricante e engenheiro de estruturas |
| P16 | Preços das alternativas de acabamento | Estimativa de ordem de grandeza, sem IVA, a partir de guias de preços públicos consultados em 28/12/2026 (lista em `acabamentos.json`, campo `fontes`) e do preço do artigo no mapa. Várias bases do projeto são assumidas: tetos de madeira 78 €/m², painéis do hall 145 €/m², frentes de cozinha 210 €/m², bancada 240 €/m² | Propostas de fornecedores |
| P17 | Reflexo das cores novas nas divisões | A luz foi calculada com os acabamentos do projeto; mudar a cor de uma parede não altera a cor da luz refletida | Novo cálculo da luz |
| P18 | Níveis do terreno, muros e taludes da implantação A | Terreno suave por hipótese e lote de 50 × 50 m, ambos provisórios | Levantamento topográfico |
| P13 | Traçados de instalações entre pontos conhecidos | Desenhos v2, completados | Projetos de especialidade |

As datas do estudo solar usam a posição real do Sol em 40,175° N, 8,458° O. Não substituem um certificado energético.

## Conflitos encontrados (CONFLICTS.md)

A geometria só foi alterada para seguir a fonte de verdade. O que está aqui precisa de decisão ou de correção nos documentos de origem.

### Entre documentos

| N.º | Conflito | Tratamento no modelo |
|---|---|---|
| C1 | O corte A-A mostra o teto da entrada plano a +2,60 m; o pedido de 22/12/2026 é teto inclinado, aberto até +4,30 m | Segue o pedido |
| C2 | A imagem de referência da entrada tem guarda de varões horizontais; a decisão posterior é vertical | Verticais |
| C3 | As referências da cozinha e da sala mostram uma disposição anterior: lareira na parede da televisão, guarda de vidro, candeeiros pretos | Segue a planta em vigor |
| C4 | As camadas da parede exterior somam 0,315 m (0,327 m com tijolo); as plantas desenham 0,30 m | Eixos e face interior do desenho; as camadas excedem para fora. A parede corta-fogo da garagem faz o contrário: 0,25 m em camadas, 0,30 m no desenho. É a razão dos 89 % de concordância no r/c |
| C5 | Áreas úteis calculadas com desconto de 0,12 m junto a paredes de 0,30 m | Mostra-se a área do projeto; o modelo guarda também a geométrica |
| C6 | Terraço coberto: 64,80 m² no quadro, 62,22 m² no desenho | Geometria do desenho |
| C7 | Tetos em ripado de madeira aparecem no modelo de interiores, mas não no mapa de quantidades | Mantidos e assinalados como sem preço |
| C8 | Painéis fotovoltaicos em x 3,2 a 11,4 no 3D e 4,20 a 12,32 na peça de instalações | A imagem segue o 3D; falta fixar a posição final |
| C9 | A ventilação do tubo de queda TQ1 sai dentro do campo fotovoltaico | Registado como interferência |
| C10 | Uw médio: 1,24 calculado, 1,20 no caderno (W/m²K) | Mostra-se o do caderno |
| C11 | Piso radiante: 1808 m e 1898 m de tubo em peças diferentes | Por esclarecer |
| C12 | A geometria do vídeo V3 não coincide com a v2 | V3 só como ambiente |
| C13 | O armário técnico (depósito, VMC e coletores) está na parede norte da despensa, e o modelo de interiores pôs prateleiras no mesmo sítio | Proposta: prateleiras na parede nascente. Coletor CR1 0,22 m para nascente e CL1 0,55 m mais alto, porque se sobrepunham |
| C14 | A lareira passa a ver-se dos quatro lados (pedido de 26/12/2026); os desenhos e o cálculo v2 têm uma só boca | O modelo segue o pedido. Ver a secção seguinte |
| C15 | O escritório passa a ter um aquário de parede inteira (pedido de 26/12/2026). Está nos desenhos e no cálculo desde a v2.2; no mapa de quantidades está sem preço | Ver a secção do aquário |
| C16 | A disposição da cozinha e do jantar mudou (pedidos de 27/12/2026, até à v2.3) e o mapa de quantidades mantém preços da solução anterior em alguns artigos | Quantidades novas; esses artigos estão marcados com «preço por rever». Ver a secção da cozinha |

### Lareira de quatro faces: o que falta confirmar

As peças desenhadas (desenho 07, plantas, cortes, cálculo CV1, caderno e mapa) ainda mostram a lareira anterior.

| Tema | No modelo | Quem confirma |
|---|---|---|
| Estrutura | Os quatro pilares CV1 não mudam de sítio. A cruz de Santo André em y = 4,28 taparia o vidro, por isso sobe para cima do fogo; em baixo os pilares trabalham à flexão. Não está calculado | Engenheiro de estruturas |
| Aparelho | 1,40 × 0,65 m a norte e a sul, com porta; 0,46 × 0,65 m fixo a nascente e a poente. Numa pesquisa rápida só apareceram aparelhos de uma a três faces | Fabricante |
| Potência | O projeto limita a 8 kW. Mais vidro pode obrigar a outro aparelho | Fabricante e projeto térmico |
| Segurança | Fichas de outros recuperadores pedem 1,0 a 1,5 m até materiais que ardem. Saem a estante e o banco encostados ao bloco; a zona da televisão recua 0,70 m e o sofá fica a 1,19 m do vidro | Ficha do aparelho e instalador |
| Tomadas | T06, D01 e TV01 acompanham a televisão; F19 desce para a base; T12, nas costas da lareira, fica junto ao vidro quente e deve sair | Projeto elétrico |
| Custo | O orçamento mantém o valor da lareira anterior. A diferença não está incluída | Proposta do fornecedor |
| Estante e banco | Continuam no orçamento (1250 €), mas sem lugar no modelo | Dono de obra |

### Cozinha e jantar separados: o que falta confirmar

| Tema | No projeto v2.3 | Quem confirma |
|---|---|---|
| Viga V7 | HEA 220, vão de 3,90 m, sobre a abertura da cozinha em y = 0, no lugar de 3,74 m de parede resistente. Limitada pela flecha (L/500). Pré-dimensionada, por assinar | Engenheiro de estruturas |
| Contraventamento norte | Perde o troço de parede retirado; o quadro das paredes de corte foi refeito e cumpre, com os tipos mais fortes | Engenheiro de estruturas |
| Parede y = 4,34 | Verga HEA 120 sobre a passagem de 1,80 m. Pré-dimensionada, por assinar | Engenheiro de estruturas |
| Área e afastamentos | A garagem avança 2,0 m para norte: cerca de 14 m² a mais de construção | Arquiteto e câmara |
| Manobra dos carros | Cerca de 6,8 m livres à frente do portão (antes 8,8 m). Numa verificação geométrica simples, o lugar nascente entra bem e o poente precisa de uma correção | Arquiteto |
| Limite do IVA reduzido | A obra (706 154 € sem IVA) passa em 45 172 € o limite indicado no relatório de custos do projeto (660 982 €, fonte secundária, por confirmar na lei). Se o limite se aplicar, perde-se uma restituição de cerca de 112 500 €. Os artigos sem preço aumentam a diferença | Contabilista, antes de fechar propostas |
| Passagens da cozinha | 0,90 m entre a ilha e o armário (fundo de 0,35 m); 1,05 m entre a ilha e a bancada poente, com a máquina da loiça em frente à placa: não se passa com a porta da máquina aberta | Dono de obra |
| Exaustão | Placa de indução com extração integrada na ilha; não há exaustor suspenso. Preço e conduta por confirmar | Fornecedor da cozinha |
| Porta da despensa | A verga fica por baixo da zona técnica do teto: compatibilizar com condutas e coletores | Projetista de instalações |
| Pilares PC1 e PC2 | Passaram de HEB 200 para HEB 220: com o peso revisto da cobertura, o HEB 200 excedia em 0,4 % o deslocamento sísmico admitido | Engenheiro de estruturas |
| Saída para a rua | A cozinha deixa de ter porta própria; sai-se pela garagem ou pelo jantar | Dono de obra |
| Duche dos cães na garagem | Junto à parede EI 60 e a uma zona não aquecida: tubagem isolada contra gelo, colar intumescente, ralo sifonado. Preço por pedir | Projetista de águas e segurança contra incêndio |
| Alçado nascente | A janela do escritório (2,20 m) deixa de alinhar com a da suite, por cima | Arquiteto |
| Preços | Não foram pedidas propostas novas. O preço da cozinha é o da solução anterior, mais pequena; banco, louceiro e prateleiras estão a zero | Fornecedores |

### Aquário de parede inteira no escritório: o que falta confirmar

Cálculo e peças em `../documentos_tecnicos/v2/` (v2.3); a v2.1 está substituída. É pré-dimensionamento, por assinar.

| Tema | O que está no modelo | Quem decide |
|---|---|---|
| Parede | Norte, da porta ao canto nascente (2,92 m), do chão ao teto. A poente é maior (3,59 m), mas o aquário ficaria no caminho da porta; as outras duas têm vidro | Dono de obra |
| Peso | Pré-dimensionado na v2.1: 46 kN estimados (4,7 t, com vidro laminado 2×30 mm) e 55 kN de limite. A laje de 0,25 m cumpre (21,8 para 34,3 kN·m/m), com reforço local por precaução. A primeira estimativa, 2,8 t, contava pouco vidro | Engenheiro de estruturas |
| Sismo | Força de 24,7 kN: tomba se não for ancorado. Base de aço com 16 varões M12 na laje, sem fixação à parede y = 4,6 | Engenheiro de estruturas |
| Piso radiante | O circuito CR2 passa por baixo. Convém desviá-lo da base do aquário | Projeto de climatização |
| Água e esgoto | A lavandaria fica do outro lado da parede. Falta prever torneira, esgoto e ralo ou tabuleiro para fugas | Projeto de águas e esgotos |
| Eletricidade | A tomada T31 fica dentro do móvel. Falta um circuito próprio com proteção diferencial | Projeto elétrico |
| Humidade | 13 L/dia sem tampa: condensa. Com tampa, 2 L/dia e cerca de 62 % no escritório. A tampa é obrigatória; verificar 60 m³/h na VMC. A boca I04 avança 0,62 m para sul | Projeto de ventilação |
| Vidro | Ordem de grandeza: laminado 2×30 mm recozido ou 2×15 mm termoendurecido, com travessa superior. Espessura e colagem são do fabricante | Fabricante |
| Custo | Não está no orçamento | Proposta do fornecedor |
| Móveis | Sofá-cama na parede poente, secretária debaixo da janela nascente; sai o quadro | Dono de obra |

### Quantidades: modelo face ao mapa

Diferenças que convém rever antes de pedir propostas.

| Artigo | Modelo face ao mapa |
|---|---|
| Betão dos muros de suporte | +59 % |
| Betão de limpeza | +31 % |
| Laje da garagem | +38 % |
| Sapata da lareira | +105 % |
| Estrutura LSF da cobertura | −34 % |
| Estrutura LSF da lareira | −62 % |
| OSB | −43 % |
| Lã mineral | −27 % |
| Reboco | −22 % |
| Conduta Ø160 | −81 % |

O orçamento da aplicação usa as quantidades do mapa, não as do modelo. O ecrã Orçamento 5D mostra as duas lado a lado.

### Interferências

119 encontradas: 8 de gravidade alta, 90 média e 21 baixa. A verificação inclui agora equipamentos contra móveis: há 5 casos por resolver (coletor CL2 com a bancada e a máquina da lavandaria; coletor CR3 com o roupeiro e as prateleiras; ventiloconvector da suite com o roupeiro). Lista em `REPORTS/interferencias.csv` e no ecrã Especialidades. São preliminares, porque os traçados também o são.

### Implantação A (casa 2,4 m mais para norte), 29/12/2026: o que falta confirmar

| Tema | Situação | Quem confirma |
|---|---|---|
| Altitudes | **Por medir.** O lote foi aplanado a partir de um terreno suave (3,6 m de canto a canto), hipótese tirada das fotografias da rua. O EU-DEM aponta para cerca de 10 m: nesse caso os muros chegam a 5 m e muros e terras passam para cerca de 247 000 € | Levantamento topográfico |
| Forma do lote | 50 × 50 m é pressuposto, sem documento | Caderneta predial e levantamento |
| Muros norte e poente | Ficam a 0,50 m do limite. Sapata só para dentro do lote. Escavar ali pede contenção provisória ou acordo com o vizinho; sem preço no mapa (artigo 1.12) | Engenheiro de estruturas, vizinho |
| Muros MS1 e MS2 | Perímetro de 180 m, pré-dimensionados com 2,0 m, por assinar | Engenheiro de estruturas |
| Esgoto até à rua | Com o terreno suave sobram só 3 cm de folga até ao coletor público (hipótese). Pode ser precisa uma bomba, que não está no orçamento | Águas de Coimbra e projetista |
| Afastamentos e muros | Garagem a 7,65 m do limite norte | Arquiteto e câmara |
| Preços novos | A vedação da piscina é estimativa desta plataforma | Fornecedores |
| Envolvente | Atividade do pavilhão vizinho e regras de incêndio por causa do eucaliptal | Câmara |
| Galinheiro | Junto à sebe da rua. Licença, registo dos animais e distância aos vizinhos e à via | Câmara e DGAV |

## Por fazer (TODO.md)

### Terreno e IVA (31/12/2026)
- `../CONTEXTO_CASA.md`: resumo do projeto para outras conversas; atualizar quando mudarem decisões ou custos.

### Deck, churrasco e porta (30/12/2026)
- Validar por engenheiro: vãos novos nas paredes nascente e sul, vento na pérgola com telas descidas (até 50 km/h).
- Pedir orçamentos: telas ZIP transparentes, churrasco, lareira elétrica de exterior.
- Confirmar na câmara se o deck com telas conta como área de construção.

- **Filme parado a pedido (27/12/2026):** não calcular vídeos sem novo pedido. As 2798 imagens 1080p da cozinha antiga foram apagadas a 30/12/2026, a pedido: `SCRIPTS/19_fila_cozinha.sh` calcula o filme do início (4836 imagens). As imagens em 4K e os ZIP ainda são da cozinha antiga.

### Depois dos acabamentos (28/12/2026)

- Refazer os ZIP de `PARTILHAR` (ainda com a cozinha antiga) quando for pedido; `SCRIPTS/15_pacote.py` já leva as escolhas, mas essa parte ainda não foi testada.
- Trocar as estimativas dos acabamentos por propostas reais.

### Concluído a 26/12/2026

- [x] Filme em 1080p, com e sem som, e versão leve
- [x] Filme da construção, com e sem legendas
- [x] 29 imagens em 4K e versões WebP
- [x] Pacotes para enviar, incluindo a versão da família, testados
- [x] Comparações com as referências repetidas
- [x] REPORTS/VALIDACAO_FINAL.md
- [ ] Ouvir a versão com som: só foi verificado o nível
- [ ] Abrir um pacote por duplo clique noutro computador
- [ ] Filme em 4K: dispensado; faz-se com RENDER_WALKTHROUGH_4K.bat

### Decisões do dono de obra e dos projetistas

- [ ] Lareira de quatro faces: cálculo da torre CV1, aparelho, potência, distâncias e preço (CONFLICTS.md, C14)
- [ ] Aquário do escritório: validar com o engenheiro de estruturas e o fabricante; preço (CONFLICTS.md, C15)
- [ ] IVA: confirmar o limite da obra com um contabilista antes de fechar propostas (CONFLICTS.md)
- [ ] Cozinha: validar a viga V7, os pilares e o contraventamento norte; pedir preços (CONFLICTS.md, C16)
- [ ] Garagem 2,0 m mais a norte: confirmar área e afastamentos com o arquiteto e a câmara, e a manobra dos carros
- [x] Duche dos cães e casacos na garagem
- [ ] Lugar da estante e do banco que estavam junto à lareira
- [ ] Despensa: aceitar as prateleiras na parede nascente (C13)
- [ ] Interferências graves (5) e equipamentos contra móveis (5)
- [ ] Levantamento topográfico e estudo geotécnico
- [ ] Atualizar as peças desenhadas v2 com a lareira nova

- [ ] Próximo cálculo da luz: patamar do topo da escada da piscina já alongado na fonte (junta de 5 cm); rever capeamento em degraus do muro norte

### Quintal: implantação A aplicada em 29/12/2026. Falta o levantamento topográfico para fixar níveis e muros
(notas anteriores)
- `DOCUMENTATION/propostas/quintal.*`: piscina 8,6 m mais para sul e vedada; canil junto ao acesso (1, recomendada) ou no fundo (2). Depois do sim: `_src/lote.py`, `base.PISCINA`, instalações do lote, medições, exterior 3D, visita.
- Prazo: 66 semanas; sem a espera do aterro (10 semanas) o CPM dá 56; com instalações logo após a estrutura e caixilharia encomendada por desenho, 52. Por decidir com geotecnia e empreiteiro.
- **Decidido 28/12/2026:** proposta 1 do quintal (canil junto à entrada dos carros, piscina recuada e vedada). Falta decidir a implantação da casa (`propostas/implantacao.*`): A = casa igual, 2,4 m para norte; B = casa espelhada, garagem virada à rua, 5 m para norte. Só depois mexer em `lote.py` e no exterior.
- **Decidido 28/12/2026:** implantação A (casa igual, 2,4 m para norte) com o canil junto ao acesso. Pedido novo: terreno mais uniforme, sem grandes inclinações. Três hipóteses em `propostas/terreno.*` (contas em `terreno.py` e `terreno_contas.py`; muros a 292 €/m² do mapa, a crescer com a altura acima de 2,8 m; terra importada a 12 €/m³ e sobrante a 8 €/m³, hipóteses): 1 = um nível, cerca de 247 000 €; 2 = dois níveis, 195 000 €; 3 = zonas planas e taludes, 94 000 €; previsto hoje 46 000 €. À espera da escolha; só depois mexer em `lote.py`, `base.py`, estrutura dos muros, esgotos e exterior 3D.

## Progresso (PROGRESS.md)

### 2026-12-31 (00:20) — A correr

- Luz da visita (`SCRIPTS/17_visita.sh`) com focos novos, cobertura do churrasco, sala sem candeeiro e torre LG. Depois: 09, build, testes, fotografias das paredes e `TESTS/noite.mjs`; abrir a visita. Fotografias 4K continuam paradas a pedido; todas as de interior ficam desatualizadas.

### 2026-12-30 (22:30) — Churrasco coberto e painéis em nogueira
- Cobertura metálica de uma água (5°, 21 m²) sobre o churrasco, com 4 pilares próprios e chaminé até +4,10. Definição em `_src/v2/base.py` (`COBC`), cálculo MC1, artigo 17.9. Total 752 465 € sem IVA.
- Painéis de parede em nogueira (escolha do dono de obra gravada às 22:22).
- A correr: luz da visita (`SCRIPTS/17_visita.sh`). No fim: 09, build, testes e abrir a visita.
- Candeeiro de pé da sala retirado. Lavandaria com a torre LG WashTower bege da família (0,60 × 0,66 × 1,655 m, canto nascente) e bancada de 1,70 m com tanque. Código exato do modelo e número de fichas por confirmar.
- Em `RENDERS/fotos_novas`, apagar antes de recomeçar as que mostram a sala ou a lavandaria: 01_1, 01_2, 02_*, 14_5, 26_* e 05 a 07.
- **Fotografias 4K paradas a pedido do dono de obra (30/12): não recomeçar sem ele pedir.** As que já estão em `RENDERS/fotos_novas` servem; o comando de `fotos.py` faz só as que faltam (133 no total). `RENDERS/fotos_divisoes` continua com as 115 antigas.

### 2026-12-30 (noite) — Deck fechável, churrasco, porta da lavandaria, janela, sofá em L
Feito em fontes, desenhos, cálculos, mapa (obra 746 194 € sem IVA, preços novos estimados) e modelo. A correr: luz da visita (`SCRIPTS/17_visita.sh`) e fotografias em `RENDERS/fotos_novas` (133), que substituem `RENDERS/fotos_divisoes`; as antigas vão para `RENDERS/fotos_divisoes_antes`. Depois da luz: `09_acabamentos.py`, `npm run build`, testes, interruptor "Fechar o deck (inverno)" na visita.

### 2026-12-30 — Arrumo da escada e proposta da pérgola
Arrumo debaixo da escada feito nas fontes, desenhos, mapa (+1 150 €, estimado; obra 707 371 €) e modelo; luz da visita a recalcular (`SCRIPTS/17_visita.sh`), depois `09_acabamentos.py`, `npm run build` e testes. Pérgola fechável: proposta apresentada, à espera de resposta (`DOCUMENTATION/propostas/pergola_3d.py`), nada mudado no projeto.

### 2026-12-30 — Fotografias por divisão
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

### 2026-12-29 (noite): pontos do projeto de instalações na visita

- Luzes, tomadas, comandos, rede, sensores e bocas da VMC (272 peças) vêm todos de `_src/v2/instalacoes_resumo.json` por `../preview3d/_src/pontos3d.py`. Nunca pôr pontos à mão em `mobiliar.py`. Não modelados: motores de estores encastrados e ligações diretas de eletrodomésticos.
- As cinco couretes do projeto (CT1 a CT5) passaram a existir no 3D (`geometria.py`).
- Tijolo interior: só na lareira, como no projeto. Saiu das paredes da vidraça e do configurador.
- I.S. do r/c corrigida (estava espelhada); dois pendentes do hall acrescentados; quatro globos fora do projeto retirados.
- Projeto elétrico: candeeiros de madeira com ponto de luz próprio; iluminação da sala passou para a fase L1. Orçamento 706 221 € (mais 68 €). Interferências: 5 altas, 99 médias, 22 baixas.
- `EXP` de garagem, lavandaria, despensa, rouparia, closet e corredor reduzido. Intensidades acertadas a olho.
- Testes: motor 18/18, visita 20/20, aplicação 16/16, aquário 4/4, logística e percurso do jardim certos. `TESTS/vistas_pontos.mjs` fotografa os pontos.
- Depois de mexer em `geometria.py`, correr `python -X utf8 geometria.py` (gera `casa.json`) antes de `principal.py`; sem isso o 3D fica com as paredes antigas.
- Antes: `../arquivo_antes_pontos_eletricos/`.

### 2026-12-29: visita com luz de maior resolução

- Luz recalculada a 8192 pontos (63 min), equilíbrio de cor interior menos alaranjado (`WBq`, `WBd` em `motor.js`), árvores próximas com folhas mais finas, relva e ponta da sebe corrigidas.
- Testes: motor 18/18, visita 20/20, aplicação 16/16, aquário 4/4, logística certo, percurso do jardim certo. Carrega em cerca de 4,5 s e corre a 180 fps nesta máquina.
- Resolvido no mesmo dia: base do tijolo da garagem (fresta de 8 mm fechada com remate, `exterior3d.py`); relva sem filas (mais variantes, rodadas, densidade uniforme, sem passar das juntas); corredor e passadiço com os 7 focos do projeto elétrico (antes 5) e intensidade acertada a olho. `frestas.py`: 2 raios (limite 2). Falta: 0,002 m² sobrepostos no lambril (x 16,85). `EXP` em `motor.js` são passos de exposição (2^x); avaliar o passadiço à altura dos olhos, não por `vistas_divisoes`.
- Versão anterior guardada em `../arquivo_antes_qualidade/`. Comparação: `SCREENSHOTS/ad0_*` e `ad1_*`.

### 28/12/2026: acabamentos e paredes da visita

Paredes limpas (faces escondidas retiradas, luz recalculada e alisada por superfície com `BLENDER/visita/_src/alisa.py`). 980 acabamentos em 43 grupos, por divisão, com preço estimado no Orçamento 5D. Escolhas guardadas em `PROJECT_DATABASE/escolhas.json` e exportáveis.

### Retomar

Não há cálculos pendentes. O que falta decidir está em [TODO.md](TODO.md).

### 28/12/2026 (noite): mobília da família e parede alta da entrada
- Mesa, 6 cadeiras, cristaleira e cómoda publicadas; motor, visita, app e aquário sem falhas.
- `frestas.py` tinha sido substituído pelo próprio resultado: os "0 buracos" anteriores não eram válidos. Reposto e corrido.
- Corrigido: chapa dos telhados da garagem e da entrada à face da parede do hall (x 5,55 -> 5,45) e ranhura de 5 cm por cima do friso. Cozedura em curso; depois: frestas, coplanares, fotografias, testes, `npm run build`.
- Correr `geometria.py` antes de `principal.py` quando a geometria muda (gera `casa.json`).

### 29/12/2026: implantação A
- Fontes, documentos, modelo técnico e orçamento feitos. Visita publicada com quintal, pomar e galinheiro; testes sem falhas. Por afinar: capeamento em degraus do muro norte e mancha de relva mais clara junto à escada da piscina.

### 29/12/2026: lote num só nível
- Visita publicada com o jardim plano. Testes: motor 18, visita 20, aplicação 16, aquário 4, logística; percurso a pé (`TESTS/percurso_jardim.mjs`) sem falhas. Por afinar: topo preto da sebe junto ao acesso.

## Histórico de alterações (CHANGELOG.md)

### 2026-12-31 (00:20) — Iluminação redimensionada

- `_src/v2/eletrica.py`: 107 pontos de luz interiores (eram 83), luminárias com W e lm por tipo (`pot`), lux por divisão (`lux`, `LUX`); o gerador para se alguma divisão ficar abaixo do pretendido. 3 circuitos de iluminação novos.
- Total 754 358 € sem IVA. Cópia anterior em `../arquivo_antes_iluminacao/`.
- A lux é estimada pelo método dos lúmenes; confirmar com o fornecedor.

### 2026-12-30 (23:50) — Luz da noite por foco

- A visita usava uma só luz no centro de cada divisão. Usa agora os 82 pontos de luz do projeto, na posição real, com a força equilibrada por divisão.
- Estufa deixou de brilhar a branco à noite.
- Candeeiro de pé retirado da sala; torre LG bege na lavandaria.

### 2026-12-30 — Churrasco coberto
Cobertura metálica com pilares próprios, chaminé prolongada, dois focos, artigo 17.9 e cálculo MC1.

### 2026-12-30 (noite) — Deck fechável, churrasco, porta da lavandaria, janela, sofá em L
- `base.py`: porta da lavandaria (c=17,0), janela da I.S. dos quartos, `DECK`, `CHURR`, `TELAS`, sofá em L e consola. `lote.py`: compostores e C2 afastados.
- `exterior3d.churrasco()`, `fogo_ext()`, `mob_ext()`; `moveis3d.sofa_canto()`; `casa3d.py`: caixas das telas. Visita: `telas()` em `motor.js`, dados em `public/dados/pergola.json` (escrito por `08_postos.py`).
- Acabamentos: grupo novo `frisos`, separado de `lambril`. Escolhas sem `v: 2` herdam a madeira do lambrim ou do rodapé (`comFrisos` na app, mesma regra em `acabar.py`).
- Fotografias: opção `telas=1` e grupos 24 a 27 em `vistas.py`.
- Mapa: linhas novas sempre no fim do capítulo, senão a numeração dos artigos muda e `02_modelo.py` falha.
- Cópia de segurança: `../arquivo_antes_porta_lavandaria/`.

### 2026-12-30 — Arrumo da escada e proposta da pérgola
`base.ARRUMO`, `casa3d.arrumo()`: porta 0,90×1,98 em y = 0,67. `acabar.py` aceita ACABAMENTOS=<ficheiro>. Cópia de segurança: `../arquivo_antes_arrumo_escada/`.

### 2026-12-30 — Fotografias por divisão
`BLENDER/fotos/`: fotografias Cycles com os acabamentos escolhidos na app. Prado do vizinho escurecido e sem brilho só nas vistas dos quartos 2 e 3 (parecia neve).

### 2026-12-29 (noite): pontos do projeto de instalações na visita

- Luzes, tomadas, comandos, rede, sensores e bocas da VMC (272 peças) vêm todos de `_src/v2/instalacoes_resumo.json` por `../preview3d/_src/pontos3d.py`. Nunca pôr pontos à mão em `mobiliar.py`. Não modelados: motores de estores encastrados e ligações diretas de eletrodomésticos.
- As cinco couretes do projeto (CT1 a CT5) passaram a existir no 3D (`geometria.py`).
- Tijolo interior: só na lareira, como no projeto. Saiu das paredes da vidraça e do configurador.
- I.S. do r/c corrigida (estava espelhada); dois pendentes do hall acrescentados; quatro globos fora do projeto retirados.
- Projeto elétrico: candeeiros de madeira com ponto de luz próprio; iluminação da sala passou para a fase L1. Orçamento 706 221 € (mais 68 €). Interferências: 5 altas, 99 médias, 22 baixas.
- `EXP` de garagem, lavandaria, despensa, rouparia, closet e corredor reduzido. Intensidades acertadas a olho.
- Testes: motor 18/18, visita 20/20, aplicação 16/16, aquário 4/4, logística e percurso do jardim certos. `TESTS/vistas_pontos.mjs` fotografa os pontos.
- Depois de mexer em `geometria.py`, correr `python -X utf8 geometria.py` (gera `casa.json`) antes de `principal.py`; sem isso o 3D fica com as paredes antigas.
- Antes: `../arquivo_antes_pontos_eletricos/`.

### 2026-12-29: visita com luz de maior resolução

- Luz recalculada a 8192 pontos (63 min), equilíbrio de cor interior menos alaranjado (`WBq`, `WBd` em `motor.js`), árvores próximas com folhas mais finas, relva e ponta da sebe corrigidas.
- Testes: motor 18/18, visita 20/20, aplicação 16/16, aquário 4/4, logística certo, percurso do jardim certo. Carrega em cerca de 4,5 s e corre a 180 fps nesta máquina.
- Resolvido no mesmo dia: base do tijolo da garagem (fresta de 8 mm fechada com remate, `exterior3d.py`); relva sem filas (mais variantes, rodadas, densidade uniforme, sem passar das juntas); corredor e passadiço com os 7 focos do projeto elétrico (antes 5) e intensidade acertada a olho. `frestas.py`: 2 raios (limite 2). Falta: 0,002 m² sobrepostos no lambril (x 16,85). `EXP` em `motor.js` são passos de exposição (2^x); avaliar o passadiço à altura dos olhos, não por `vistas_divisoes`.
- Versão anterior guardada em `../arquivo_antes_qualidade/`. Comparação: `SCREENSHOTS/ad0_*` e `ad1_*`.

### 29/12/2026: lote todo num só nível

- Jardim, piscina, horta, canil, estufa e pomar ficam todos à mesma cota (0,20 m abaixo do piso da casa). Saem a escada da piscina e a guarda do relvado; a piscina mantém a posição, a vedação e o portão.
- Terreno natural: passa a hipótese suave (4,5 % e 2,7 %, 3,6 m de canto a canto), tirada das fotografias da rua. Antes: EU-DEM (10 m). Nenhuma das duas foi medida.
- Muros no perímetro, 180 m, até 2,0 m (MS1 e MS2 redimensionados). Orçamento: 706 154 € (mais 29 389 €).
- 3D: vala de 40 cm junto à parede poente fechada, topo dos muros contínuo, relva até às bordas. Cópia anterior em `arquivo_antes_terreno_plano/`.

### 29/12/2026: galinheiro e saída da macieira Reineta

- Galinheiro para 6 poedeiras na faixa livre do pomar, junto à sebe da rua: casota de 2,0 × 1,5 m e parque de 45,6 m². Artigo F2.10 (2 600 €, estimativa). Fase 2: 81 392 €.
- Sai a macieira Reineta; a Fuji passa para junto da Gala. Pomar com 18 árvores.

### 29/12/2026: pomar escolhido pela família

- De 26 para 19 árvores: 4 laranjeiras, limoeiro, lima caviar, tangerineira, tangor, nespereira, 2 figueiras, 2 nashis, 3 macieiras, cerejeira, 2 ameixeiras. Latada só com kiwi amarelo. Framboesa, mirtilo, amora e morango já estavam na horta e ficam.
- Saem: abacate, romã, dióspiro, marmelo, damasco, pêssego, nectarina, feijoa, noz e uva de mesa.
- Entram por polinização (a confirmar no viveiro): macieira Fuji e ameixeira Rainha Cláudia de Oullins.

### 29/12/2026: implantação A e quintal novo

- Casa igual, 2,4 m mais para norte no lote (a casa mantém as coordenadas; o lote desliza para sul). Acesso dos carros com 3,5 m; canil junto a ele; relvado plano de 18 × 8 m; piscina a 17,6 m da casa, vedada e com portão; escada de 14 degraus; estufa e horta em plataformas planas.
- Alterado em `_src/lote.py`, `base.py`, instalações, estruturas (MS1, MS2), desenhos, medições, `exterior3d.py`, SCRIPTS 02, 06 e 08, `terreno.ts`, Logística e visita.
- Tubos de queda TP2 e TP3 desviados dos maciços da pérgola: interferências graves passam de 8 para 5.
- Orçamento: 676 765 € (mais 14 939 €). Fase 2: 78 908 €, já com o pomar novo. Cópia anterior em `arquivo_antes_implantacao_A/`.

### 28/12/2026: casa de banho da suite e parede da entrada

- Sai a banheira; duche de 2,19 × 1,10 m com dois chuveiros, bidé ao lado da sanita. Alterado em `base.py`, instalações, desenhos, medições (preço por rever), `mobiliar.py` (`bide`, `duche_duplo`) e visita. Rodapés de madeira retirados de dentro dos três duches.
- Parede alta da entrada: chapa dos telhados recuada para dentro da parede e ranhura fechada.
- Orçamento: 661 826 € (mais 9 €, comprimentos de tubo).

### 28/12/2026: mesa de jantar comprida e menos travertino

- Mesa de jantar: passa de redonda (1,50 m) a comprida, 2,20 × 1,00 m, 3 lugares de cada lado, paralela à vidraça; candeeiro comprido por cima. Alterada em `base.py` (`mesa_j`), desenhos, relatórios, `wright.mesa_comprida` e `mobiliar.py`.
- A mesa e as cadeiras são as existentes, modeladas por fotografia (`wright.mesa_familia`, `cadeira_familia`): mogno, cantos cortados, filetes, assento dourado. Pernas e medidas (2,20 × 1,00 m) por confirmar. Opção nova de madeira «Mogno escuro».
- Cristaleira (1,30 × 0,42 × 2,1 m, no lugar do louceiro) e cómoda (1,60 × 0,42 × 0,80 m, no lugar do aparador), também da família, sem fotografia: desenho e medidas por confirmar. Mesas de centro, móveis de televisão e mesas de cabeceira com os mesmos filetes; madeira dos móveis em mogno.
- Travertino: sai da bancada (quartzo compacto branco) e dos parapeitos (chapa lacada preta) nas escolhas do dono de obra; nas casas de banho entra em placas nas paredes (opção nova `pl_travertino`) e fica nos tampos. Poros mais discretos.
- Os dois estilos prontos seguem a mesma regra na cozinha e nas casas de banho. Cópia anterior em `../arquivo_antes_mesa/`.

### 28/12/2026: interiores Prairie contemporâneos

- Novo `../preview3d/_src/wright.py`: painéis em tábuas horizontais, friso corrido à altura das portas, molduras de teto, candeeiros em caixa de madeira e papel, cadeiras de costas altas, tapetes e painéis de vidro geométricos. Desenho próprio; proposta de decoração, fora do orçamento da obra.
- Lareira com três faixas de travertino (`BLENDER/scripts/correcoes.py`).
- Materiais: estilos de interior com um clique (`estilos` em `acabamentos.json`, definidos em `SCRIPTS/09_acabamentos.py`). As escolhas anteriores ficam como alternativa.
- Visita: `cozer.py` parte as paredes no limite de cada divisão (`corta`) e fecha a junta com o teto (`sobe`).
- Cópia de tudo antes desta alteração: `../arquivo_antes_wright/`.

### 2026-12-28 · Paredes e remates da visita, segunda ronda

- Rodapés param no aro das portas; batentes em todas as portas; soleiras de soalho no piso 1; tetos e chãos separados por divisão; interior do portão da garagem em branco.
- `alisa.py` (ruído da luz), `arestas()` e `escondidas()` em `cozer.py`: arestas e topos de portas deixam de ficar pretos.
- `BLENDER/scripts/coplanares.py corrige`: separa peças no mesmo plano (o aro do portão tremia com a parede). Corre dentro de `17_visita.sh`.
- Teto de madeira da sala e do passadiço com um só reflexo; espelhos e metais acompanham a luz acesa nas divisões sem janela.
- `http://127.0.0.1:5200/#visita` abre logo a visita virtual.
- Verificação: 84 fotografias (`TESTS/vistas_divisoes.mjs`), `frestas.py`, `sobrepostas.py`, `coplanares.py`.

### 28/12/2026: remates da entrada e luz entre divisões

- Fechadas duas frestas de 10 cm: topo da parede Norte da entrada e topo da vidraça da sala (`geometria.py`).
- Painéis da entrada e do hall alinhados e fechados contra o teto; testa do teto falso nas passagens (`mobiliar.py`, `geometria.py`).
- Retirado o rodapé do piso 1 que corria a meio das paredes dos vazios (`casa3d.py`).
- Visita: a luz das divisões já não atravessa paredes nem depende do sentido do olhar (`materiais.js`, `motor.js`).
- Novos testes: `BLENDER/scripts/frestas.py` (varre a casa à procura de frestas) e `TESTS/vistas_cantos.mjs` (fotografa os cantos altos).
- Versões anteriores em `../arquivo_antes_remates/`.

### 28/12/2026: acabamentos

- Visita virtual: paredes refeitas. Faces duplicadas e cortes escondidos retirados, faces soldadas e luz calculada com 3072 amostras no interior. O tijolo deixou de aparecer por dentro, por cima das janelas dos quartos.
- Configurador: 43 grupos e 980 opções (antes 14 grupos), com amostra visual, filtro por tipo e, nos pavimentos, paredes e tetos, escolha para a casa toda ou para uma só divisão.
- 119 texturas novas em `TEXTURES/acabamentos` (`SCRIPTS/20_texturas_acabamentos.py`), à escala real. As de terceiros são CC0.
- Preços: cada opção tem uma diferença estimada para o projeto, que entra no Orçamento 5D como linha própria. O mobiliário fica à parte. Quem usa pode escrever o valor real.
- Memória: as escolhas gravam-se sozinhas em `PROJECT_DATABASE/escolhas.json` e no navegador. Podem ser guardadas e abertas em ficheiro, e os pacotes para enviar abrem com elas.

### 27/12/2026: revisão v2.3, cozinha maior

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

### 27/12/2026 — bancada maior, duche do cão e casacos na garagem
- Cozinha: bancada nascente de 1,60 m para 2,89 m; frigorífico na parede norte; fornos numa só coluna.
- Garagem: duche do cão 0,90 × 0,90 m, banco de 1,70 m com cabides; chão em betão liso.
- Visita: a lista de divisões (`zonas.json`) passou a ser gerada em `SCRIPTS/17_visita.sh`; estava desatualizada e impedia a visita de abrir. Divisões sem janela abrem com luz acesa. Travessas das cadeiras corrigidas. `SCRIPTS/17b_visita_geometria.sh` reexporta só a geometria.

### 27/12/2026: revisão v2.2

- Cozinha e jantar passam a duas divisões, como na Mainça, versão B. A cozinha fica a norte, no lugar do mudroom, com bancada em L e ilha; o jantar fica a sul, com mesa redonda.
- Parede resistente nova em y = 4,34 com verga HEA 120 (V6) sobre a passagem de 1,80 m.
- Porta da rua da cozinha passa a envidraçada. Sai o mudroom; o banco com cabides e o duche dos cães passam para o topo sul da garagem.
- Mais bancada: o frio passa para junto da porta da garagem, os fornos ficam numa coluna e a bancada nascente cresce de 1,60 para 2,89 m.
- Janela do escritório com 2,20 m (y 5,60 a 7,80), afastada do aquário.
- Atualizadas todas as fontes: `_src/v2`, `documentos_tecnicos/v2`, `preview3d` e este gémeo digital. O aquário entra nas peças v2. Versões anteriores em `../arquivo_v2_antes_cozinha/`.

### 26/12/2026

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

#### Corrigido

- Camiões e gruas em cima da horta, de muros e uns dos outros: o estaleiro respeita o terreno e a fase da obra.
- Prateleiras da despensa no lugar do armário técnico.

- Modelo BIM rodado no visualizador.
- Fórmulas do Excel com sinal de igual a dobrar.
- Câmara presa à última interferência ao mudar de ecrã.
- Controlos do tempo por baixo do painel em ecrãs de 1024 px.

## Validação da geometria (GEOMETRY_VALIDATION.md)

Gerada por `SCRIPTS/06_validar.py` em 31/12/2026. **76 de 78 verificações dentro da tolerância.**

O modelo é cortado a 1,50 m do piso e comparado com as paredes dos DXF em vigor. 

Imagens: `SCREENSHOTS/validacao_planta_rc.png` e `SCREENSHOTS/validacao_planta_p1.png`.

| Grupo | Verificação | Desenho | Modelo | Diferença | Tolerância | Un. | Resultado |
|---|---|---|---|---|---|---|---|
| Paredes | Concordância da planta de paredes, r/c (interseção / desenho) | 100,000 | 89,148 | -10,852 | 6,000 | % | **FORA** |
| Contorno | Face exterior poente, r/c | -1,550 | -1,578 | -0,028 | 0,030 | m | OK |
| Contorno | Face exterior norte, r/c | -8,950 | -8,978 | -0,028 | 0,030 | m | OK |
| Contorno | Face exterior nascente, r/c | 17,150 | 17,178 | 0,028 | 0,030 | m | OK |
| Contorno | Face exterior sul, r/c | 8,550 | 8,578 | 0,028 | 0,030 | m | OK |
| Áreas | Área pela convenção do projeto: Despensa (r/c) | 8,000 | 8,003 | 0,003 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Hall (r/c) | 22,570 | 22,566 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Corr. (r/c) | 7,530 | 7,526 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: I.S. (r/c) | 6,150 | 6,150 | 0,000 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Lavandaria (r/c) | 4,660 | 4,662 | 0,002 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Cozinha (r/c) | 24,380 | 24,382 | 0,002 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Jantar (r/c) | 25,530 | 25,531 | 0,001 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Jantar, recanto (r/c) | 2,000 | 2,001 | 0,001 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Sala (pé-direito duplo) (r/c) | 33,570 | 33,574 | 0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Escritório / quarto (r/c) | 15,750 | 15,750 | 0,000 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Garagem 2 carros (r/c) | 44,620 | 44,622 | 0,002 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Entrada (r/c) | 14,730 | 14,726 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Terraço coberto (pérgola) (r/c) | 64,800 | 62,222 | -2,578 | 0,020 | m² | **FORA** |
| Áreas | Área pela convenção do projeto: Garagem, recanto (r/c) | 4,210 | 4,211 | 0,001 | 0,020 | m² | OK |
| Paredes | Concordância da planta de paredes, piso 1 (interseção / desenho) | 100,000 | 95,326 | -4,674 | 6,000 | % | OK |
| Contorno | Face exterior poente, piso 1 | -1,150 | -1,166 | -0,016 | 0,030 | m | OK |
| Contorno | Face exterior norte, piso 1 | -0,150 | -0,166 | -0,016 | 0,030 | m | OK |
| Contorno | Face exterior nascente, piso 1 | 17,150 | 17,166 | 0,016 | 0,030 | m | OK |
| Contorno | Face exterior sul, piso 1 | 8,550 | 8,566 | 0,016 | 0,030 | m | OK |
| Áreas | Área pela convenção do projeto: Quarto 2 (piso 1) | 16,650 | 16,646 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Quarto 3 (piso 1) | 16,650 | 16,646 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Roup. (piso 1) | 3,150 | 3,146 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Corr. + armário (piso 1) | 8,620 | 8,618 | -0,002 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: I.S. (piso 1) | 6,570 | 6,566 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Passadiço (piso 1) | 12,250 | 12,246 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Closet (piso 1) | 7,290 | 7,294 | 0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: I.S. suite (piso 1) | 8,850 | 8,846 | -0,004 | 0,020 | m² | OK |
| Áreas | Área pela convenção do projeto: Suite principal (piso 1) | 18,320 | 18,318 | -0,002 | 0,020 | m² | OK |
| Cotas | Piso acabado do r/c | 0,000 | 0,000 | 0,000 | 0,035 | m | OK |
| Cotas | Piso acabado do piso 1 | 3,000 | 3,000 | 0,000 | 0,035 | m | OK |
| Cotas | Teto corrente do r/c | 2,600 | 2,600 | 0,000 | 0,035 | m | OK |
| Cotas | Teto técnico | 2,400 | 2,400 | 0,000 | 0,035 | m | OK |
| Cotas | Teto do piso 1 | 5,650 | 5,650 | 0,000 | 0,035 | m | OK |
| Cotas | Cumeeira (chapa) | 7,690 | 7,687 | -0,003 | 0,035 | m | OK |
| Cotas | Topo da vidraça da sala | 5,400 | 5,400 | 0,000 | 0,035 | m | OK |
| Cotas | Topo da chaminé | 8,500 | 8,500 | 0,000 | 0,035 | m | OK |
| Vãos | Vidraça jantar: início | -0,400 | -0,400 | -0,000 | 0,020 | m | OK |
| Vãos | Vidraça jantar: fim | 5,000 | 5,000 | 0,000 | 0,020 | m | OK |
| Vãos | Vidraça sala (pé-direito duplo): início | 6,000 | 6,000 | 0,000 | 0,020 | m | OK |
| Vãos | Vidraça sala (pé-direito duplo): fim | 12,200 | 12,200 | 0,000 | 0,020 | m | OK |
| Vãos | Vidraça escritório: início | 13,000 | 13,000 | 0,000 | 0,020 | m | OK |
| Vãos | Vidraça escritório: fim | 16,600 | 16,600 | 0,000 | 0,020 | m | OK |
| Vãos | Janela jantar: início | 4,400 | 4,400 | -0,000 | 0,020 | m | OK |
| Vãos | Janela jantar: fim | 7,400 | 7,400 | 0,000 | 0,020 | m | OK |
| Vãos | Janela escritório: início | 5,600 | 5,600 | -0,000 | 0,020 | m | OK |
| Vãos | Janela escritório: fim | 7,800 | 7,800 | 0,000 | 0,020 | m | OK |
| Vãos | Janela I.S. r/c: início | 14,800 | 14,800 | 0,000 | 0,020 | m | OK |
| Vãos | Janela I.S. r/c: fim | 16,400 | 16,400 | -0,000 | 0,020 | m | OK |
| Vãos | Porta de entrada: início | 8,200 | 8,150 | -0,050 | 0,060 | m | OK |
| Vãos | Porta de entrada: fim | 9,400 | 9,450 | 0,050 | 0,060 | m | OK |
| Vãos | Janela cozinha: início | 1,000 | 1,000 | 0,000 | 0,020 | m | OK |
| Vãos | Janela cozinha: fim | 3,400 | 3,400 | 0,000 | 0,020 | m | OK |
| Vãos | Porta envidraçada da lavandaria: início | 2,750 | 2,700 | -0,050 | 0,060 | m | OK |
| Vãos | Porta envidraçada da lavandaria: fim | 3,600 | 3,650 | 0,050 | 0,060 | m | OK |
| Vãos | Vidraça quarto 3: início | -0,600 | -0,600 | -0,000 | 0,020 | m | OK |
| Vãos | Vidraça quarto 3: fim | 2,800 | 2,800 | 0,000 | 0,020 | m | OK |
| Vãos | Vidraça suite: início | 13,000 | 13,000 | 0,000 | 0,020 | m | OK |
| Vãos | Vidraça suite: fim | 16,600 | 16,600 | 0,000 | 0,020 | m | OK |
| Vãos | Janela quarto 2: início | 1,000 | 1,000 | 0,000 | 0,020 | m | OK |
| Vãos | Janela quarto 2: fim | 3,400 | 3,400 | 0,000 | 0,020 | m | OK |
| Vãos | Janela quarto 3: início | 5,000 | 5,000 | 0,000 | 0,020 | m | OK |
| Vãos | Janela quarto 3: fim | 7,600 | 7,600 | 0,000 | 0,020 | m | OK |
| Vãos | Janela suite: início | 5,000 | 5,000 | 0,000 | 0,020 | m | OK |
| Vãos | Janela suite: fim | 7,800 | 7,800 | 0,000 | 0,020 | m | OK |
| Vãos | Janela I.S. suite: início | 15,000 | 15,000 | 0,000 | 0,020 | m | OK |
| Vãos | Janela I.S. suite: fim | 16,400 | 16,400 | -0,000 | 0,020 | m | OK |
| Vãos | Janela I.S. quartos: início | 3,600 | 3,600 | -0,000 | 0,020 | m | OK |
| Vãos | Janela I.S. quartos: fim | 4,600 | 4,600 | 0,000 | 0,020 | m | OK |
| Escada | Espelho (3,00 m / 17) | 0,176 | 0,176 | 0,000 | 0,001 | m | OK |
| Escada | Largura do 2.º lanço | 1,100 | 1,100 | -0,000 | 0,010 | m | OK |
| Implantação | Área do lote | 2500,000 | 2500,000 | 0,000 | 1,000 | m² | OK |
| Implantação | Afastamento Nascente do corpo ao limite | 18,850 | 18,850 | 0,000 | 0,010 | m | OK |
| Implantação | Afastamento Sul ao limite | 24,850 | 24,850 | -0,000 | 0,010 | m | OK |

### Área entre faces acabadas

O projeto calcula a área útil descontando 0,12 m em cada direção, também nas divisões com paredes exteriores de 0,30 m. A área real de pavimento no modelo é menor nesses casos.

| Divisão | Piso | Área do projeto (m²) | Pavimento no modelo (m²) | Diferença |
|---|---|---|---|---|
| Despensa | r/c | 8,000 | 7,784 | -0,216 |
| Hall | r/c | 22,570 | 23,392 | 0,822 |
| Corr. | r/c | 7,530 | 7,375 | -0,155 |
| I.S. | r/c | 6,150 | 5,712 | -0,438 |
| Lavandaria | r/c | 4,660 | 4,493 | -0,167 |
| Cozinha | r/c | 24,380 | 23,311 | -1,069 |
| Jantar | r/c | 25,530 | 24,602 | -0,928 |
| Jantar, recanto | r/c | 2,000 | 2,001 | 0,001 |
| Sala (pé-direito duplo) | r/c | 33,570 | 31,478 | -2,092 |
| Escritório / quarto | r/c | 15,750 | 15,042 | -0,708 |
| Garagem 2 carros | r/c | 44,620 | 42,250 | -2,370 |
| Entrada | r/c | 14,730 | 14,145 | -0,585 |
| Garagem, recanto | r/c | 4,210 | 4,120 | -0,090 |
| Quarto 2 | piso 1 | 16,650 | 15,920 | -0,730 |
| Quarto 3 | piso 1 | 16,650 | 15,920 | -0,730 |
| Roup. | piso 1 | 3,150 | 2,514 | -0,636 |
| Corr. + armário | piso 1 | 8,620 | 8,618 | -0,002 |
| I.S. | piso 1 | 6,570 | 6,104 | -0,466 |
| Passadiço | piso 1 | 12,250 | 13,072 | 0,822 |
| Closet | piso 1 | 7,290 | 6,894 | -0,396 |
| I.S. suite | piso 1 | 8,850 | 8,258 | -0,592 |
| Suite principal | piso 1 | 18,320 | 17,556 | -0,764 |

## Notas técnicas para retomar o trabalho (CLAUDE.md)

Gémeo digital da casa Prairie v2. Interface e relatórios em português europeu. Ler primeiro `PROGRESS.md`, `TODO.md` e `RENDER_STATUS.md`.

### Regras

- Os originais estão na pasta acima e são só de leitura. Tudo o que é novo fica aqui dentro.
- Não misturar outras casas (Neutra, Breuer, Bawa14). Ver `SOURCE_OF_TRUTH.md`.
- **No máximo dois Blender pesados, três por pouco tempo.** Dois já ocupam a placa gráfica a 99 %. Cada instância da cena mestra ocupa cerca de 4,5 GB de RAM; quatro ao mesmo tempo bloquearam a máquina.
- Antes de colocar ou mover mobiliário, usar a skill `revisao-interiores`.

### Coordenadas

- Planta: x para nascente, y para **sul**, z para cima, metros, origem na cota +172,50.
- Blender = (x, −y, z). Three.js = (x, z, y).
- `bim.bin` já vem na ordem do Three.js; as caixas `bb` vêm na ordem da planta.

### Comandos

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
