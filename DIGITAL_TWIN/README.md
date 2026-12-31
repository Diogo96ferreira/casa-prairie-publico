# Casa Prairie: gémeo digital

Aplicação local para visitar, inspecionar e planear a casa antes de a construir.

## Abrir

Faz duplo clique em **START_APPLICATION.bat**. O navegador abre em http://127.0.0.1:5200. Deixa a janela preta aberta enquanto usas a aplicação.

Precisas de Node.js 22 ou mais recente e de um navegador atual. A aplicação funciona sem internet depois da primeira instalação.

## Enviar a alguém

Os ficheiros estão na pasta `PARTILHAR`. Envia o ZIP inteiro: não é preciso instalar nada, basta extrair e abrir **ABRIR A CASA.bat**. Funciona em Windows 10 ou 11 de 64 bits com Chrome ou Edge.

| Ficheiro | Para quem |
|---|---|
| Casa_Prairie.zip | Família e arquiteto; inclui preços |
| Casa_Prairie_Construtores.zip | Empreiteiros; sem preços |

## Atalhos

| Tecla | Efeito |
|---|---|
| W A S D e rato | Andar e olhar na visita |
| H | Esconder a interface |
| P | Mostrar ou esconder o painel lateral |
| M | Mostrar ou esconder o menu |
| F | Ecrã inteiro |
| Espaço | Pausar ou continuar a construção |
| Esc | Libertar o rato, limpar a seleção ou voltar a mostrar a interface |

## Outros ficheiros

| Ficheiro | Para que serve |
|---|---|
| OPEN_BLENDER_PROJECT.bat | Abre a cena mestra no Blender 5.3 |
| GENERATE_MODELS.bat | Refaz dados, modelo BIM, IFC e GLB a partir dos documentos |
| RENDER_PREVIEW.bat | Pré-visualização do filme em 1280 × 720 |
| RENDER_WALKTHROUGH_4K.bat | Filme em 4K e versão 1080p |
| RESUME_RENDERING.bat | Continua o filme na última imagem pronta |
| RENDER_CONSTRUCTION_TIMELAPSE.bat | Filme da construção |
| RUN_TESTS.bat | Testes (precisa da aplicação aberta e do Chrome) |

## Pastas

`APPLICATION` aplicação · `PROJECT_DATABASE` dados · `BIM` IFC · `MODELS` GLB · `BLENDER` cenas e programas de render · `RENDERS` imagens · `VIDEOS` filmes · `REPORTS` validações · `SCREENSHOTS` provas visuais · `SCRIPTS` processamento · `TESTS` testes · `DOCUMENTATION` guião.

## Antes de usar para decidir

- Os preços são referências de mercado (±15 a 20 %), não propostas.
- O terreno é aproximado: falta levantamento topográfico e estudo geotécnico.
- A estrutura e as instalações são preliminares e precisam de projeto assinado.

Mais em [ASSUMPTIONS.md](ASSUMPTIONS.md), [CONFLICTS.md](CONFLICTS.md) e [REPORTS/VALIDACAO_FINAL.md](REPORTS/VALIDACAO_FINAL.md).
