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
  02_d1_passo_a_passo.ipynb    d1-2B: cada tipo, readouts de score, prompt, calibração, lote, política de aceite (com exercícios)
  03_d1_omni_audio.ipynb       d1-Omni-2B: áudio: comando de voz e resposta de motorista com contexto
  04_d1_omni_imagem.ipynb      d1-Omni-2B imagem: classificação de cena e boxes de veículos em duas imagens
  05_d1_omni_pergunta_falada.ipynb  d1-Omni-2B áudio + imagem: pergunta gravada em áudio sobre uma imagem
  06_d1_omni_extracao.ipynb    d1-Omni-2B extração: text/number/date, span, found, estado JSON, lote e o limite com mídia
data/
  audio/    gravações 16 kHz mono geradas pelos notebooks 03 e 05
  images/   imagens de teste (rodovia, pátio, ficha de viagem fictícia)
```

## Como reproduzir

1. Instale as dependências (estão no `pyproject.toml`):
   `uv sync` (para gravar pelo microfone também: `sudo apt install libportaudio2`).
2. Baixe os modelos para `models/` (cerca de 8 GB no total; a pasta fica fora do git):
   `uv run download_models.py` (ou `uv run download_models.py d1-2b` para só um deles).
   - `models/d1-2b` ← `LiquidAI/d1-2B`, usado nos notebooks 01 e 02;
   - `models/d1-omni-2b` ← `LiquidAI/d1-Omni-2B`, usado nos notebooks 03 a 06.
3. Abra os notebooks de dentro de `notebooks/`: eles carregam os modelos pelo caminho relativo `../models/...`.
