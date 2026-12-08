# Bloco 5 · Motor de crescimento

Fonte: diapositivos 36 a 40. Pilar 2, fazer escolhas. Folha `Ponte de receita` do plano financeiro.

**Pergunta central:** De onde virão as vendas necessárias?

**Decidir:** o contributo da retenção, expansão e aquisição, os canais e as metas.

Pergunta de entrada: que mecanismo concreto vai gerar o crescimento previsto?

## De onde vem o negócio

O objetivo do bloco é explicar como a empresa vai conquistar, reter e desenvolver clientes, sem resumir crescimento a aquisição. Uma meta comercial precisa de ter origem: o que fica, o que se perde, o que pode crescer na carteira atual e o que precisa de vir de novos clientes.

O crescimento vem de três fontes, não só de novos clientes:

| Fonte | O que é |
|---|---|
| 1 · Retenção | Preservar os clientes e a receita que já temos. |
| 2 · Expansão | Desenvolver a carteira atual: mais ofertas, mais âmbito, melhor preço. |
| 3 · Aquisição | Conquistar novos clientes no segmento prioritário. |

Uma meta de crescimento precisa de ter origem identificada e atividade capaz de a sustentar. Dizer "quero crescer 30%" não chega: tem de se mostrar quanto vem dos clientes atuais, de novos clientes, de alterações de preço ou de novas ofertas, e que recursos são necessários.

Pergunta: estás a investir em aquisição para compensar clientes que não consegues reter?

## 1 · Constrói a ponte de 2026 para 2027

| Componente | Valor | Contratado ou estimado |
|---|---|---|
| Base de receita que esperamos manter | | |
| (-) Perdas e reduções previstas | | |
| (+) Expansão nos clientes atuais | | |
| (+) Efeito das alterações de preço | | |
| (+) Receita de novos clientes | | |
| = Receita prevista de 2027 | | |

Para cada linha recolhe o valor, a classificação (**Contratado**, **Estimado** ou **Hipótese**) e "como sabemos". Grava em `dados/modelo-financeiro.json`, secção `ponte` (ver [financial-model.md](financial-model.md)).

Cuidados:

- Não duplicar valores.
- Separar receita contratada de estimada.
- Considerar quando cada venda gera receita.
- Em projetos, não assumir repetição automática. A base inclui apenas o trabalho contratado ou a repetição estimada, claramente identificada.

Pergunta: que parte desta previsão está sustentada e que parte depende de uma hipótese?

## 2 · O funil comercial para novos clientes

A receita de novos clientes é calculada no funil comercial:

- Novos clientes necessários em 2027.
- Receita média anual por novo cliente (ano completo).
- Fator de entrada ao longo do ano (50% se entram a meio do ano).
- Taxa de fecho sobre oportunidades qualificadas.

Receita de novos clientes = novos clientes x receita média anual x fator de entrada. Oportunidades qualificadas necessárias no ano = novos clientes a dividir pela taxa de fecho. Divide por 12 para ter as oportunidades por mês.

Exemplo ilustrativo da sessão: 20 clientes que geram, em média, 5.000 € de receita em 2027 acrescentam 100.000 €. Com uma taxa de fecho de 25% sobre oportunidades qualificadas, são necessárias 80 oportunidades. O passo seguinte é demonstrar como vão surgir.

## 3 · Traduz as metas em atividade comercial

| Canal ou origem | Resultado esperado | Atividade necessária | Responsável | Pressuposto |
|---|---|---|---|---|
| | | | | |
| | | | | |

Faz as contas com ele:

- Quantos novos clientes precisamos?
- Quantas oportunidades são necessárias?
- Que conversão estamos a assumir?
- Quantas reuniões, propostas ou contactos?
- Quem executa?
- Quanto custa?
- Quanto tempo até produzir receita?

Perguntas difíceis:

- Que canal demonstrou resultados em 2026?
- Que canal estás a escolher apenas porque está na moda?
- Onde perdes mais oportunidades: procura, qualificação, proposta, fecho ou acompanhamento?
- A equipa sabe explicar porque ganha e perde negócios?
- Que potencial da carteira atual está por trabalhar?
- Estás a adquirir clientes para compensar perdas que não resolveste?
- Se o fundador deixar de vender durante um mês, o que acontece?
- As conversões usadas são reais ou desejadas?
- Se o principal canal falhar, qual é a resposta?

## Fecho do bloco

Confronto: mostra-me como a atividade prevista produz o resultado. Onde está o salto que ainda não consegues explicar?

Regista e confirma:

- Contributo de retenção, expansão e aquisição.
- Até dois canais prioritários.
- Metas comerciais.
- Responsáveis.
- Hipótese mais importante a validar.

Transição: se as vendas acontecerem como planeado, conseguimos entregar?
