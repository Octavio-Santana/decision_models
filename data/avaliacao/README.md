# Dados de avaliação: de onde vêm e o que não garantem

Atendimentos ao cliente **sintéticos**, rotulados em três perguntas (`equipe`, `reembolso`, `urgencia`). Servem para demonstrar o método de avaliação dos notebooks 07, 08 e 09; **não** representam atendimentos reais. Nenhuma pessoa revisou os rótulos.

| Arquivo | Linhas | Usado em | Papel |
|---|---|---|---|
| `atendimentos.csv` | 120 | 07, 08, 09 | `dev`/`teste` nos notebooks 07 e 08; **treino dos baselines** no 09 |
| `atendimentos_holdout.csv` | 120 | 09 | avaliação, usada uma vez |

## Rótulos

- **`equipe`:** `financeiro` (cobranças, reembolsos e notas fiscais), `logistica` (entregas e encomendas), `suporte_tecnico` (falhas no app ou no site). Regra de rotulagem: a equipe é a **causa do problema**, mesmo quando o cliente pede reembolso. "Veio o produto errado, quero meu dinheiro de volta" vai para `logistica`, embora a definição de `financeiro` cite reembolsos.
- **`reembolso`:** 1 só se o cliente **pede explicitamente** a devolução do dinheiro ou o estorno. Reclamar de uma cobrança, perguntar o prazo de um estorno ou pedir uma nota fiscal para ser reembolsado por outra empresa valem 0.
- **`urgencia`:** 0 baixa (dúvida, sem prazo), 1 média (atrapalha, mas sem prazo crítico), 2 alta (prazo próximo, prejuízo em curso ou bloqueio total).

## `atendimentos.csv`

120 mensagens (40 por equipe; 20 com reembolso; urgência 52, 45 e 23 nos níveis 0, 1 e 2), escritas por um assistente de IA (Claude) numa sessão anterior deste repositório, antes do notebook 07. O modelo exato não foi registrado. A coluna `particao` divide em `dev` e `teste` (60 e 60). A mediana é de 11 palavras por mensagem.

Como o `teste` guiou decisões do notebook 08, ele deixou de ser um teste limpo. Por isso o notebook 09 usa um holdout novo.

## `atendimentos_holdout.csv`

120 mensagens escritas em 29/12/2026 por dois modelos de linguagem **diferentes de quem escreveu o treino**, para variar o estilo: 60 pelo alias `fable` e 60 pelo alias `opus` da ferramenta de subagentes do Claude Code (a versão exata de cada um não foi registrada). Cada um recebeu **só a especificação abaixo**: não viu `atendimentos.csv`, nenhum resultado de modelo e nenhum rótulo existente.

Cotas de cada lote de 60: 20 mensagens por equipe; dentro de cada equipe, urgência 0 em 9, 1 em 7 e 2 em 4; reembolso 1 em 10 mensagens (6 financeiro, 3 logística, 1 suporte técnico). Os dois lotes foram conferidos por script. Depois foram juntados, embaralhados com `random_state=11` e renumerados de 1 a 120. Não há mensagens duplicadas no holdout nem iguais às do treino.

**Briefing dado aos dois modelos** (a única diferença entre eles é o arquivo de saída):

> Você vai escrever 60 mensagens sintéticas de atendimento ao cliente em português do Brasil, rotuladas, para um conjunto de avaliação. NÃO leia nenhum arquivo do repositório e não procure exemplos existentes: queremos o seu estilo, independente. Use só o que está neste briefing.
>
> Contexto: loja online/app. Cada mensagem é o texto que um cliente escreveria ao suporte. Rótulos:
> - equipe: financeiro (cobranças, reembolsos, notas fiscais), logistica (entregas e encomendas), suporte_tecnico (falhas no app ou no site).
> - reembolso: 1 só se o cliente PEDE explicitamente a devolução do dinheiro/estorno; 0 caso contrário (inclusive reclamar de cobrança sem pedir o dinheiro de volta, ou perguntar prazo).
> - urgencia: 0 = baixa (dúvida, sem prazo), 1 = média (atrapalha, mas sem prazo crítico), 2 = alta (prazo próximo, prejuízo em curso ou bloqueio total).
>
> Cotas exatas (60 mensagens): 20 de cada equipe. Dentro de CADA equipe (20): urgencia 0 em 9, urgencia 1 em 7, urgencia 2 em 4. Reembolso=1 em 10 mensagens no total (aprox. 6 financeiro, 3 logistica, 1 suporte_tecnico), as demais 0.
>
> Estilo: varie bastante. Tamanho de 4 a ~40 palavras (a maioria entre 8 e 25). Misture tom formal e informal, algumas com erro de digitação, abreviações ou gíria leve, algumas sem pontuação. Cerca de 10% podem ser casos de fronteira (mensagem com dois assuntos, mas com UMA equipe principal claramente defensável, ou urgência entre dois níveis, mas com um rótulo defensável pelas definições acima). Evite repetir estruturas, nomes de produtos e aberturas; não use palavras-chave óbvias em todas as mensagens ("urgente", "reembolso"). Cada rótulo deve ser defensável por quem lê só a mensagem. Não escreva dados pessoais reais.
>
> Saída: grave o CSV (UTF-8, cabeçalho `id,mensagem,equipe,reembolso,urgencia`, ids 1 a 60, aspas nos textos com vírgula) em um arquivo indicado. Depois, com um script curto, confira as cotas exatas e corrija o que faltar.

**Resultado do pedido de variedade:** o texto saiu mais limpo que o pedido. Mediana de 15 palavras (de 4 a 26 no Opus e de 10 a 25 no Fable) e poucos erros de digitação ou gírias. É um teste mais fácil que atendimentos reais.

**Colunas extras:** `autor` (`fable` ou `opus`) e `fronteira` (abaixo).

## A coluna `fronteira`

Marca com 1 as **13 mensagens cujo rótulo de equipe é discutível**. Não faz parte do enunciado dado aos modelos: foi criada depois, em 29/12/2026, assim:

1. O assistente que conduziu o notebook 09 (Claude, em sessão de trabalho com o autor do repositório) leu as 120 mensagens e as agrupou por uma busca de palavras que sugerem mais de uma equipe, mais os casos que os próprios modelos autores sinalizaram como de fronteira (2 do Fable e 4 do Opus, de forma descritiva).
2. Separou em quatro grupos de dúvida e apresentou os candidatos ao autor do repositório.
3. O autor decidiu **manter todos os rótulos** e marcar só os grupos 1 e 2, os de dúvida de **equipe**. Os grupos 3 e 4 ficaram sem marca, porque o rótulo é defensável pelas definições escritas.

**Marcadas (13):**

| Grupo | Critério | ids |
|---|---|---|
| 1 | Pede reembolso a partir de um problema de entrega ou produto (`logistica`) ou de app (`suporte_tecnico`). A regra manda pela causa, mas `financeiro` é descrito como "cobranças, reembolsos e notas fiscais". | 13, 21, 29, 49, 59, 117 (logística); 14, 74 (suporte técnico) |
| 2 | Dois assuntos na mesma mensagem, com uma equipe principal defensável mas não única. | 71 (conta bloqueada, mas precisa da etiqueta de envio); 95 (e-mail duplicado e app que trava); 28 e 68 (boleto ou pix pago e pedido ainda "aguardando pagamento"); 84 (app que fecha e pedido para acompanhar) |

**Discutíveis e não marcadas:**

| Grupo | Critério | ids |
|---|---|---|
| 3 | Reembolso implícito ou condicional | 7, 17, 47 (e 29 e 74, já marcadas) |
| 4 | Urgência entre dois níveis | 17, 58, 64 |

**Limites da marcação:** foi feita por julgamento, com apoio de uma busca simples de palavras, e **ninguém conferiu se há outras mensagens duvidosas fora da lista**. Os resultados do notebook 09 saem com e sem as 13 marcadas, para mostrar quanto dependem da regra de rotulagem.

## Reprodutibilidade

Os arquivos são fixos: não há script que os regenere (a geração dependeu de modelos de linguagem). Para reproduzir o **método** com dados seus, troque os CSVs por atendimentos reais anonimizados, com as colunas `id, mensagem, equipe, reembolso, urgencia` (e `particao` no treino, `autor` e `fronteira` no holdout), e re-execute os notebooks 07 a 09.

Licença: MIT, como o restante do código (ver `LICENSE`).
