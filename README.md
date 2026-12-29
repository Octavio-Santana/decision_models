# decision_models

Estudos dos *decision models* da LiquidAI: modelos que não geram texto. Você passa um estado
(texto/JSON ou `None`), mídia opcional e perguntas nomeadas, e recebe respostas tipadas com
probabilidade em um único forward (`model.system_one` / `system_one_batch`).

Tipos de pergunta: `noul` (sim/não), `choice` (uma ou várias opções), `score` (escala ordenada),
`text` (extração) e `boxes` (localização em imagem).

## Estrutura

```
notebooks/
  01_d1_primeiro_teste.ipynb   d1-2B: quatro perguntas sobre um atendimento numa chamada
  02_d1_passo_a_passo.ipynb    d1-2B: cada tipo, readouts de score, prompt, calibração, lote, política de aceite
  03_d1_omni_audio.ipynb       d1-Omni-2B: áudio: comando de voz e resposta de motorista com contexto
  04_d1_omni_imagem.ipynb      d1-Omni-2B imagem: classificação de cena e boxes de veículos em duas imagens
  05_d1_omni_pergunta_falada.ipynb  d1-Omni-2B áudio + imagem: pergunta gravada em áudio sobre uma imagem
  06_d1_omni_extracao.ipynb    d1-Omni-2B extração: text/number/date, span, found, estado JSON, lote e o limite com mídia
  07_d1_avaliacao.ipynb        d1-2B avaliação: acurácia, confusão, calibração e escolha de limiar em 120 atendimentos rotulados (sintéticos)
  08_d1_urgencia.ipynb         d1-2B urgência: descrever os níveis, readouts e cortes próprios, e perguntar sozinha ou junto (calibração)
  09_d1_baseline.ipynb         d1-2B contra TF-IDF e embeddings em um holdout novo: acurácia, diferença pareada, calibração e custo (latência, VRAM, R$ por mil)
src/decision_models/           pacote Python instalado pelo uv sync
  utils.py                     funções de apoio: carregar_modelo (03 a 05, 07, 08); mostrar, obter_audio, desenhar e mostrar_imagem (03 a 05)
  perguntas.py                 as três perguntas de atendimento do notebook 02 (reembolso, equipe, urgência), usadas no 07 e no 08
  revisoes.py / revisoes.json  commit e hashes do código dos modelos; conferidos antes de carregar
  medicao.py                   latência e pico de VRAM (notebook 09)
  download.py                  comando dm-baixar: baixa os modelos para models/, no commit fixado
data/
  audio/    gravações 16 kHz mono geradas pelos notebooks 03 e 05 (já versionadas: dá para rodar sem microfone)
  avaliacao/  atendimentos.csv: 120 mensagens sintéticas rotuladas (equipe, reembolso, urgência) com partições dev/teste (notebooks 07 e 08; treino dos baselines no 09)
              atendimentos_holdout.csv: 120 mensagens novas, escritas por Fable e Opus, com as colunas autor e fronteira (notebook 09)
              README.md: origem, regras de rotulagem e limites dos dados (leia antes de usar)
  images/   imagens de teste (rodovia, pátio, ficha de viagem fictícia)
LICENSE              MIT (código e dados sintéticos; os modelos têm a licença própria da LiquidAI)
CHANGELOG.md         o que está em cada versão e os limites conhecidos
CITATION.cff         como citar este material
```

Os notebooks são **tutoriais com os resultados salvos**: dá para lê-los (no GitHub ou no Jupyter) sem
rodar nada nem baixar os modelos. Para rodá-los, use GPU (`bfloat16`) ou CPU (`float32`, mais lenta);
`carregar_modelo` escolhe sozinho. O d1-2B foi rodado numa GPU de 6 GB; para o d1-Omni-2B não medimos a
memória. Os dois modelos juntos ocupam cerca de 8 GB em disco.

Os notebooks 07 e 08 mostram o **método** de avaliação com dados sintéticos. Para usar na sua aplicação,
troque `data/avaliacao/atendimentos.csv` por atendimentos seus, no mesmo formato (colunas `mensagem`,
`equipe`, `reembolso`, `urgencia`, `particao`).

## O que você aprende (do básico ao avançado)

| Nível | Notebook | O que você aprende | Resultado-chave |
|---|---|---|---|
| Básico | [01](notebooks/01_d1_primeiro_teste.ipynb) | Carregar o d1-2B e fazer quatro perguntas de uma vez sobre um atendimento | Uma única passada responde tudo, sem gerar token (`output_tokens: 0`) |
| Básico | [02](notebooks/02_d1_passo_a_passo.ipynb) | Cada tipo de pergunta, como os números são calculados, prompt, calibração, lote e política de aceite | Cada pergunta devolve uma probabilidade; com ela você decide o que aceitar e o que mandar para revisão |
| Intermediário | [03](notebooks/03_d1_omni_audio.ipynb) | Áudio como entrada (comando de voz, resposta de motorista com contexto) | Probabilidades independentes (`tudo_bem` e `pede_ajuda` podem ser altas juntas); respostas ambíguas vão para revisão |
| Intermediário | [04](notebooks/04_d1_omni_imagem.ipynb) | Imagem: classificar a cena e localizar veículos com `boxes` | `found` decide quantos objetos contar |
| Intermediário | [05](notebooks/05_d1_omni_pergunta_falada.ipynb) | Pergunta falada sobre uma imagem (áudio + imagem) | Mesma imagem, perguntas diferentes: P(sim) ~0,91 contra ~0,04; a resposta depende do que foi falado |
| Intermediário | [06](notebooks/06_d1_omni_extracao.ipynb) | Extrair campos com `text`, `number` e `date` | Extração aponta um trecho, não gera texto; `found` baixo significa "não está lá". Só lê texto, não mídia |
| Avançado | [07](notebooks/07_d1_avaliacao.ipynb) | Avaliar com dados rotulados: acurácia, confusão, calibração (ECE) e limiar escolhido em `dev`, reportado em `teste` | `equipe` 96,7%, `reembolso` 95,0%, `urgencia` 61,7% (120 mensagens sintéticas) |
| Avançado | [08](notebooks/08_d1_urgencia.ipynb) | Melhorar a pergunta de urgência: descrever os níveis, readouts, cortes próprios, perguntar sozinha ou junto | Descrever os níveis: 58,3% → 76,7%. ECE 0,033 sozinha contra 0,170 junto das outras perguntas |
| Avançado | [09](notebooks/09_d1_baseline.ipynb) | Comparar o d1 com TF-IDF e embeddings num holdout novo: diferença pareada com IC, calibração e custo operacional (latência, VRAM, R$ por mil) | `equipe` e `reembolso`: empate técnico com embeddings + LR (que, com o `alpha` escolhido pela log-loss, também calibram melhor); `urgencia`: d1 79,2% contra 61% a 64% dos baselines; na GPU o d1 é ~8× mais lento e ~40× mais caro que os embeddings |

Três ideias atravessam o tutorial:
- **Confiança normalizada não é probabilidade.** Calibre sobre a probabilidade real.
- **Os limiares são seus.** `found`, `P(sim)` e a política de aceite devem ser calibrados com dados da sua aplicação.
- **O arranjo da chamada pode importar.** Descrever as opções muda a acurácia da urgência (08). Perguntar junto piorou a calibração no 08 (variante `base`), mas o efeito não se repetiu no 09 com a variante `ambos`: meça no seu caso.

Os resultados dos notebooks 07 a 09 são de dados sintéticos; o `teste` foi reaproveitado do 07 para o 08, e o 09 usa um
holdout novo (escrito por outros modelos, mais limpo que atendimentos reais). São uma demonstração do método, não uma garantia
para dados reais.

Modelos: [LiquidAI/d1-2B](https://huggingface.co/LiquidAI/d1-2B) e
[LiquidAI/d1-Omni-2B](https://huggingface.co/LiquidAI/d1-Omni-2B) (cada um com a licença do seu card).
Os áudios de `data/audio/` são gravações do autor; a LICENSE MIT cobre o código e os dados sintéticos,
não os modelos.

## Como reproduzir

1. Instale as dependências (estão no `pyproject.toml`):
   `uv sync` roda os notebooks 01, 02, 04, 06, 07 e 08. Os notebooks de áudio (03 e 05) precisam do extra:
   `uv sync --extra audio`. Para **gravar** pelo microfone também: `sudo apt install libportaudio2`.
   O notebook 09 precisa de `uv sync --extra baseline` (scikit-learn e sentence-transformers). Os extras se combinam:
   `uv sync --extra audio --extra baseline`.
2. Baixe os modelos para `models/` (cerca de 8 GB no total; a pasta fica fora do git):
   `uv run dm-baixar` (ou `uv run dm-baixar d1-2b` para só um deles).
   - `models/d1-2b` ← `LiquidAI/d1-2B`, usado nos notebooks 01, 02, 07, 08 e 09;
   - `models/d1-omni-2b` ← `LiquidAI/d1-Omni-2B`, usado nos notebooks 03 a 06.
3. Abra os notebooks de dentro de `notebooks/`: eles carregam os modelos pelo caminho relativo `../models/...`.

## Microfone (notebooks 03 e 05)

As células de áudio usam `obter_audio(arquivo, gravar_agora=False)`, de `src/decision_models/utils.py`. Por padrão
só reproduz as gravações versionadas em `data/audio/` e não precisa de microfone. Com `gravar_agora=True`
ela grava pelo microfone e **sobrescreve** o arquivo; só esse caso precisa do `libportaudio2`.

## Segurança: `trust_remote_code`

Os notebooks carregam os modelos com `trust_remote_code=True`, que **executa o Python publicado junto
com o modelo**. Por isso `dm-baixar` fixa o commit de cada repositório (`revisoes.json`), e o código
executado é sempre o mesmo. `revisoes.json` guarda também o `sha256` de cada `.py` e do `config.json`
(o `auto_map` dele pode apontar para código de outro repositório), e `carregar_modelo` (ou, nos notebooks 01, 02 e 06, a célula com `verificar`) confere esses hashes
antes de carregar: se `models/` tiver uma versão antiga ou um arquivo alterado, ele para com um erro e
manda baixar de novo (`uv run dm-baixar <nome>`). Os pesos não são conferidos, pois não executam código.

Para atualizar um modelo: leia o diff do novo commit no Hugging Face, troque o `commit` no `revisoes.json`
e rode `uv run dm-baixar <nome> --registrar`, que baixa e regrava os hashes. Revise o diff antes de commitar.

## Avisos conhecidos (inofensivos)

Vêm do código remoto dos modelos, que ainda usa o nome antigo `past_key_values` (hoje `cache` no
`transformers`). Não afetam os resultados e só somem quando a LiquidAI atualizar o modelo.

- `[ERROR] past_key_values is part of ... but not documented`: impresso na carga do modelo, direto na
  saída padrão; `set_verbosity_error` não o esconde.
- `FutureWarning: past_key_values is deprecated` e `[transformers] past_key_values/cache_params are deprecated`:
  escondidos por `carregar_modelo` (`src/decision_models/utils.py`), usado nos notebooks 03 a 05, 07 e 08.
- `TqdmWarning: IProgress not found`: resolvido pelo `ipywidgets` (já nas dependências); reinicie o kernel
  depois de `uv sync`.
