# Plano de desenvolvimento

| Fase | Conteúdo | Resultado |
|---|---|---|
| 1–2 | Documentos, base de dados, fonte de verdade | `PROJECT_DATABASE/`, `PROJECT_INVENTORY.md`, `SOURCE_OF_TRUTH.md` |
| 3–4 | Geometria e validação | `BIM/`, `MODELS/`, `GEOMETRY_VALIDATION.md` |
| 5–6 | Mobiliário, materiais e luz | `BLENDER/CASA_MASTER.blend` |
| 7 | Visita na primeira pessoa | Visita Virtual |
| 8–9 | Estrutura e instalações | Estrutura, Especialidades |
| 10–12 | 4D, caminho crítico, custos | Construção 4D, Planeamento, Orçamento 5D |
| 13–14 | Terreno, logística, sol, materiais, documentos | Ecrãs com o mesmo nome |
| 15–16 | Interface, desempenho, testes | `TESTS/`, `SCREENSHOTS/` |
| 17 | Imagens em 4K | `RENDERS/fotos/` |
| 18–20 | Guião, pré-visualização, filme em 4K | `DOCUMENTATION/STORYBOARD.md`, `VIDEOS/` |
| 21 | Filme da construção | `VIDEOS/` |
| 22 | Relatório final | `REPORTS/VALIDACAO_FINAL.md` |

## Outro projeto na mesma plataforma

A aplicação lê tudo de `APPLICATION/public/dados`. Para outra casa, adaptar `SCRIPTS/01` a `03`, que interpretam os documentos de origem, e gerar um novo conjunto de dados. A visita precisa também de luz calculada para a nova cena.
