# Gerar os quatro materiais

No final, cada mentorado sai com:

| Material | O que contém | Ficheiro em `entregaveis/` |
|---|---|---|
| Business plan completo | Tudo detalhado | `Business Plan 2027 - Completo.pdf` |
| Business plan de uma página | Direção, escolhas e metas | `Business Plan 2027 - Uma Página.pdf` |
| Modelo financeiro mensal | Resultados e tesouraria | `Business Plan 2027 - Plano Financeiro.xlsx` |
| Plano de execução de 90 dias | Ações, responsáveis, prazos e indicadores | `Business Plan 2027 - Plano de 90 Dias.pdf` |

Os PDF têm a identidade do Escalar Negócios. O Excel é o plano financeiro do Escalar Negócios, com as fórmulas originais, preenchido com os números do empresário.

## Passos

Todos os comandos correm na pasta do projeto. Se `python` não existir, usa `python3` ou `py`.

**1 · Confirma os números**

```text
python .agents/skills/escalar-business-plan/scripts/bp.py check
```

Resolve os erros de validação. Os alertas não impedem a geração: ficam no plano como decisões por tomar.

**2 · Cria as fontes dos documentos**

```text
python .agents/skills/escalar-business-plan/scripts/bp.py sources
```

Cria em `entregaveis/fontes/` os três documentos de partida. Ficheiros que já existam não são alterados.

| Fonte | Documento |
|---|---|
| `business-plan-completo.md` | Business plan completo |
| `business-plan-uma-pagina.md` | Business plan de uma página |
| `plano-90-dias.md` | Plano de execução de 90 dias |

**3 · Escreve os três documentos**

Substitui cada `[texto]` pelo que está confirmado em `REGISTO.md` e segue as instruções em comentário no início de cada ficheiro.

- Usa as palavras e as decisões do empresário. Não acrescentes conteúdo que ele não confirmou.
- Mantém as marcas **(F)**, **(E)** e **(H)** onde ajudam a separar o que se sabe do que se estima.
- O que ainda não foi decidido fica "Por decidir". O que não se sabe fica "Não sei", com responsável e prazo.
- Números do modelo financeiro: usa os de `bp.py check`. As tabelas mensais entram sozinhas no PDF.
- Não deixes nenhum `[texto]` por substituir nem linhas de exemplo.
- Escreve com aspas direitas e pontuação simples.

Linhas especiais das fontes, que o PDF substitui por tabelas calculadas. Não as apagues:

| Linha | O que insere |
|---|---|
| `[[financeiro]]` | Resumo, ponte de receita, plano de estrutura, orçamento mensal, tesouraria mensal e cenário adverso |
| `[[indicadores]]` | Os números-chave de 2027 no plano de uma página |
| `[[resumo-financeiro]]` | A tabela do resumo, de 2026 para 2027 |
| `[[pendencias-financeiras]]` | Os dados de 2026 marcados "Não sei" |
| `[[pagina]]` | Mudança de página |

O plano de uma página tem de caber numa página: uma ou duas frases por linha.

**4 · Gera os ficheiros**

```text
python .agents/skills/escalar-business-plan/scripts/bp.py all
```

Gera o Excel e os três PDF. Para gerar só uma parte, usa `bp.py excel` ou `bp.py pdf`.

**5 · Verifica e mostra**

- Confirma que os quatro ficheiros existem em `entregaveis/`.
- Diz ao empresário onde estão e o que cada um contém, numa linha por ficheiro.
- Lembra que o Excel calcula os resultados quando é aberto, e que as células de texto azul são as que ele pode alterar.
- Regista a data de geração no histórico do `REGISTO.md`.

## Antes do fecho

Os materiais podem ser gerados a qualquer momento, quando o empresário pedir `ENTREGÁVEIS`. O que ainda não foi trabalhado fica "Por decidir". Diz ao empresário que é uma versão de trabalho. Volta a gerá-los sempre que uma decisão ou um número mudar.

## Depois de alterações no Excel

Se o empresário alterar valores diretamente no Excel:

```text
python .agents/skills/escalar-business-plan/scripts/bp.py import-excel
```

Lê os valores do Excel para `dados/modelo-financeiro.json` e guarda a versão anterior em `dados/historico/`. Depois corre `check`, atualiza as fontes se as decisões mudaram e gera de novo os PDF.

## Se algo falhar

| Mensagem | O que fazer |
|---|---|
| Faltam bibliotecas | Segue as instruções mostradas: criam o ambiente `.venv` do projeto com `openpyxl` e `fpdf2` |
| Não foi possível gravar | O ficheiro está aberto. Pede ao empresário para o fechar e repete |
| Valores inválidos | Corrige em `dados/modelo-financeiro.json` o campo indicado |
| Por escrever | Falta a fonte desse documento: corre `sources` e escreve-a |
