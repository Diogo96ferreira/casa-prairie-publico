# Fonte de verdade

**A casa é a Prairie v2, na revisão de 22/12/2026.** Tudo o que contradiga essa revisão está ultrapassado.

## Hierarquia

1. Decisões do dono de obra: 22/12/2026 (entrada nova, teto inclinado, guarda de varões verticais) e 26/12/2026 (lareira visível dos quatro lados, com porta só a norte e a sul; aquário na parede norte do escritório) e 27/12/2026 (cozinha e jantar separados como na Mainça, versão B; janela do escritório mais curta).
2. `_src/v2/base.py`: cotas, paredes, vãos e divisões. É daqui que saem os desenhos.
3. `documentos_tecnicos/v2/`: peças desenhadas (DXF e PDF), estrutura, instalações, caderno e mapa de quantidades.
   - `DIGITAL_TWIN/DOCUMENTATION/tecnicos_v2.1/` substitui, por causa do aquário: estudo de estabilidade, `Prairie_estrutura.dxf`, caderno, mapas, relatório final e pacote do construtor. O resto da v2 continua em vigor.
4. `preview3d/casa_prairie_v2.blend`: mobiliário, materiais e luz. Não manda na geometria.
5. `render/referencia/`: imagens de intenção estética. `entrada_obrigatoria.png` é a composição aprovada da entrada.
6. `video_imobiliario/final/V3/`: só ambiente e ritmo.

## Fora de uso

`cad/`, `documentos_tecnicos/00` a `13`, `arquivo_v2_antes_entrada/`, `prairie_v2/`, `Prairie_RELATORIO_FINAL.*` e `Casa_Prairie_*`.

## Outras casas

Neutra, Breuer e Bawa14 são propostas diferentes. Nenhum dado delas entra neste modelo.

## Por assunto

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
