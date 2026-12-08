# Bloco 7 · Plano económico e de tesouraria

Fonte: diapositivos 49 a 56. Pilar 3, fazer as contas. Folhas `Pressupostos`, `Orçamento`, `Tesouraria`, `Cenário adverso` e `Resumo` do plano financeiro.

**Pergunta central:** O plano gera resultados e temos dinheiro para o executar?

**Decidir:** o orçamento, o investimento, o financiamento e os limites de despesa.

Pergunta de entrada: depois de pagar a operação e financiar o negócio, o que queremos que sobre?

## O plano compensa e é financiável?

O objetivo do bloco é testar a viabilidade e definir o resultado financeiro pretendido, incluindo retorno para os sócios. A receita mostra o volume de negócio. Precisamos também de perceber o que sobra, quando o dinheiro entra e quanto tem de permanecer na empresa. A componente financeira exige lucro, tesouraria e retorno para os sócios, sem reduzir todo o plano a isso.

A faturação é só o início da conta. Depois de entregar, pagar a estrutura, remunerar os sócios e financiar o negócio, que resultado queremos gerar?

| | O que é |
|---|---|
| 1 · Remuneração | O que os sócios recebem pela função que desempenham. |
| 2 · Lucro | O que sobra depois de todos os custos e impostos. |
| 3 · Tesouraria | O dinheiro que existe de facto, depois de receber e pagar. |
| 4 · Reinvestimento | O que fica para financiar as apostas. |
| 5 · Dividendos | O retorno distribuído aos sócios. |

Precisamos de saber quanto resultado gera, quando se transforma em dinheiro e quanto pode ficar para os sócios. Separa explicitamente remuneração pelo trabalho, lucro, tesouraria disponível e dividendos. Se o lucro só existe porque os sócios trabalham abaixo de uma remuneração adequada à função, a rentabilidade do negócio está sobrestimada.

## 1 · Cada escolha anterior tem uma consequência financeira

Os números não se inventam neste bloco: resultam das escolhas de cliente, oferta, crescimento e operação.

| Origem | Consequência financeira |
|---|---|
| Clientes, preços e volume | Receita |
| Oferta e forma de entrega | Custos de entrega e margem |
| Plano de estrutura (bloco 6) | Custos de funcionamento |
| Capacidades a construir | Investimento |
| Condições comerciais | Recebimentos e pagamentos |
| Financiamento existente | Compromissos financeiros |

Pergunta-lhe:

- O mix de vendas melhora ou deteriora a margem?
- Que custos entram antes de a receita chegar?
- A remuneração dos sócios está considerada?
- O resultado pretendido cabe nesta estrutura?

Conta de viabilidade, quando adequada ao negócio: receita necessária = (custos fixos + resultado operacional pretendido) a dividir pela taxa de margem de contribuição. Exemplo ilustrativo da sessão: 300 mil € de custos fixos, 100 mil € de resultado pretendido e 40% de margem exigem 1 M€ de receita. Esta conta ainda precisa de ser ligada ao resultado líquido e à tesouraria.

## 2 · Lucro, tesouraria e dividendos são três números diferentes

- **Lucro**: o resultado económico do negócio.
- **Tesouraria**: o dinheiro disponível, condicionado por recebimentos, pagamentos, investimentos e financiamento.
- **Dividendos**: o retorno distribuído aos sócios, dependente dos resultados distribuíveis e da capacidade financeira.

Ter lucro não significa ter esse dinheiro disponível. A intenção de distribuir dividendos tem de estar ligada ao que a empresa consegue gerar e suportar.

## 3 · Quanto dinheiro precisa de ficar na empresa?

Faz as perguntas três de cada vez:

- Se pagasses a alguém para fazer o teu trabalho, quanto lucro sobrava?
- Que crescimento de faturação pode piorar a margem?
- O que tens de pagar antes de receber?
- Estás a reinvestir com um propósito e um resultado esperado?
- Os sócios estão alinhados sobre reinvestir e distribuir?
- Que retorno pretendem retirar enquanto sócios?

Pergunta difícil: o negócio sustentou os sócios, ou foram os sócios que sustentaram o negócio?

Perguntas difíceis adicionais:

- Quanto queres receber do negócio e quanto é que o negócio consegue suportar?
- Queres reinvestir tudo por existir uma oportunidade concreta ou porque nunca definiste critérios?
- Estás a retirar dinheiro em excesso ou a aceitar indefinidamente não ter retorno?
- Se os sócios têm expectativas diferentes sobre dividendos, quando vão resolver isso?
- Que crescimento estás disposto a abdicar para proteger rentabilidade e tesouraria?
- O resultado justifica o esforço e o capital envolvidos?

## 4 · Primeira versão financeira de 2027

| Indicador | Meta ou estimativa | Base do cálculo | O que falta validar |
|---|---|---|---|
| Receita | | Plano comercial | |
| Margem | | Mix e custos | |
| Resultado | | Margem e estrutura | |
| Investimento | | Plano operacional | |
| Reserva de tesouraria | | Compromissos e risco | |
| Dividendos pretendidos | | Capacidade de distribuição | |
| Limite de despesa | por mês | Estrutura e investimento | |

Como trabalhar: manter definições consistentes; não contar custos duas vezes; identificar estimativas; registar os dados em falta; rever escolhas anteriores quando o resultado não for satisfatório. Não confundas um documento preenchido com um plano validado.

Na sessão saem números preliminares e lacunas identificadas, e o orçamento mensal detalhado exige trabalho posterior, com data e responsável. Aqui, o modelo financeiro mensal pode ser preenchido já ou numa conversa seguinte.

## 5 · Preencher o modelo financeiro mensal

Recolhe os valores pela ordem do plano financeiro e grava-os em `dados/modelo-financeiro.json` (campos e regras em [financial-model.md](financial-model.md)). As folhas 2026, Ponte de receita e Plano de estrutura já vêm dos blocos 1, 5 e 6.

**Pressupostos**

- Tesouraria inicial a 1 de janeiro de 2027 (vem das disponibilidades de 2026; pode ser alterada).
- Reserva mínima de tesouraria: o mínimo que a empresa nunca deve ter em bancos. Regra prática: 1 a 2 meses de custos fixos.
- Prazo médio de recebimento de clientes e de pagamento a fornecedores, em meses (0 a 3).
- Remuneração mensal dos sócios pelo trabalho (total, com encargos): quanto custaria pagar a alguém para fazer o trabalho dos sócios.
- Dividendos pretendidos em 2027 e mês de pagamento.
- Taxa de IRC estimada (com derrama). É uma estimativa: confirma com o contabilista.
- Limite mensal de custos de estrutura e limite de investimento anual: tetos que não se ultrapassam sem rever o plano.
- Capacidade (Serviços: preço médio por hora vendida, horas faturáveis disponíveis por mês, ocupação máxima saudável. Indústria: capacidade instalada, utilização máxima saudável e stock médio em meses de custos diretos).
- Choques do cenário adverso: variação nas vendas, variação na margem bruta em pontos percentuais e atraso adicional nos recebimentos em meses.

**Orçamento mensal**

- Serviços: receita mensal por oferta (até cinco) e margem bruta % de cada oferta.
- Indústria: unidades vendidas por mês e por produto (até cinco), preço unitário e custo variável unitário (matéria-prima, energia, embalagem).
- Custos de estrutura: valor mensal de cada linha. Pode ter valores diferentes em alguns meses, para refletir sazonalidade.
- Amortizações e juros mensais.

A receita total do orçamento tem de bater com a ponte de receita do bloco 5. A diferença tolerada é de 2%.

**Tesouraria**

- Novo financiamento bancário e entradas de dinheiro dos sócios, por mês.
- Amortização de capital da dívida, impostos pagos (IRC de 2026, pagamentos por conta) e investimentos, por mês.

Recebimentos, pagamentos a fornecedores, custos de estrutura, juros, dividendos e, na indústria, o aumento de stock são calculados pelo modelo.

Depois de gravar, corre:

```text
python .agents/skills/escalar-business-plan/scripts/bp.py check
```

Lê o resumo com ele, linha a linha. Cada alerta é uma leitura da folha Resumo e pede uma decisão. Usa as perguntas da sessão:

| Alerta da folha Resumo | Pergunta da sessão |
|---|---|
| Rever: a margem desce, ver mix e preços | O mix de vendas melhora ou deteriora a margem? |
| Prejuízo operacional: o plano não se paga | O resultado pretendido cabe nesta estrutura? |
| Fatura mais e ganha menos do que em 2026 | Onde é que este plano pode faturar mais e acabar com menos dinheiro? |
| Abaixo da reserva mínima | Qual o mês de maior pressão de tesouraria? |
| Dividendos: rever, excede o limite | Depois de financiar a operação e os investimentos, a intenção de dividendos continua realista? |
| Ultrapassa o limite mensal definido | A partir de que sinal travamos a despesa? |
| Ultrapassa o limite de investimento | Que investimento pode esperar? Qual compromete o negócio se for adiado? |
| Rever: a ponte e o orçamento não batem | A meta de receita tem de ter origem identificada, sem duplicar valores. Que parte da previsão está sustentada? |
| Num ano pior, a tesouraria fica abaixo da reserva | O plano continua viável se as vendas ficarem 15% abaixo? |
| Equipa ou produção acima do limite saudável: rever o plano de estrutura | O plano depende de capacidade real ou de todos trabalharem mais? |
| Mais dinheiro preso em stock do que em 2026 (indústria) | Quanto dinheiro fica preso em clientes ou stock? |

Quando o resultado não for satisfatório, revêem-se as escolhas anteriores. Quem não tem um número escreve "não sei"; não preenche com um valor conveniente.

## 6 · E se o plano correr pior?

Escolhe com ele um choque: menos vendas, margem inferior, recebimentos mais lentos, perda de um cliente importante ou aumento de custos. O modelo calcula o cenário adverso com os choques definidos nos pressupostos.

Responde com ele:

- O que acontece ao resultado?
- O que acontece à tesouraria?
- Qual é o primeiro sinal de alerta?
- Que decisão tomamos? Quem decide e até quando?

Grava o sinal, a decisão e quem decide na secção `adverso` do modelo.

Perguntas difíceis:

- O plano continua viável se as vendas ficarem 15% abaixo?
- Qual o mês de maior pressão de tesouraria?
- Quanto dinheiro fica preso em clientes ou stock?
- Que investimento pode esperar? Qual compromete o negócio se for adiado?
- Depois de financiar a operação e os investimentos, a intenção de dividendos continua realista?

Onde é que este plano pode faturar mais e acabar com menos dinheiro?

## Fecho do bloco

Saída do bloco: metas financeiras preliminares, intenção de dividendos, necessidades de financiamento e ajustes ao plano.

O plano económico sai daqui com limites. Regista e confirma:

- Orçamento mensal (primeira versão).
- Investimento.
- Necessidades de financiamento.
- Limites de despesa: o teto de custos fixos e de investimento que não se ultrapassa sem rever o plano. A partir de que sinal travamos a despesa?
- Reserva de tesouraria.
- Intenção de dividendos.

> O orçamento mensal fica concluído até ________, por ________.

Se o orçamento mensal não ficar completo nesta conversa, fica com data e responsável nas pendências, e retoma-se numa sessão seguinte. Quando estiver completo, gera o Excel (ver [deliverables.md](deliverables.md)).

Transição: nem todas as ideias cabem nos recursos disponíveis. Vamos escolher as apostas que ficam.
