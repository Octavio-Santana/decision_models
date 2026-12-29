# Changelog

## 1.0.0 (2026-12-29)

Primeira versão congelada. **"1.0" quer dizer que o conteúdo está fechado e consistente, não que os resultados foram validados cientificamente:** todos os números vêm de dados sintéticos (ver `data/avaliacao/README.md`), com um anotador e 120 mensagens por conjunto.

### Conteúdo

- Nove notebooks tutoriais, do básico ao avançado, com os resultados salvos:
  - 01 e 02: d1-2B, o primeiro teste e cada tipo de pergunta passo a passo;
  - 03 a 06: d1-Omni-2B com áudio, imagem, pergunta falada e extração de campos;
  - 07: avaliação com dados rotulados (acurácia, confusão, calibração, limiar);
  - 08: melhorar a pergunta de urgência (descrever níveis, readouts, perguntar sozinha ou junto);
  - 09: d1-2B contra TF-IDF e embeddings em um holdout novo, com diferença pareada, calibração, curva de exemplos e custo operacional (latência, VRAM, R$ por mil).
- Pacote `decision_models` (`src/`), com `carregar_modelo`, funções de áudio e imagem, as perguntas de atendimento, `medicao.py` e a verificação de revisões.
- Comandos `dm-baixar` e `dm-verificar`.
- Dados de avaliação: `atendimentos.csv` (treino/desenvolvimento) e `atendimentos_holdout.csv` (120 mensagens escritas por outros dois modelos, com as colunas `autor` e `fronteira`), com um cartão de dados que documenta a origem e os limites.

### Segurança

- Os modelos são carregados com `trust_remote_code=True`. `revisoes.json` fixa o commit de cada modelo e o `sha256` dos `.py` e do `config.json`; `dm-baixar` e todos os notebooks conferem esses hashes antes de executar o código do modelo.
- Os pesos não são conferidos (não executam código).

### Mudanças de conclusão ao longo do caminho

- O efeito de perguntar a urgência junto das outras perguntas (notebook 08: ECE 0,033 contra 0,170) **não se repetiu** no notebook 09 com a variante `ambos` e um holdout novo.
- No notebook 09 o ganho do d1 aparece na **urgência** (79,2% contra 61% a 64% dos baselines); em `equipe` e `reembolso` os embeddings empatam tecnicamente com ele, a uma fração do custo. Uma seção pós-hoc (marcada como tal) mostrou que a vantagem de calibração do d1 em `equipe` vinha de o `alpha` dos baselines ter sido escolhido pela acurácia: escolhido pela log-loss, os embeddings o superam em calibração em `equipe` e `reembolso`. Em `urgencia` a vantagem do d1 se mantém.

### Limites conhecidos

- Dados sintéticos, mais limpos que atendimentos reais; rótulos não revisados por uma pessoa, e 13 mensagens do holdout de rótulo discutível (coluna `fronteira`).
- Latência e custo medidos numa única máquina (RTX 3050 de 6 GB), em uma execução; os preços por hora são exemplos a substituir.
- Sem comparação com um LLM generativo.
- Os notebooks de áudio (03 e 05) usam gravações do autor; `gravar` com microfone não foi testado.
