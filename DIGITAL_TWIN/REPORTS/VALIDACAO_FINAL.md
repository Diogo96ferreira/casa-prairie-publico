# Relatório de validação final

26/12/2026. Casa Prairie v2, com a revisão v2.1 (aquário) e a lareira de quatro faces.

## Confirmado

| O que se verificou | Resultado |
|---|---|
| Geometria do modelo contra os desenhos | 70 de 72 verificações dentro da tolerância (`GEOMETRY_VALIDATION.md`) |
| Motores de cálculo (planeamento, custos, terreno) | 12 testes, todos certos |
| Aplicação | 16 testes, todos certos |
| Visita virtual | 13 testes, mais 3 do aquário e dos documentos v2.1, todos certos |
| Câmaras do filme | nenhuma atravessa paredes ou móveis |
| Filme em 1080p, com e sem som, e versão 720p | 4836 imagens, 24 por segundo, 201,5 s, descodificados sem erros |
| Filme da construção, com e sem legendas | 1920 × 1080, 1896 imagens, 79 s, descodificados sem erros |
| Imagens de arquitetura | 29, a 3840 × 2160 |
| Pacotes para enviar | três ZIP íntegros; abertos e percorridos sem ligação ao exterior nem erros |

O filme foi revisto por amostragem, com uma imagem a cada 5,6 s, e as 29 imagens foram vistas em miniatura.

## Por confirmar

- A banda sonora só foi medida (média −21,4 dB, pico −5,2 dB). Ninguém a ouviu.
- Os pacotes foram testados nesta máquina, a arrancar o servidor diretamente. Falta o duplo clique noutro computador.

## Limitações

- **Estrutura:** a lareira de quatro faces obriga a refazer a torre CV1, que não está calculada. O aquário tem pré-dimensionamento, por validar e assinar.
- **Terreno:** não há levantamento topográfico nem estudo geotécnico. Terreno, escavações e fundações são aproximados.
- **Interferências:** 124, das quais 8 graves. Há também 5 equipamentos sobre móveis (`CONFLICTS.md`).
- **Custos:** preços de referência, sem propostas. O aquário e a lareira nova não estão incluídos.
- **Filme da construção:** não mostra o aquário.
- **Filme em 4K:** dispensado pelo dono de obra. `RENDER_WALKTHROUGH_4K.bat` continua disponível.
- **Peças desenhadas:** arquitetura, instalações e térmica v2 ainda não mostram o aquário nem a lareira nova.
