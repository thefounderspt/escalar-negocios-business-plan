# Correspondência com a sessão e os planos financeiros

Este pacote traduz três materiais do Escalar Negócios para um projeto local com uma skill. O conteúdo desses materiais governa tudo; as adaptações técnicas estão listadas no fim.

## Fontes

- **Business Plan 2027 · Escalar Negócios**, apresentação de 74 diapositivos, incluindo as notas do orador: narrativa, ordem dos blocos, perguntas, exercícios, tabelas, perguntas difíceis, saídas de cada bloco e fecho.
- **Business Plan 2027 - Plano Financeiro - Serviços**, ficheiro Excel com nove folhas: modelo financeiro mensal para negócios de serviços.
- **Business Plan 2027 - Plano Financeiro - Indústria**, ficheiro Excel com nove folhas: modelo financeiro mensal para negócios de indústria.
- Indicações do responsável pelo projeto: entregar a parte teórica na sessão e continuar no agente com a mesma narrativa; os quatro materiais finais; escolha entre Serviços e Indústria; saídas em PDF e Excel; instalação com uma mensagem; identidade do Escalar Negócios nos PDF.

A apresentação não é distribuída neste repositório. Os dois ficheiros Excel são distribuídos sem alterações, porque são o modelo do entregável.

## Os quatro materiais

| Material pedido | Origem no material | Implementação |
|---|---|---|
| Business plan completo: tudo detalhado | As saídas e as tabelas dos nove blocos e do fecho (diapositivos 12 a 73) | `assets/business-plan-completo.md` e `scripts/pdf.py` |
| Business plan de uma página: direção, escolhas e metas | "O business plan de 2027 numa página" (diapositivos 69 e 70) | `assets/business-plan-uma-pagina.md` |
| Modelo financeiro mensal: resultados e tesouraria | Os dois ficheiros Excel | `assets/financial-plan-services.xlsx`, `assets/financial-plan-industry.xlsx`, `scripts/workbook.py` |
| Plano de execução de 90 dias: ações, responsáveis, prazos e indicadores | Bloco 9 e compromisso do fecho (diapositivos 62 a 68 e 72) | `assets/plano-90-dias.md` |

## Ordem e correspondência

Os caminhos são relativos a `skills/escalar-business-plan/`.

| Etapa | Diapositivos e notas | Folhas do plano financeiro | Implementação |
|---|---|---|---|
| Papel, mantra, pergunta condutora e regras | 2 a 11 | Como usar | `SKILL.md` |
| Abertura: tipo de negócio, preparação, provocação, três perguntas, mapa e pergunta de arranque | 1 a 11 | Como usar | `references/00-opening.md` |
| 1 · Ponto de partida | 12 a 18 | 2026 | `references/01-starting-point.md` |
| 2 · Visão e ambição | 19 a 25 | | `references/02-vision-and-ambition.md` |
| 3 · Cliente e mercado | 26 a 30 | | `references/03-customer-and-market.md` |
| 4 · Oferta e diferenciação | 31 a 35 | | `references/04-offer-and-differentiation.md` |
| 5 · Motor de crescimento | 36 a 40 | Ponte de receita | `references/05-growth-engine.md` |
| 6 · Estrutura e capacidade | 41 a 48 | Plano de estrutura | `references/06-structure-and-capacity.md` |
| 7 · Plano económico e de tesouraria | 49 a 56 | Pressupostos, Orçamento, Tesouraria, Cenário adverso, Resumo | `references/07-economic-plan-and-treasury.md` |
| 8 · Apostas, riscos e escolhas | 57 a 61 | | `references/08-bets-risks-and-choices.md` |
| 9 · Execução e controlo | 62 a 68 | | `references/09-execution-and-control.md` |
| Fecho: plano numa página, defesa e compromisso | 69 a 73 | Resumo | `references/10-closing.md` |
| Modelo financeiro | 49 a 56 | As nove folhas | `references/financial-model.md`, `scripts/model.py`, `scripts/workbook.py` |

Cada referência reproduz, do seu bloco: a pergunta central, o que fica decidido, os exercícios pela ordem da sessão, as tabelas, as perguntas difíceis, o fecho do bloco e a transição. Os exemplos numéricos da sessão aparecem identificados como ilustrativos.

## O modelo financeiro

- O Excel entregue é uma cópia do ficheiro original do tipo escolhido. O código escreve apenas nas células de entrada. Fórmulas, folhas, formatos, validações e alertas ficam como no original.
- `scripts/model.py` repete as fórmulas das nove folhas para o agente poder ler o resumo e os alertas sem abrir o Excel. Os testes comparam o cálculo, valor a valor, com os resultados guardados nos dois ficheiros originais.
- Os nomes dos campos em `dados/modelo-financeiro.json` seguem os rótulos das folhas.
- Os textos dos alertas são os da folha Resumo, e as notas dos pressupostos são as da folha Pressupostos.

## Adaptações técnicas

Estas são as únicas diferenças face ao material, todas de forma e nenhuma de método:

1. **Parceiro de confronto.** Na sessão, o confronto faz-se em pares. Aqui o agente faz as perguntas do parceiro e não finge que houve avaliação por outras pessoas.
2. **Tempos da sessão.** Os minutos de cada exercício não foram transpostos: o empresário trabalha ao seu ritmo e retoma em várias conversas.
3. **Valores ilustrativos.** Os números de exemplo dos ficheiros Excel são apagados na cópia do empresário. Linhas sem resposta ficam vazias.
4. **Notas das folhas.** As notas que descrevem o exemplo ilustrativo (folhas Como usar, 2026, Ponte de receita, Plano de estrutura, Orçamento e Tesouraria) são substituídas, na cópia do empresário, por notas equivalentes sem referência ao exemplo.
5. **Nomes das linhas de receita.** Ficam escritos como "Oferta 1 · nome" ou "Produto 1 · nome".
6. **Leitura da reserva mínima.** O valor aparece com espaço como separador de milhares no resumo do agente e nos PDF.
7. **Documentos PDF.** A sessão define o conteúdo de cada material; a paginação e o desenho dos PDF são deste pacote, com as cores e o logótipo da apresentação. O tipo de letra é o Inter, o mesmo da apresentação, incluído no pacote com a sua licença (SIL Open Font License 1.1).
8. **Comandos, registo e ficheiro de dados.** `COMEÇAR`, `ONDE ESTOU` e os restantes comandos, o `REGISTO.md` e o `dados/modelo-financeiro.json` existem para guardar e retomar o trabalho entre conversas.
9. **Marcas F, E e H.** Abreviam a regra da sessão de separar factos, estimativas e hipóteses.
10. **Modelo mensal dentro do bloco 7.** Na sessão, o bloco 7 fecha com números preliminares e o orçamento mensal fica para trabalho posterior, com data e responsável. Aqui, depois da tabela "Primeira versão financeira de 2027", o agente pode preencher logo o modelo mensal com o empresário, pela ordem de preenchimento do ficheiro. As perguntas usadas para ler os alertas são as da sessão.
11. **Escolha entre Serviços e Indústria.** É a primeira pergunta da abertura, a pedido do responsável pelo projeto. As descrições de cada tipo são as da folha "Como usar".
12. **Identificação do Escalar Negócios.** A frase que identifica a empresa e os seus responsáveis vem do pacote Coach GTM do Escalar Negócios, não da apresentação.
13. **Forma dos documentos.** O plano de uma página junta à tabela da sessão os números-chave do modelo e a frase de compromisso do fecho. O plano de 90 dias inclui uma tabela "A primeira semana", construída com duas perguntas do bloco 9 ("Quem faz o quê?" e "Que atividade sai da agenda para esta entrar?"). O organograma, que na sessão se desenha em papel, fica em tabela com as oito linhas do diapositivo 44. Os marcos trimestrais aparecem em quatro colunas, uma por trimestre.

## O que não entra

Não há outros frameworks, questionários, pontuações, modelos financeiros nem conteúdos de outras fontes. Se a sessão ou os ficheiros mudarem, atualizam-se primeiro as referências e os ficheiros Excel, e só depois o código.
