# Parte 3. Geometria da casa

Metros. x para nascente, y para **sul**, z para cima. Origem no canto noroeste do corpo principal, cota 0 = +172,50. Retângulos: x inicial; y inicial; x final; y final.

## 3.1 Divisões e áreas (fonte: projeto de arquitetura, dados da app)

| Piso | Código | Retângulo | Tipo | Área (m²) | Nome | Piso (código) |
|---|---|---|---|---|---|---|
| r/c | desp | 3,04; 0; 5,6; 3,4 | v | 8,003 | Despensa | rc |
| r/c | hall | 5,6; 0; 12,6; 3,4 | c | 22,566 | Hall | rc |
| r/c | cor | 12,6; 0; 14,4; 4,6 | c | 7,526 | Corr. | rc |
| r/c | iss | 14,4; 0; 17; 2,6 | w | 6,15 | I.S. | rc |
| r/c | arr | 14,4; 2,6; 17; 4,6 | v | 4,662 | Lavandaria | rc |
| r/c | coz | -1; -2; 3,04; 4,34 | s | 24,382 | Cozinha | rc |
| r/c | jan | -1; 4,34; 5,6; 8,4 | s | 25,531 | Jantar | rc |
| r/c | janr | 3,04; 3,4; 5,6; 4,34 | s | 2,001 | Jantar, recanto | rc |
| r/c | sala | 5,6; 3,4; 12,6; 8,4 | s | 33,574 | Sala (pé-direito duplo) | rc |
| r/c | esc | 12,6; 4,6; 17; 8,4 | q | 15,75 | Escritório / quarto | rc |
| r/c | gar | -1,4; -8,8; 5,4; -2 | g | 44,622 | Garagem 2 carros | rc |
| r/c | ent | 5,4; -2,2; 12,6; 0 | c | 14,726 | Entrada | rc |
| r/c | ter | -1; 8,4; 17; 12 | x | 62,222 | Terraço coberto (pérgola) | rc |
| r/c | garr | 3,04; -2; 5,4; 0 | g | 4,211 | Garagem, recanto | rc |
| piso 1 | q2 | -1; 0; 3,2; 4,2 | q | 16,646 | Quarto 2 | p1 |
| piso 1 | q3 | -1; 4,2; 3,2; 8,4 | q | 16,646 | Quarto 3 | p1 |
| piso 1 | roup | 3,2; 0; 5,6; 1,5 | v | 3,146 | Roup. | p1 |
| piso 1 | corw | 3,2; 1,5; 5,6; 5,4 | c | 8,618 | Corr. + armário | p1 |
| piso 1 | isp | 3,2; 5,4; 5,6; 8,4 | w | 6,566 | I.S. | p1 |
| piso 1 | pas | 5,6; 1,5; 12,6; 3,4 | c | 12,246 | Passadiço | p1 |
| piso 1 | vaz | 5,6; 3,4; 12,6; 8,4 | o | 33,574 | Vazio sobre a sala | p1 |
| piso 1 | clo | 12,6; 0; 14,6; 4 | v | 7,294 | Closet | p1 |
| piso 1 | ism | 14,6; 0; 17; 4 | w | 8,846 | I.S. suite | p1 |
| piso 1 | mst | 12,6; 4; 17; 8,4 | q | 18,318 | Suite principal | p1 |

## 3.2 Retângulos usados nos cálculos

| Piso | Divisão | Retângulo | Lados |
|---|---|---|---|
| r/c | Despensa | 3,04; 0; 5,6; 3,4 | 2,56 × 3,4 |
| r/c | Hall | 5,6; 0; 12,6; 3,4 | 7 × 3,4 |
| r/c | Corr. | 12,6; 0; 14,4; 4,6 | 1,8 × 4,6 |
| r/c | I.S. | 14,4; 0; 17; 2,6 | 2,6 × 2,6 |
| r/c | Lavandaria | 14,4; 2,6; 17; 4,6 | 2,6 × 2 |
| r/c | Cozinha | -1; -2; 3,04; 4,34 | 4,04 × 6,34 |
| r/c | Jantar | -1; 4,34; 5,6; 8,4 | 6,6 × 4,06 |
| r/c | Jantar, recanto | 3,04; 3,4; 5,6; 4,34 | 2,56 × 0,94 |
| r/c | Sala (pé-direito duplo) | 5,6; 3,4; 12,6; 8,4 | 7 × 5 |
| r/c | Escritório / quarto | 12,6; 4,6; 17; 8,4 | 4,4 × 3,8 |
| r/c | Garagem 2 carros | -1,4; -8,8; 5,4; -2 | 6,8 × 6,8 |
| r/c | Entrada | 5,4; -2,2; 12,6; 0 | 7,2 × 2,2 |
| r/c | Terraço coberto (pérgola) | -1; 8,4; 17; 12 | 18 × 3,6 |
| r/c | Garagem, recanto | 3,04; -2; 5,4; 0 | 2,36 × 2 |
| piso 1 | Quarto 2 | -1; 0; 3,2; 4,2 | 4,2 × 4,2 |
| piso 1 | Quarto 3 | -1; 4,2; 3,2; 8,4 | 4,2 × 4,2 |
| piso 1 | Roup. | 3,2; 0; 5,6; 1,5 | 2,4 × 1,5 |
| piso 1 | Corr. + armário | 3,2; 1,5; 5,6; 5,4 | 2,4 × 3,9 |
| piso 1 | I.S. | 3,2; 5,4; 5,6; 8,4 | 2,4 × 3 |
| piso 1 | Passadiço | 5,6; 1,5; 12,6; 3,4 | 7 × 1,9 |
| piso 1 | Vazio sobre a sala | 5,6; 3,4; 12,6; 8,4 | 7 × 5 |
| piso 1 | Closet | 12,6; 0; 14,6; 4 | 2 × 4 |
| piso 1 | I.S. suite | 14,6; 0; 17; 4 | 2,4 × 4 |
| piso 1 | Suite principal | 12,6; 4; 17; 8,4 | 4,4 × 4,4 |

## 3.3 Vãos exteriores

| Vão | Piso | Fachada | De | Até | Plano da parede | Peitoril | Padieira | Tipo |
|---|---|---|---|---|---|---|---|---|
| Vidraça jantar | r/c | sul | -0,4 | 5 | 8,4 | 0 | 2,5 | correr |
| Vidraça sala (pé-direito duplo) | r/c | sul | 6 | 12,2 | 8,4 | 0 | 5,4 | fixo+correr |
| Vidraça escritório | r/c | sul | 13 | 16,6 | 8,4 | 0 | 2,5 | correr |
| Janela jantar | r/c | poente | 4,4 | 7,4 | -1 | 1,05 | 2,2 | oscilo |
| Janela escritório | r/c | nascente | 5,6 | 7,8 | 17 | 0,9 | 2,2 | oscilo |
| Janela I.S. r/c | r/c | norte | 14,8 | 16,4 | 0 | 1,4 | 2,2 | oscilo |
| Porta de entrada | r/c | norte | 8,2 | 9,4 | -2,2 | 0 | 2,1 | porta |
| Janela cozinha | r/c | poente | 1 | 3,4 | -1 | 1,05 | 2,2 | oscilo |
| Porta envidraçada da lavandaria | r/c | nascente | 2,75 | 3,6 | 17 | 0 | 2,1 | porta |
| Vidraça quarto 3 | piso 1 | sul | -0,6 | 2,8 | 8,4 | 0 | 2,5 | correr |
| Vidraça suite | piso 1 | sul | 13 | 16,6 | 8,4 | 0 | 2,5 | correr |
| Janela quarto 2 | piso 1 | poente | 1 | 3,4 | -1 | 0,9 | 2,2 | oscilo |
| Janela quarto 3 | piso 1 | poente | 5 | 7,6 | -1 | 0,9 | 2,2 | oscilo |
| Janela suite | piso 1 | nascente | 5 | 7,8 | 17 | 0,9 | 2,2 | oscilo |
| Janela I.S. suite | piso 1 | norte | 15 | 16,4 | 0 | 1,4 | 2,2 | oscilo |
| Janela I.S. quartos | piso 1 | sul | 3,6 | 4,6 | 8,4 | 1,4 | 2,2 | oscilo |

## 3.4 Portas e passagens da planta

Eixo h = parede este-oeste (linha y); v = parede norte-sul (linha x). Tipo d = porta, o = passagem aberta, w = janela, g = vidraça; outros conforme o desenho.

**r/c**

| Tipo | Eixo | Linha | De | Até | Largura |
|---|---|---|---|---|---|
| d | h | -2,2 | 8,2 | 9,4 | 1,2 |
| o | v | 12,6 | 1,65 | 3 | 1,35 |
| d | v | 14,4 | 0,8 | 1,6 | 0,8 |
| d | v | 14,4 | 3 | 3,8 | 0,8 |
| d | h | 4,6 | 12,8 | 13,6 | 0,8 |
| o | h | 3,4 | 5,8 | 12,45 | 6,65 |
| o | v | 5,6 | 4 | 7,6 | 3,6 |
| gd | h | -8,8 | -0,6 | 4,6 | 5,2 |
| w | v | -1,4 | -6,3 | -3,3 | 3 |
| w | v | -1 | 4,4 | 7,4 | 3 |
| w | h | 0 | 14,8 | 16,4 | 1,6 |
| w | v | 17 | 5,6 | 7,8 | 2,2 |
| g | h | 8,4 | -0,4 | 5 | 5,4 |
| g | h | 8,4 | 6 | 12,2 | 6,2 |
| g | h | 8,4 | 13 | 16,6 | 3,6 |
| o | h | 0 | 5,75 | 12,45 | 6,7 |
| o | h | 4,34 | 0,4 | 2,2 | 1,8 |
| o | h | 4,34 | 3,1 | 5,54 | 2,44 |
| d | h | -2 | 1,15 | 2,05 | 0,9 |
| d | v | 3,04 | 1,35 | 2,15 | 0,8 |
| w | v | -1 | 1 | 3,4 | 2,4 |
| d | v | 17 | 2,75 | 3,6 | 0,85 |
| o | h | 0 | -0,85 | 2,89 | 3,74 |
| o | h | -2 | 3,19 | 5,25 | 2,06 |

**piso 1**

| Tipo | Eixo | Linha | De | Até | Largura |
|---|---|---|---|---|---|
| d | v | 3,2 | 2,4 | 3,2 | 0,8 |
| d | v | 3,2 | 4,4 | 5,2 | 0,8 |
| d | h | 5,4 | 4,2 | 5 | 0,8 |
| d | h | 1,5 | 4,2 | 5 | 0,8 |
| o | v | 5,6 | 1,7 | 3,3 | 1,6 |
| d | v | 12,6 | 2 | 2,8 | 0,8 |
| d | v | 14,6 | 1 | 1,8 | 0,8 |
| d | h | 4 | 13 | 13,8 | 0,8 |
| w | v | -1 | 1 | 3,4 | 2,4 |
| w | v | -1 | 5 | 7,6 | 2,6 |
| w | h | 0 | 15 | 16,4 | 1,4 |
| g | h | 8,4 | -0,6 | 2,8 | 3,4 |
| g | h | 8,4 | 6 | 12,2 | 6,2 |
| g | h | 8,4 | 13 | 16,6 | 3,6 |
| w | v | 17 | 5 | 7,8 | 2,8 |
| w | h | 8,4 | 3,6 | 4,6 | 1 |

## 3.5 Mobiliário na planta

**r/c**

| Peça | Retângulo | Medidas |
|---|---|---|
| carro | -0,4; -8,35; 1,6; -3,35 | 2 × 5 |
| carro | 2,4; -8,35; 4,4; -3,35 | 2 × 5 |
| lareira | 8,4; 3,5; 10,5; 4,4 | 2,1 × 0,9 |
| pedra | 8,4; 3,1; 10,5; 3,5 | 2,1 × 0,4 |
| livros | 10,5; 3,6; 11,05; 4,3 | 0,55 × 0,7 |
| banco | 7,4; 3,6; 8,4; 4,2 | 1 × 0,6 |
| banco | 5,72; -1,9; 6,22; 0,6 | 0,5 × 2,5 |
| tapete | 8,05; 4,9; 11,65; 7,2 | 3,6 × 2,3 |
| sofá | 7,35; 4,75; 8,35; 7,95 | 1 × 3,2 |
| chaise | 8,35; 6,95; 10,55; 7,95 | 2,2 × 1 |
| consola | 6,95; 5,25; 7,33; 7,45 | 0,38 × 2,2 |
|  | 8,85; 5,6; 10,15; 6,5 | 1,3 × 0,9 |
| TV | 12,15; 5; 12,54; 7 | 0,39 × 2 |
| mesa 2,20 × 1,00 | 0,9; 5,85; 3,1; 6,85 | 2,2 × 1 |
| aquário | 13,93; 4,66; 16,85; 5,28 | 2,92 × 0,62 |
| sofá-cama | 12,67; 5,83; 13,57; 7,69 | 0,9 × 1,86 |
| secretária | 16,16; 5,67; 16,78; 7,57 | 0,62 × 1,9 |
| duche dos cães | 4,35; -1,05; 5,25; -0,15 | 0,9 × 0,9 |
| bancada e lava-loiça | -0,85; -1,85; -0,25; 4,26 | 0,6 × 6,11 |
| bancada | -0,25; -1,85; 1,05; -1,25 | 1,3 × 0,6 |
| frio | 2,24; -1,85; 2,89; -1,23 | 0,65 × 0,62 |
| fornos | 2,24; -1,23; 2,89; -0,61 | 0,65 × 0,62 |
| armário | 2,54; -0,61; 2,89; 0,01 | 0,35 × 0,62 |
| ilha | 0,8; 0,45; 1,75; 3,25 | 0,95 × 2,8 |
| casacos | 3,19; -1,95; 3,57; -0,25 | 0,38 × 1,7 |
| prateleiras | 3,2; 3; 5,15; 3,34 | 1,95 × 0,34 |
| prateleiras | 5,2; 1,55; 5,54; 2,95 | 0,34 × 1,4 |
| arm_tec | 3,1; 0,15; 5,5; 0,95 | 2,4 × 0,8 |
| cristaleira | 3,64; 3,46; 4,94; 3,88 | 1,3 × 0,42 |
| cómoda | -0,85; 5,55; -0,43; 7,15 | 0,42 × 1,6 |
| máquinas e tanque | 14,475; 3,92; 16,19; 4,53 | 1,72 × 0,61 |
| torre_lav | 16,22; 3,83; 16,82; 4,49 | 0,6 × 0,66 |

**piso 1**

| Peça | Retângulo | Medidas |
|---|---|---|
| cama | 0,4; 0; 1,8; 2 | 1,4 × 2 |
| cama | 0,4; 4,2; 1,8; 6,2 | 1,4 × 2 |
| cama | 12,66; 5,55; 14,95; 7,45 | 2,29 × 1,9 |
| mesa_cab | -0,05; 0,15; 0,38; 0,55 | 0,43 × 0,4 |
| mesa_cab | 1,82; 0,15; 2,25; 0,55 | 0,43 × 0,4 |
| secretária | 0,5; 3,54; 1,9; 4,14 | 1,4 × 0,6 |
| roupeiro | 2,54; 0,15; 3,14; 1,85 | 0,6 × 1,7 |
| mesa_cab | -0,05; 4,26; 0,38; 4,66 | 0,43 × 0,4 |
| mesa_cab | 1,82; 4,26; 2,25; 4,66 | 0,43 × 0,4 |
| secretária | -0,85; 6,4; -0,25; 7,6 | 0,6 × 1,2 |
| roupeiro | 2,54; 6,05; 3,14; 8,05 | 0,6 × 2 |
| mesa_cab | 12,66; 5,05; 13,08; 5,5 | 0,42 × 0,45 |
| mesa_cab | 12,66; 7,5; 13,08; 7,95 | 0,42 × 0,45 |
| móvel TV | 14,85; 4,06; 16,35; 4,44 | 1,5 × 0,38 |
| duche, 2 chuveiros | 14,66; 2,84; 16,85; 3,94 | 2,19 × 1,1 |
| bidé | 14,965; 0,15; 15,335; 0,82 | 0,37 × 0,67 |
| sanita | 15,865; 0,15; 16,235; 0,82 | 0,37 × 0,67 |
| lavatórios | 16,34; 1,05; 16,85; 2,55 | 0,51 × 1,5 |

## 3.6 Paredes, pavimentos e coberturas

**Parede exterior (de dentro para fora)**

| Camada | Espessura (m) | Condutibilidade (W/m·K) | Resistência ao vapor (µ) |
|---|---|---|---|
| 2 × gesso cartonado 12,5 | 0,025 | 0,25 | 8 |
| Caixa técnica 40 mm (ómega) com lã mineral | 0,04 | 0,04 | 1 |
| Barreira de vapor / camada estanque ao ar | 0,0002 | 0,33 | 50000 |
| Montantes C150×50×15×2,0 @0,60 + lã mineral 150 | 0,15 | 0,035 | 1 |
| OSB/3 12 mm (contraventamento) | 0,012 | 0,13 | 50 |
| ETICS EPS grafite 80 mm | 0,08 | 0,031 | 40 |
| Reboco armado 8 mm (piso 1) / plaqueta de tijolo 20 mm (r/c) | 0,008 | 0,7 | 20 |

**Cobertura**

| Camada | Espessura (m) | Condutibilidade (W/m·K) | Resistência ao vapor (µ) |
|---|---|---|---|
| 2 × gesso cartonado 12,5 | 0,025 | 0,25 | 8 |
| Caixa técnica 40 mm | 0,04 | 0,22 | 1 |
| Barreira de vapor / estanque | 0,0002 | 0,33 | 50000 |
| Lã mineral 120 contínua sob o banzo | 0,12 | 0,035 | 1 |
| Lã mineral 200 entre banzos inferiores das asnas | 0,2 | 0,035 | 1 |
| Desvão ventilado + subtelha + OSB 18 + chapa agrafada | 0 | 0,1 | 1 |

**Pavimento térreo**

| Camada | Espessura (m) | Condutibilidade (W/m·K) | Resistência ao vapor (µ) |
|---|---|---|---|
| Soalho carvalho 14 / cerâmico | 0,014 | 0,18 | 50 |
| Betonilha 70 com piso radiante | 0,07 | 1,4 | 50 |
| EPS 30 base do piso radiante | 0,03 | 0,033 | 30 |
| Ensoleiramento betão armado 250 | 0,25 | 2,3 | 100 |
| Membrana de impermeabilização | 0,0015 | 0,4 | 100000 |
| XPS 100 (300 kPa) | 0,1 | 0,035 | 150 |

**Laje do piso 1:** soalho 14; betonilha de anidrite 40 com piso radiante; lã de rocha de impacto 20; OSB 22; vigotas C250 @0,40 (secções no estudo de estabilidade) + lã mineral 100; perfis resilientes; 2 × GC 12,5.

**Vidro:** Ug: 1; g: 0,35; Uw: 1,2; desc: duplo 6+16Ar+44.2 baixo-emissivo de controlo solar, alumínio com corte térmico.

## 3.7 Cotas e elementos principais

- **Escada**: 17 espelhos × 0,176 + 15 cobertores × 0,27 em L (7 + 10 espelhos), patamar de 1,10 × 1,10 m; largura 1,10 m
- **Teto do r/c**: 2,6
- **Teto técnico**: 2,4
- **Piso 1**: 3
- **Teto do piso 1 (cota)**: 5,65
- **Beirado**: 5,9
- **Cumeeira**: 7,69
- **Inclinação (graus)**: 18
- **Avanço do beirado**: 1,3
- **Garagem: retângulos**: -1,4; -8,8; 5,4; -2; 3,04; -2; 5,4; 0
- **Garagem: beirado e cumeeira**: 3; 4,43
- **Entrada**: 5,4; -2,2; 12,6; 0
- **Corpo principal**: -1; 0; 17; 8,4
- **Alargamento norte da cozinha**: -1; -2; 3,04; 0
- **Vazio da sala**: 5,6; 3,4; 12,6; 8,4
- **Pérgola**: -1; 8,4; 17; 12,4
- **Deck**: -1,3; 8,55; 17,3; 13,2; 17,3; 8,55; 19,2; 13,2; 17,15; 2,2; 19,2; 8,55
- **Telas do deck (lado; de; até)**: S; -0,85; 2,21; S; 2,21; 5,42; S; 5,57; 9,045; S; 9,045; 12,52; S; 12,67; 16,85; O; 8,75; 12,25; E; 8,75; 12,25
- **Pilares da fachada sul**: -0,7; 8,4; 5,1; 8,4; 5,8; 8,4; 12,4; 8,4
- **Couretes**
  - **CT1**: 5,35; 7,9; canto SE da I.S. dos quartos; desce no r/c em caixa técnica encostada ao troço cheio da parede x=5,6 (y 7,6–8,2), junto à vidraça do jantar
  - **CT2**: 14,73; 0,3; I.S. suite → I.S. do r/c, prumada direta em x = 14,73
  - **CT3**: 5,02; 0,38; rouparia, por cima do armário técnico: ar novo, rejeição, VMC, águas, piso radiante e cabos; corta 2 vigotas (cabeceiras duplas)
  - **CT4**: 12,81; 3,62; canto SW do closet: insuflação da suite e cabos
  - **CT5**: 14,23; 2,6; corredor/closet: extração da I.S. suite
- **Arrumo sob a escada**: y: 0,67; a: 11,46; b: 12,36; h: 1,98

### Lareira

- **bloco**: 8,4; 3,5; 10,5; 4,4
- **boca**: 1,1; 0,65
- **boca_z**: 0,45
- **pedra_h**: 0,4
- **prof**: 0,55
- **kW**: 8
- **chamine**: 9,5; 3,85
- **ch_int**: 0,2
- **ch_ext**: 0,3
- **ch_topo**: 8,5
- **ar**: 9,75; 3,9; -2,35
- **ar_d**: 0,125
- **peso**: 10
- **pilares**: 8,55; 3,62; 10,35; 3,62; 8,55; 4,28; 10,35; 4,28
- **tipo**: recuperador a lenha fechado e estanque, até 8 kW, com massa de acumulação, ar de combustão exterior e chaminé inox Ø200

### Churrasco

- **piso**: -4,95; 8,55; -1,3; 13,2
- **b**: -4,8; 8,8; -4,05; 12,4
- **fogo**: 10,15; 11,45

### Cobertura do churrasco

- **r**: -5,4; 8,55; -0,86; 13,2
- **z**: 3,035
- **inc**: 5
- **e**: 0,16
- **pil**: -4,8; 8,66; -4,8; 13,06; -2,2; 8,66; -2,2; 13,06
- **cham**: 4,1

### Estrutura (critérios)

- **sistema**: LSF S350GD+Z275; aço laminado S355 nos grandes vãos; ensoleiramento geral C30/37 0,25 m com vigas de bordadura 0,40×0,60
- **vigotas_poente**: x −1,0→5,6: vigotas N–S (segundo y), vãos 3,4 m (y 0–3,4) e 5,0 m (y 3,4–8,4), apoiadas nas paredes y=0, y=3,4 e na verga Sul do jantar; entre x −1,0 e 3,04 o apoio do meio passa para a parede y=4,34 (vãos 4,34 e 4,06 m) e o apoio Norte para a viga V7 (y=0, vão 3,9 m)
- **vigotas_nascente**: x 12,6→17,0: vigotas E–O (segundo x), vão 4,4 m, apoiadas nas paredes x=12,6 e x=17,0
- **passadico**: x 5,6→12,6: vigas de aço E–O em y=1,5 (vão 7,0 m) e y=3,4 (apoiada nas paredes e nos dois pilares escondidos na lareira), piso LSF N–S de 1,9 m entre elas; a escada chega a y=1,5 entre x=11,38 e 12,48
- **entrada**: viga V5 em y=0 (vão 7,0 m) no lugar da parede da frente, sobre P3/P4; corpo da entrada de um piso com cobertura de uma água a 18°; torre de aço CV1 com cruz de Santo André dentro da lareira
- **cobertura**: asnas LSF N–S @0,60, vão 8,4 m entre as fachadas y=0 e y=8,4, quatro águas a 18°, beirado 1,30; sobre a vidraça da sala uma viga E–O de 7,0 m em y=8,4
- **furos**: furos em vigotas Ø ≤ 90 mm a meio da alma, a ≥ 0,375 m dos apoios; proibido furar vigas de aço, montantes das paredes de corte e fitas
- **contraventamento**: OSB/3 12 mm (tipos A a D conforme o quadro das paredes de corte) + pórtico PS na vidraça do jantar + fitas S350 em X nos painéis de corte; DCL q = 1,5; diafragmas em OSB

### Instalações (critérios)

- **casa_tecnica**: armário técnico na despensa, encostado à parede y=0 (x 3,1–5,5; y 0,15–0,95), dentro da envolvente: VMC, depósito AQS 300 L, coletor de águas e coletores do piso radiante do r/c
- **QE**: 15,75; 2,76; lavandaria
- **ATI**: 16,55; 2,8; lavandaria: ATI + bastidor 12U (router, switch PoE, Home Assistant)
- **BC**: -2,12; -7,9; unidade exterior a poente da garagem, a 0,5 m da parede
- **WALLBOX**: -1,2; -2,9; garagem
- **VMC**: q: 300; eta_unidade: 0,9; eta_efetiva: 0,84; sfp: 0,4; pos: 4,25; 0,52; 1,6; novo: cobertura, água Norte; nota: tomada e rejeição ≥ 2 m entre si
- **potencia**: 17,25 kVA trifásica (3×25 A)
- **wallbox**: 11 kW trifásica com gestão dinâmica de carga
- **bc**: ar-água monobloco R290 8 kW (A7/W35), aquecimento + arrefecimento + AQS 300 L
- **emissao**: piso radiante/refrescante, 28 circuitos em 4 coletores; ventiloconvectores na sala e na suite
- **pv**: 6 kWp na água Sul (14 × 440 Wp)
- **domotica**: Home Assistant local, sem KNX; Cat6A em estrela
- **gas**: sem gás
- **pluviais**: reservatório enterrado 20 m³ para rega; excedente para poço de infiltração
- **esgotos**: gravidade até à Rua do Marcolino (nascente); por confirmar com Águas de Coimbra
- **geo**: permutador de salmoura 2×60 m PEAD 32 a 1,5 m junto ao acesso
- **rega**: pomar 18 árvores, horta 119 m²

### Decisões técnicas

- **estores**: estores ou telas exteriores motorizados em TODAS as vidraças e janelas S, E e O, incluindo a sala (6,20×5,40, em 2 a 3 panos com guias) e o jantar
- **ventiloconvectores**: ventiloconvector na sala/jantar e outro na suite, em complemento do piso refrescante
- **cobertura**: lã mineral contínua de 120 mm sob o banzo das asnas (cabe nos 0,25 m entre o teto +5,65 e a cota +5,90)

### Terreno (hipóteses de cálculo)

- **sigma_adm**: 150
- **ks**: 20000
- **aterro_sul**: 0,3
- **escav_norte**: 1,8
- **muro_max**: 2
- **estado**: HIPÓTESE: sem topografia nem geotecnia
