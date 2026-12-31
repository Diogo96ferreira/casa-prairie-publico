## Aquário: dimensionamento

### Casa Prairie v2.3: aquário do escritório, dimensionamento

Estruturas e instalações · pré-dimensionamento · 31/12/2026

**Pré-projeto coordenado para o arquiteto e os projetistas de especialidades.** Não substitui os projetos assinados: cada especialidade tem de ser desenvolvida, verificada e assinada por técnico habilitado antes do licenciamento e da obra. Topografia, geotecnia e fornecedor LSF ainda por contratar.

**2007 L**de água em serviço; 2135 L cheio até ao bordo

**≤ 55 kN**carga máxima (≈ 5,6 t); estimativa 46 kN

**2,0 L/dia**de evaporação com tampa; 13 L/dia sem tampa

Pedido do dono de obra a 26/12/2026. Aquário de água doce na parede norte do escritório, da porta ao canto nascente: 2,92 × 0,62 m, do chão ao teto, com água entre +0,70 e +1,96 m. Esta parte junta o que cada projetista tem de prever. Os valores são de pré-dimensionamento.

#### 1. Estrutura

Cálculo completo no estudo de estabilidade, elementos AQ1 (laje), AQ2 (base e sismo) e AQ3 (vidro).

| Peso | kN |
|---|---|
| Água, cheio até ao bordo (2135 L) | 21,3 |
| Vidro laminado 2×30 mm nas quatro faces e no fundo | 16,1 |
| Areia e rochas, descontada a água que deslocam | 2,1 |
| Móvel, base de aço e tampos | 4,0 |
| Tanque de filtragem no móvel (200 L), bombas e luz | 2,5 |
| Total estimado | 46,0 |
| Máximo admitido no cálculo | 55,0 |

| Elemento | Solução |
|---|---|
| Laje de 0,25 m | cumpre: MEd 21,5 para MRd 34,3 kN·m/m; pressão 30 kPa |
| Reforço local | Ø10//0,20 suplementar nas duas faces e direções, 4,0 × 2,0 m, por precaução (113 kg) |
| Base | 4 quadros SHS 80×80×4 e grelha (165 kg), direta na laje |
| Sismo | força de 24,7 kN: tomba se não for ancorado; 16 varões M12 químicos |
| Vidro | ordem de grandeza: laminado 2×30 mm recozido ou 2×15 mm termoendurecido |

O aquário não encosta à parede y = 4,6, que é de contraventamento. Se a laje já estiver betonada sem o reforço, o cálculo continua a cumprir com a armadura corrente; o reforço é uma margem para o terreno, que ainda não tem geotecnia.

#### 2. Piso radiante e pavimento

Na pegada do aquário não há EPS, betonilha, tubo nem soalho. O circuito do escritório (coletor CR2) contorna-a com 0,15 m de folga.

| Grandeza | Projeto v2 | Com aquário |
|---|---|---|
| Área com tubo (m²) | 14,6 | 12,8 |
| Potência pedida ao piso (W) | 534 | 534, sem contar o calor do aquário |
| Densidade (W/m²) | 37 | 42 |

O aumento de densidade é pequeno. O aquário liberta cerca de 193 W: ajuda no inverno e pesa no verão. A sonda TH05, no escritório, deve passar para a parede poente.

#### 3. Humidade e ventilação

| Caso | Evaporação (L/dia) | Humidade no escritório, com 40 m³/h |
|---|---|---|
| Sem tampa | 13,2 | passa os 100 %: condensa |
| Tampa de vidro com 85 % de redução | 2,0 | ≈ 62 % |

Cálculo a 25 °C de água e 20 °C / 50 % de ar. **A tampa é obrigatória.** Pedir ao projetista da VMC que verifique 60 m³/h no escritório, em vez de 40, e uma extração no armário superior. A boca I04 avança 0,62 m para sul. Placa hidrófuga e barreira de vapor na parede atrás do aquário, com folga ventilada de 20 mm.

#### 4. Eletricidade

| Equipamento | W |
|---|---|
| Aquecimento, 2 resistências de 300 W com termóstatos independentes | 600 |
| Bombas de circulação e retorno | 90 |
| Iluminação LED | 150 |
| Esterilizador UV, doseadores e controlo | 60 |
| Total | 900 |

Corrente 3,9 A. Circuito próprio 3G2,5 com disjuntor C16 e diferencial de 30 mA tipo A só para o aquário. Quatro tomadas IP44 dentro do móvel, acima do nível do tanque de filtragem, com laço de gotejamento nos cabos. O circuito está no quadro geral de instalações. Bombas ligadas à UPS, se o dono de obra quiser autonomia numa falha de luz. Consumo aproximado: 2800 kWh/ano. A potência simultânea da casa (15,1 kW) sobe para cerca de 15,8 kW: confirmar face aos 17,25 kVA pedidos.

#### 5. Água, esgoto e fugas

- Água fria Ø16 com torneira de corte e válvula antirretorno, a partir da bancada da lavandaria, do outro lado da parede.
- Esgoto Ø50 com sifão, ligado ao da lavandaria. Muda semanal de 20 %: 400 L. Um caudal de 0,5 L/s despeja-a em 13 minutos.
- Tabuleiro estanque de 80 mm pousado sobre a base de aço, por baixo do vidro e do tanque de filtragem, para os varões de ancoragem não o furarem. Saída Ø50 para o esgoto; retém cerca de 145 L: serve para pingos e juntas, não para uma rotura.
- Uma rotura liberta até 2135 L. Espalhados pelos 15 m² do escritório são 142 mm de água, que saem para as divisões vizinhas. Prever dois sensores de fuga ligados à eletroválvula geral, impermeabilização sob o soalho e seguro que cubra este risco.
- As duas travessias da parede y = 4,6 (Ø16 e Ø50) fazem-se fora dos montantes de topo, com reforço do OSB.

#### 6. Quem confirma

| Tema | Responsável | Antes de |
|---|---|---|
| Carga, laje, base, ancoragem | engenheiro de estruturas | betonar a laje |
| Vidro, colagem, travessa superior, garantia | fabricante do aquário | encomendar |
| Desvio do piso radiante, tubos e negativos na laje | projetistas de AVAC e de águas | betonar a laje |
| Circuito, diferencial e potência | projetista elétrico | quadro elétrico |
| Caudal e extração | projetista da VMC | encomendar as condutas |
| Preço | fornecedor | não está no orçamento |

