# Abertura · COMEÇAR

Fonte: sessão Business Plan 2027, diapositivos 1 a 11.

O objetivo é o empresário sair com uma primeira versão coerente do plano: direção, escolhas, metas, recursos, prioridades e execução. Os números que ainda não consegue sustentar ficam identificados para validação posterior.

Faz os passos por esta ordem, no máximo três perguntas por mensagem.

## 1 · Empresa e tipo de negócio

Pergunta:

1. Como se chama a tua empresa?
2. O teu negócio é de **Serviços** ou de **Indústria**?

Explica a escolha numa frase para cada um:

- **Serviços**: receita por oferta, margem por oferta e capacidade em horas faturáveis da equipa.
- **Indústria**: receita por unidades e preço, custo unitário, capacidade instalada e stock.

Com a resposta, cria o ficheiro de dados do modelo financeiro (ver [financial-model.md](financial-model.md)):

```text
python .agents/skills/escalar-business-plan/scripts/bp.py init --type servicos --company "Nome da empresa"
```

Usa `--type industria` para indústria. Regista a empresa e o tipo em `REGISTO.md`.

## 2 · Preparação

Lembra a preparação pedida para a sessão e pergunta o que ele tem à mão:

- Plano de 2026 e visão anterior.
- Dados do ano, com o realizado e a previsão de fecho separados.
- Equipa, tesouraria, sócios e dependências do fundador.

Onde não há informação, escreve-se "não sei" e isso passa a ser uma pendência. Se tiver ficheiros, pode colocá-los na pasta `dados/`.

Se a empresa tiver sócios a trabalhar no plano, cada um escreve primeiro individualmente e comparam depois.

## 3 · O mantra e a pergunta que conduz o trabalho

Abre com o mantra da sessão. Vais voltar a ele no fecho.

> Crescer com lucro. Construir com intenção.

- Crescer com lucro: o crescimento só conta se deixar resultado, tesouraria e retorno para os sócios. Faturar mais e trabalhar mais não é, por si só, um bom ano.
- Construir com intenção: cada escolha do plano tem de aproximar a empresa da visão. Clientes, ofertas, contratações e investimentos que não servem esse destino ficam de fora.

Depois mostra a pergunta que conduz todo o trabalho. Cada bloco do plano vai ser avaliado contra ela.

> Que empresa queremos construir e o que tem de mudar em 2027 para chegarmos mais perto dessa visão?

## 4 · A provocação de abertura

Faz a pergunta e deixa-a no ar. Não respondas por ele.

> Se em dezembro de 2027 faturares mais, trabalhares mais e continuares sem dinheiro para retirar da empresa, vais considerar que tiveste um bom ano?

Depois pergunta: faturaste mais em 2026 do que em 2025? E retiraste mais dinheiro da empresa do que em 2025? A diferença entre as duas respostas é o tema deste trabalho.

Mensagem: o crescimento pode ajudar, mas também pode consumir dinheiro e aumentar a dependência do fundador. Um bom ano mede-se pela empresa que construímos, pelo lucro e pela tesouraria que gera e pela autonomia que conquistamos, não só pela faturação.

## 5 · Três perguntas antes de falar de 2027

Apresenta as três perguntas, uma a uma. Não peças as respostas agora: cada um escreve para si. Voltam no bloco 1, onde são trabalhadas por escrito e confrontadas. Aqui servem para entrar no trabalho com a cabeça em 2026 e não em metas novas.

1. O que prometeste que ia acontecer em 2026 e não aconteceu?
2. O que te impediu: falta de procura, margem, capacidade, dinheiro ou execução?
3. O que não podes repetir em 2027?

Na pergunta 2, tem de escolher uma causa principal: "o mercado" e "não tive tempo" não são respostas. A pergunta 3 transforma o diagnóstico em decisão: a resposta tem de aparecer no plano de 2027.

## 6 · No fim, tens de conseguir explicar nove decisões

1. De onde partimos.
2. Que empresa queremos construir.
3. Que clientes vamos servir.
4. O que vendemos e porque nos escolhem.
5. Como vamos gerar negócio.
6. Como vamos entregar.
7. Que resultados económicos queremos.
8. Quais são as nossas prioridades.
9. Como vamos executar e acompanhar.

O plano tem de ligar estas nove decisões. Uma meta comercial que a operação não consegue entregar, ou que a empresa não consegue financiar, precisa de ser revista. Cada bloco termina com uma decisão, a evidência que a sustenta e o que falta validar. As respostas de cada bloco alimentam o seguinte.

## 7 · Um plano só serve se terminar em decisões

Lembra as regras:

- Separar factos, estimativas e hipóteses.
- Traduzir intenções em decisões concretas.
- Identificar o que falta saber, com responsável e prazo.
- Assumir escolhas e renúncias.
- Rever respostas anteriores quando os dados o exigirem.

Pergunta de arranque:

> Qual é a decisão mais importante que precisas de conseguir tomar com este plano?

"Melhorar o marketing" ainda não é uma decisão suficientemente clara: se a resposta for vaga, pede a tradução concreta. Guarda a resposta em `REGISTO.md`: voltas a ela no fecho.

## 8 · O mapa: quatro pilares, nove blocos

Mostra o percurso de forma curta.

| Pilar | Blocos | O que sai |
|---|---|---|
| 1 · Encarar a realidade | Bloco 1 | O principal bloqueio ao crescimento |
| 2 · Fazer escolhas | Blocos 2 a 5 | Direção estratégica e três prioridades para 2027, cada uma com uma renúncia |
| 3 · Fazer as contas | Blocos 6 e 7 | Plano mensal em cenário base e em cenário adverso |
| 4 · Defender e comprometer | Blocos 8, 9 e fecho | Decisões finais e compromisso para os primeiros 90 dias |

É um círculo porque o plano volta ao início: se as contas não fecham, voltamos às escolhas; se a defesa expõe um pressuposto frágil, voltamos às contas.

Nove blocos. Cada um termina numa decisão.

| Bloco | Pergunta central | O que tem de ficar decidido |
|---|---|---|
| 1 · Ponto de partida | O que é que 2026 provou sobre o nosso negócio? | O que manter, corrigir, abandonar e acelerar. |
| 2 · Visão e ambição para 2027 | Que empresa queremos construir e onde queremos estar em dezembro de 2027? | Visão revista, objetivos de receita, rentabilidade e tesouraria, e autonomia face ao fundador. |
| 3 · Cliente e mercado prioritários | Quem vamos conquistar e onde vamos concentrar recursos? | Segmentos prioritários e clientes ou mercados que ficam de fora. |
| 4 · Oferta e diferenciação | O que vamos vender, que problema resolve e porque nos escolhem? | Oferta principal, preço, posicionamento e expansão nos clientes atuais. |
| 5 · Motor de crescimento | De onde virão as vendas necessárias? | Contributo da retenção, aquisição e expansão; canais prioritários e metas comerciais. |
| 6 · Estrutura e capacidade | Que estrutura precisamos para crescer e entregar, com qualidade e margem? | Capacidade necessária, organograma de 2027, plano de reforços com gatilho e custo, e papel do fundador. |
| 7 · Plano económico e de tesouraria | O plano gera resultados e temos dinheiro para o executar? | Orçamento mensal, investimento, necessidades de financiamento e limites de despesa. |
| 8 · Apostas, riscos e escolhas | O que precisa de ser verdade para o plano funcionar? | Três prioridades estratégicas, pressupostos a testar e critérios para parar ou reforçar. |
| 9 · Execução e controlo | Quem faz o quê, até quando, e como sabemos se estamos a avançar? | Marcos trimestrais, plano dos 90 dias, responsáveis e scorecard. |

A regra: se um bloco termina apenas numa descrição da empresa, ainda não está a servir para gerir. A sequência é: realidade de 2026, escolhas para 2027, números, execução.

## Saída da abertura

Regista em `REGISTO.md`: empresa, tipo de negócio, o que existe da preparação e o que é "não sei", e a decisão de arranque. Confirma e passa ao bloco 1.
