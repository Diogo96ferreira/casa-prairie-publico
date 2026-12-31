# Requisitos

Resumo do pedido do dono de obra, com o estado de cada parte. O estado das imagens e dos filmes está em [RENDER_STATUS.md](RENDER_STATUS.md).

| Secção | Requisito | Onde está |
|---|---|---|
| 1–2 | Inventário, fonte de verdade, classificação | `PROJECT_INVENTORY.md`, `SOURCE_OF_TRUTH.md`, `PROJECT_DATABASE/` |
| 3 | Aplicação local, dados separados do código | `APPLICATION/`, dados em `APPLICATION/public/dados` |
| 4 | Modelo paramétrico com identificadores persistentes | `SCRIPTS/02_modelo.py`, `PROJECT_DATABASE/ids.json`, `BIM/`, `MODELS/` |
| 5 | Comparação com as imagens de referência | `RENDERS/comparacoes/` |
| 6–7 | Realismo e mobiliário | `BLENDER/CASA_MASTER.blend`, `ASSET_LICENSES.md` |
| 8 | Visita na primeira pessoa | Visita Virtual |
| 9 | Inspeção | Arquitetura |
| 10 | Estrutura e composições | Estrutura |
| 11 | Instalações e interferências | Especialidades |
| 12–13 | 4D, caminho crítico, atrasos | Construção 4D, Planeamento |
| 14 | Custos 5D | Orçamento 5D |
| 15–17 | Terreno, logística, sol | Terreno, Logística de Obra, Estudo Solar |
| 18 | Configurador | Materiais |
| 20, 25 | Documentos e relatórios | Documentação, Relatórios |
| 21 | Filme em 4K e 1080p | `VIDEOS/`, `DOCUMENTATION/STORYBOARD.md` |
| 22 | Filme da construção, com e sem legendas | `VIDEOS/` |
| 23 | Imagens de arquitetura em 4K | `RENDERS/fotos/`, `RENDERS/web/` |
| 27 | Validação | `GEOMETRY_VALIDATION.md`, `REPORTS/VALIDACAO_FINAL.md`, `TESTS/` |

## Regras permanentes

- Não alterar os documentos originais.
- Não publicar a aplicação nem enviar documentação para fora.
- Não comprar nem subscrever nada.
- Não apresentar preços de referência como propostas, nem dimensões estruturais como verificadas.
- Não dar um filme por terminado sem todas as imagens e sem validação.
