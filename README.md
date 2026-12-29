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
  utils.py                     funções repetidas nos notebooks 03 a 05: carregar_modelo, mostrar, obter_audio, desenhar, mostrar_imagem
data/
  audio/    gravações 16 kHz mono geradas pelos notebooks 03 e 05 (já versionadas: dá para rodar sem microfone)
  avaliacao/  atendimentos.csv: 120 mensagens sintéticas rotuladas (equipe, reembolso, urgência) com partições dev/teste, usadas no notebook 07
  images/   imagens de teste (rodovia, pátio, ficha de viagem fictícia)
download_models.py   baixa os modelos para models/, com o commit de cada um fixado
```

Os notebooks são **tutoriais com os resultados salvos**: dá para lê-los (no GitHub ou no Jupyter) sem
rodar nada nem baixar os modelos. Rodá-los exige uma GPU com ~8 GB livres para o `bfloat16`; na CPU
funciona em `float32`, mais devagar.

## Como reproduzir

1. Instale as dependências (estão no `pyproject.toml`):
   `uv sync` roda os notebooks 01, 02, 04 e 06. Os notebooks de áudio (03 e 05) precisam do extra:
   `uv sync --extra audio`. Para **gravar** pelo microfone também: `sudo apt install libportaudio2`.
2. Baixe os modelos para `models/` (cerca de 8 GB no total; a pasta fica fora do git):
   `uv run download_models.py` (ou `uv run download_models.py d1-2b` para só um deles).
   - `models/d1-2b` ← `LiquidAI/d1-2B`, usado nos notebooks 01 e 02;
   - `models/d1-omni-2b` ← `LiquidAI/d1-Omni-2B`, usado nos notebooks 03 a 06.
3. Abra os notebooks de dentro de `notebooks/`: eles carregam os modelos pelo caminho relativo `../models/...`.

## Microfone (notebooks 03 e 05)

As células de áudio usam `obter_audio(arquivo, gravar_agora=False)`, de `notebooks/utils.py`. Por padrão
só reproduz as gravações versionadas em `data/audio/` e não precisa de microfone. Com `gravar_agora=True`
ela grava pelo microfone e **sobrescreve** o arquivo; só esse caso precisa do `libportaudio2`.

## Segurança: `trust_remote_code`

Os notebooks carregam os modelos com `trust_remote_code=True`, que **executa o Python publicado junto
com o modelo**. Por isso `download_models.py` fixa o commit de cada repositório (`revision`), e o código
executado é sempre o mesmo. Para atualizar, leia o diff do novo commit no Hugging Face antes de trocar
o hash no script.

## Avisos conhecidos (inofensivos)

Vêm do código remoto dos modelos, que ainda usa o nome antigo `past_key_values` (hoje `cache` no
`transformers`). Não afetam os resultados e só somem quando a LiquidAI atualizar o modelo.

- `[ERROR] past_key_values is part of ... but not documented`: impresso na carga do modelo, direto na
  saída padrão; `set_verbosity_error` não o esconde.
- `FutureWarning: past_key_values is deprecated` e `[transformers] past_key_values/cache_params are deprecated`:
  escondidos por `carregar_modelo` (`notebooks/utils.py`), usado nos notebooks 03 a 05.
- `TqdmWarning: IProgress not found`: resolvido pelo `ipywidgets` (já nas dependências); reinicie o kernel
  depois de `uv sync`.
