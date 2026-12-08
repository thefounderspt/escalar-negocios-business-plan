# Modelo financeiro mensal

Fonte: os dois ficheiros `Business Plan 2027 - Plano Financeiro` do Escalar Negócios (Serviços e Indústria). O Excel entregue é esse mesmo ficheiro, com as fórmulas, as folhas e os alertas originais, preenchido com os números do empresário.

O modelo traduz as escolhas da sessão em receita, margem, estrutura, resultado e tesouraria, mês a mês.

## Como funciona

1. Os números ficam em `dados/modelo-financeiro.json`. Tu escreves nesse ficheiro à medida que o empresário responde.
2. `bp.py check` valida, calcula tudo como o Excel calcula e mostra o resumo e os alertas.
3. `bp.py excel` grava `entregaveis/Business Plan 2027 - Plano Financeiro.xlsx`.
4. Se o empresário alterar valores no Excel, `bp.py import-excel` lê-os de volta para o ficheiro de dados. A versão anterior fica guardada em `dados/historico/`.

Todos os comandos correm na pasta do projeto:

```text
python .agents/skills/escalar-business-plan/scripts/bp.py init --type servicos --company "Nome"
python .agents/skills/escalar-business-plan/scripts/bp.py check
python .agents/skills/escalar-business-plan/scripts/bp.py check --json
python .agents/skills/escalar-business-plan/scripts/bp.py excel
python .agents/skills/escalar-business-plan/scripts/bp.py import-excel
```

Se `python` não existir, usa `python3` ou `py`. `check --json` devolve todos os valores calculados, mês a mês, para responderes a perguntas sobre o plano.

## Regras de preenchimento

- Todos os valores sem IVA, em euros.
- Percentagens em decimal: 40% escreve-se `0.4`. Uma descida de 15% escreve-se `-0.15`. Cinco pontos percentuais a menos escreve-se `-0.05`.
- Meses de 1 (janeiro) a 12 (dezembro). Listas mensais têm sempre doze valores, de janeiro a dezembro.
- Um valor que o empresário não sabe fica `null`. Nunca preenchas com um valor conveniente nem com os exemplos do material.
- Não escrevas resultados. Totais, margens, resultado, tesouraria, cenário adverso e resumo são calculados.
- Edita só os campos que mudam e mantém a estrutura do ficheiro. Depois de cada alteração, corre `check`.
- Os campos de texto devem ser curtos: aparecem em células do Excel.

## Ordem de preenchimento

A ordem é a do ficheiro: 2026, Pressupostos, Ponte de receita, Plano de estrutura, Orçamento, Tesouraria, Cenário adverso e Resumo.

| Folha | Bloco onde se recolhe | Secção do ficheiro |
|---|---|---|
| 2026 | Bloco 1 | `ano_2026` |
| Pressupostos | Bloco 7 | `pressupostos` |
| Ponte de receita | Bloco 5 | `ponte` |
| Plano de estrutura | Bloco 6 | `estrutura` |
| Orçamento | Bloco 7 | `orcamento` |
| Tesouraria | Bloco 7 | `tesouraria` |
| Cenário adverso | Bloco 7 | `pressupostos` (choques) e `adverso` |
| Resumo | Calculado | Nenhuma |

## 1 · `ano_2026`: os números do ano que está a fechar

Separa o realizado até hoje da previsão de fecho.

Receita por oferta (Serviços, lista `ofertas`) ou por produto (Indústria, lista `produtos`), no máximo quatro linhas:

```json
{"nome": "Oferta A", "realizado": 0, "fecho": 0, "estado": "Sei", "pendencia": null}
```

Em `linhas`, cada dado tem `realizado`, `fecho`, `meta` (a meta que tinha sido definida para 2026), `estado` e `pendencia`:

- `estado`: `"Sei"`, `"Estimativa"` ou `"Não sei"`.
- `pendencia`: quando o estado é "Não sei", quem vai apurar o dado e até quando.

| Chave | Dado |
|---|---|
| `receita` | Receita total. Só a `meta` se escreve: o realizado e o fecho são a soma das ofertas ou produtos |
| `margem_bruta` | Margem bruta, em euros: receita menos custos diretos de entrega (Serviços) ou de produção (Indústria) |
| `custos_fixos` | Custos fixos (inclui equipa e remuneração dos sócios) |
| `custo_equipa` | Dos quais: custo total da equipa (sem sócios) |
| `resultado_liquido` | Resultado líquido estimado |
| `disponibilidades` | Disponibilidades (dinheiro em bancos) |
| `a_receber` | Valores a receber de clientes |
| `a_pagar` | Valores a pagar a fornecedores |
| `divida` | Dívida bancária total |
| `prestacoes_divida` | Prestações mensais da dívida |
| `clientes_ativos` | Clientes ativos |
| `clientes_novos` | Clientes novos no ano |
| `clientes_perdidos` | Clientes perdidos no ano |
| `peso_3_maiores` | Peso dos 3 maiores clientes na receita (decimal) |
| `remuneracao_socios` | Remuneração dos sócios pelo trabalho |
| `dividendos` | Dividendos recebidos |
| `entradas_socios` | Entradas de dinheiro dos sócios na empresa |
| `horas_fundador` | Horas semanais dedicadas à empresa |
| `funcoes_fundador` | Funções que continuam dependentes do fundador |

Só Serviços:

| Chave | Dado |
|---|---|
| `pessoas_faturaveis` | Pessoas faturáveis na equipa |
| `horas_faturaveis_mes` | Horas faturáveis disponíveis por mês (equipa toda) |
| `ocupacao_media` | Taxa de ocupação média: horas vendidas a dividir pelas disponíveis (decimal) |

Só Indústria:

| Chave | Dado |
|---|---|
| `existencias` | Existências (stock) a 31 de dezembro |
| `capacidade_instalada` | Capacidade instalada, em unidades equivalentes por mês |
| `utilizacao_media` | Utilização média da capacidade (decimal) |

Os valores a 31 de dezembro (disponibilidades, a receber, a pagar, existências) entram em `fecho` e alimentam a tesouraria de 2027.

## 2 · `pressupostos`

As notas são as da folha Pressupostos.

| Chave | Pressuposto | Nota do ficheiro |
|---|---|---|
| `tesouraria_inicial` | Tesouraria inicial a 1 de janeiro de 2027 | Vem da folha 2026 (disponibilidades a 31 de dezembro). Pode ser alterada: `null` usa o valor de 2026 |
| `reserva_minima` | Reserva mínima de tesouraria | O mínimo que a empresa nunca deve ter em bancos. Regra prática: 1 a 2 meses de custos fixos |
| `prazo_recebimento` | Prazo médio de recebimento de clientes (meses) | 0 = recebe no próprio mês; 1 = recebe no mês seguinte; até 3 |
| `prazo_pagamento` | Prazo médio de pagamento a fornecedores (meses) | 0 = paga no próprio mês; 1 = no mês seguinte; até 3 |
| `remuneracao_socios_mensal` | Remuneração mensal dos sócios pelo trabalho (total, com encargos) | Quanto custaria pagar a alguém para fazer o trabalho dos sócios. Entra como custo fixo |
| `dividendos_pretendidos` | Dividendos pretendidos em 2027 | Intenção. É testada contra o resultado e a tesouraria na folha Resumo |
| `mes_dividendos` | Mês de pagamento dos dividendos (1 a 12) | |
| `taxa_irc` | Taxa de IRC estimada, com derrama (decimal) | Estimativa. Confirma a taxa aplicável com o teu contabilista |
| `limite_mensal_estrutura` | Limite mensal de custos de estrutura | Teto que não se ultrapassa sem rever o plano. A folha Resumo avisa se algum mês passar |
| `limite_investimento` | Limite de investimento anual | |
| `adverso_vendas` | Variação nas vendas (decimal negativo) | Ex.: -15% = vendas 15% abaixo do plano em todos os meses |
| `adverso_margem` | Variação na margem bruta, em pontos percentuais (decimal negativo) | Ex.: -5% = margem de 45% passa a 40% |
| `adverso_atraso` | Atraso adicional nos recebimentos (meses) | Somado ao prazo médio de recebimento. Máximo total de 3 meses |

Só Serviços:

| Chave | Pressuposto | Nota do ficheiro |
|---|---|---|
| `preco_medio_hora` | Preço médio por hora vendida | Receita a dividir pelas horas vendidas. Serve para calcular as horas que o plano exige |
| `horas_faturaveis_inicio` | Horas faturáveis disponíveis por mês no início de 2027 | Vem da folha 2026 (`null` usa esse valor). Horas que a equipa atual consegue faturar por mês, já descontando férias, formação e gestão |
| `ocupacao_maxima` | Ocupação máxima saudável da equipa (decimal) | Acima disto, a equipa está no limite: qualidade, prazos e retenção sofrem |

Só Indústria:

| Chave | Pressuposto | Nota do ficheiro |
|---|---|---|
| `capacidade_inicio` | Capacidade instalada por mês no início de 2027 (unidades equivalentes) | Vem da folha 2026 (`null` usa esse valor). Unidades equivalentes: converte os produtos numa medida comum (ex.: unidades do produto A) |
| `utilizacao_maxima` | Utilização máxima saudável da capacidade (decimal) | Acima disto, a produção está no limite: prazos, qualidade e manutenção sofrem |
| `stock_meses` | Stock médio (meses de custos diretos) | Dinheiro preso em matérias-primas e produto acabado. 1,5 = mês e meio de consumo |

## 3 · `ponte`: de 2026 para 2027

| Chave | Linha da ponte | Campos |
|---|---|---|
| `base` | Base de receita que esperamos manter | `valor`, `tipo`, `como_sabemos` |
| `perdas` | Perdas e reduções previstas (valor positivo, o modelo subtrai) | `valor`, `tipo`, `como_sabemos` |
| `expansao` | Expansão nos clientes atuais | `valor`, `tipo`, `como_sabemos` |
| `preco` | Efeito das alterações de preço | `valor`, `tipo`, `como_sabemos` |
| `novos` | Receita de novos clientes (calculada pelo funil) | `tipo`, `como_sabemos` |

- `tipo`: `"Contratado"`, `"Estimado"` ou `"Hipótese"`.
- `como_sabemos`: a evidência, numa frase.

Funil comercial:

| Chave | Dado |
|---|---|
| `novos_clientes` | Novos clientes necessários em 2027 |
| `receita_media_novo_cliente` | Receita média anual por novo cliente (ano completo) |
| `fator_entrada` | Fator de entrada ao longo do ano (decimal): 50% se entram a meio do ano |
| `taxa_fecho` | Taxa de fecho sobre oportunidades qualificadas (decimal) |

O modelo calcula a receita de novos clientes, a receita prevista, o crescimento face a 2026, o peso do que já está contratado e as oportunidades qualificadas necessárias por ano e por mês.

## 4 · `estrutura`: plano de estrutura

Uma linha por função ou recurso, no máximo doze. O exemplo é o do ficheiro de Serviços e é ilustrativo:

```json
{"funcao": "Gestor de conta", "tipo": "Pessoa", "hoje": 3, "necessario": 4,
 "gatilho": "Ocupação acima de 85%", "mes": 7, "custo_mensal": 3200, "capacidade": 130}
```

- `tipo`: `"Pessoa"`, `"Tecnologia"`, `"Equipamento"` ou `"Serviço externo"`.
- `hoje` e `necessario`: quantas unidades existem e quantas são necessárias em 2027.
- `gatilho`: o que tem de acontecer para o reforço avançar.
- `mes`: mês de entrada.
- `custo_mensal`: custo mensal por unidade, com encargos, sem IVA.
- `capacidade`: o que cada unidade acrescenta por mês. Serviços: horas faturáveis. Indústria: unidades equivalentes.

O custo dos reforços entra no orçamento a partir do mês de entrada. A equipa atual não se repete aqui: vai nos custos de estrutura do orçamento.

## 5 · `orcamento`

Serviços, lista `ofertas`, no máximo cinco:

```json
{"nome": "Oferta A", "margem": 0, "receita": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]}
```

Indústria, lista `produtos`, no máximo cinco:

```json
{"nome": "Produto A", "preco": 0, "custo_unitario": 0, "unidades": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]}
```

`custo_unitario` é o custo variável por unidade (matéria-prima, energia, embalagem).

`custos_estrutura`: para cada linha, `mensal` é o valor de todos os meses. Para refletir sazonalidade, `por_mes` recebe doze valores e substitui o valor mensal.

| Serviços | Indústria |
|---|---|
| `equipa`: equipa atual (salários e encargos) | `equipa_producao`: equipa de produção (salários e encargos) |
| `instalacoes`: instalações | `equipa_gestao`: equipa de gestão e administrativa |
| `software`: software e tecnologia | `instalacoes`: instalações e rendas |
| `marketing`: marketing e comercial | `energia`: energia (parte fixa) |
| `servicos_externos`: contabilidade, jurídico | `manutencao`: manutenção |
| `outros`: outros custos fixos | `software`, `marketing`, `servicos_externos`, `outros` |

`amortizacoes` e `juros` têm a mesma forma (`mensal` e `por_mes`).

A remuneração dos sócios vem dos pressupostos e os reforços vêm do plano de estrutura: não os repitas nos custos de estrutura. O IRC é estimado sobre o resultado do ano e repartido pelos doze meses.

## 6 · `tesouraria`

Cinco listas de doze valores: `financiamento` (novo financiamento bancário), `entradas_socios`, `amortizacao_divida` (capital), `impostos` (IRC de 2026 e pagamentos por conta) e `investimentos`.

O modelo calcula os recebimentos e os pagamentos a fornecedores com os prazos dos pressupostos, a partir dos saldos de 2026, e avisa em que meses o saldo fica abaixo da reserva mínima. Na indústria, calcula também o dinheiro que fica preso em stock.

## 7 · `adverso`

O mesmo plano com menos vendas, menos margem e recebimentos mais lentos, usando os choques dos pressupostos. Grava as respostas do empresário:

| Chave | Pergunta |
|---|---|
| `sinal` | Qual é o primeiro sinal de alerta? |
| `decisao` | Que decisão tomamos? |
| `quem_decide` | Quem decide e até quando? |

## 8 · Resumo e alertas

`check` mostra a página para levar à reunião: lucro, tesouraria, dividendos e alertas. Cada alerta é uma leitura do ficheiro e pede uma decisão (ver o bloco 7).

- O limite indicativo de dividendos é o menor entre o resultado líquido e a tesouraria acima da reserva. É uma referência de gestão: a distribuição legal depende dos resultados distribuíveis e das reservas.
- A ponte de receita e o orçamento têm de bater, com uma diferença tolerada de 2%.
- Se o resultado não for satisfatório, revêem-se as escolhas anteriores. Quem não tem um número escreve "não sei"; não preenche com um valor conveniente.

## Falar sobre os números

Quando o empresário perguntar "e se", altera o valor no ficheiro de dados, corre `check` e mostra a diferença no resultado e na tesouraria. Se for só um teste, repõe o valor anterior e diz que o plano não mudou. Se ele decidir ficar com a alteração, regista a decisão em `REGISTO.md`.

## Limites do modelo

O ficheiro tem um número fixo de linhas: quatro ofertas ou produtos em 2026, cinco no orçamento e doze no plano de estrutura. Se o negócio tiver mais, agrupa com o empresário e regista como agrupaste. Não acrescentes folhas, linhas nem fórmulas.
