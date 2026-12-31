# Por fazer

## Terreno e IVA (31/12/2026)
- `../CONTEXTO_CASA.md`: resumo do projeto para outras conversas; atualizar quando mudarem decisões ou custos.

## Deck, churrasco e porta (30/12/2026)
- Validar por engenheiro: vãos novos nas paredes nascente e sul, vento na pérgola com telas descidas (até 50 km/h).
- Pedir orçamentos: telas ZIP transparentes, churrasco, lareira elétrica de exterior.
- Confirmar na câmara se o deck com telas conta como área de construção.

- **Filme parado a pedido (27/12/2026):** não calcular vídeos sem novo pedido. As 2798 imagens 1080p da cozinha antiga foram apagadas a 30/12/2026, a pedido: `SCRIPTS/19_fila_cozinha.sh` calcula o filme do início (4836 imagens). As imagens em 4K e os ZIP ainda são da cozinha antiga.

## Depois dos acabamentos (28/12/2026)

- Refazer os ZIP de `PARTILHAR` (ainda com a cozinha antiga) quando for pedido; `SCRIPTS/15_pacote.py` já leva as escolhas, mas essa parte ainda não foi testada.
- Trocar as estimativas dos acabamentos por propostas reais.

## Concluído a 26/12/2026

- [x] Filme em 1080p, com e sem som, e versão leve
- [x] Filme da construção, com e sem legendas
- [x] 29 imagens em 4K e versões WebP
- [x] Pacotes para enviar, incluindo a versão da família, testados
- [x] Comparações com as referências repetidas
- [x] REPORTS/VALIDACAO_FINAL.md
- [ ] Ouvir a versão com som: só foi verificado o nível
- [ ] Abrir um pacote por duplo clique noutro computador
- [ ] Filme em 4K: dispensado; faz-se com RENDER_WALKTHROUGH_4K.bat

## Decisões do dono de obra e dos projetistas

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

## Quintal: implantação A aplicada em 29/12/2026. Falta o levantamento topográfico para fixar níveis e muros
(notas anteriores)
- `DOCUMENTATION/propostas/quintal.*`: piscina 8,6 m mais para sul e vedada; canil junto ao acesso (1, recomendada) ou no fundo (2). Depois do sim: `_src/lote.py`, `base.PISCINA`, instalações do lote, medições, exterior 3D, visita.
- Prazo: 66 semanas; sem a espera do aterro (10 semanas) o CPM dá 56; com instalações logo após a estrutura e caixilharia encomendada por desenho, 52. Por decidir com geotecnia e empreiteiro.
- **Decidido 28/12/2026:** proposta 1 do quintal (canil junto à entrada dos carros, piscina recuada e vedada). Falta decidir a implantação da casa (`propostas/implantacao.*`): A = casa igual, 2,4 m para norte; B = casa espelhada, garagem virada à rua, 5 m para norte. Só depois mexer em `lote.py` e no exterior.
- **Decidido 28/12/2026:** implantação A (casa igual, 2,4 m para norte) com o canil junto ao acesso. Pedido novo: terreno mais uniforme, sem grandes inclinações. Três hipóteses em `propostas/terreno.*` (contas em `terreno.py` e `terreno_contas.py`; muros a 292 €/m² do mapa, a crescer com a altura acima de 2,8 m; terra importada a 12 €/m³ e sobrante a 8 €/m³, hipóteses): 1 = um nível, cerca de 247 000 €; 2 = dois níveis, 195 000 €; 3 = zonas planas e taludes, 94 000 €; previsto hoje 46 000 €. À espera da escolha; só depois mexer em `lote.py`, `base.py`, estrutura dos muros, esgotos e exterior 3D.
