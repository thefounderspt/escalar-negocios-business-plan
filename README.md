# Coach Business Plan 2027 · Escalar Negócios

Constrói o Business Plan 2027 da tua empresa com a mesma narrativa da sessão do Escalar Negócios: **Escolher, Financiar e Executar**. O coach conduz-te em estilo de entrevista, bloco a bloco, e no fim gera os teus materiais em PDF e Excel.

Sessão e planos financeiros do **Escalar Negócios**, empresa de educação empresarial de **João Cortinhas e Vítor Brandão**. Português de Portugal, salvo se pedires outro idioma.

> Crescer com lucro. Construir com intenção.

## Começar com uma mensagem

Copia esta mensagem para o agente com acesso a ficheiros que já utilizas (Claude Code, Codex ou outro):

```text
Prepara o meu Business Plan 2027 a partir de https://github.com/jpmachado1189/escalar-negocios-business-plan. Lê o SETUP.md, cria o espaço de trabalho local, configura o Coach Business Plan do Escalar Negócios e começa logo a orientar-me, na mesma conversa.
```

Funciona num agente que trabalha com ficheiros no teu computador, como o Claude Code (por exemplo, no separador Code da aplicação Claude para computador) ou o Codex. No chat normal do Claude, em claude.ai ou na aplicação em modo de conversa, não funciona: aí o agente não consegue instalar nada nem criar ficheiros.

O agente prepara uma pasta própria e começa por perguntar o nome da empresa e se o negócio é de **Serviços** ou de **Indústria**. Se já tiveres um projeto instalado, retoma os registos existentes. Não precisas de instalar outro agente, criar uma conta ou fornecer uma chave de API a este pacote.

## O que levas no fim

| Material | O que contém | Formato |
|---|---|---|
| Business plan completo | Tudo detalhado | PDF |
| Business plan de uma página | Direção, escolhas e metas | PDF |
| Modelo financeiro mensal | Resultados e tesouraria | Excel |
| Plano de execução de 90 dias | Ações, responsáveis, prazos e indicadores | PDF |

Os PDF têm a identidade do Escalar Negócios. O Excel é o plano financeiro da sessão (Serviços ou Indústria), com as fórmulas originais, preenchido com os teus números.

## O percurso

| Pilar | Bloco | Pergunta central |
|---|---|---|
| 1 · Encarar a realidade | 1 · Ponto de partida | O que é que 2026 provou sobre o nosso negócio? |
| 2 · Fazer escolhas | 2 · Visão e ambição | Que empresa queremos construir e onde queremos estar em dezembro de 2027? |
| 2 · Fazer escolhas | 3 · Cliente e mercado | Quem vamos conquistar e onde vamos concentrar recursos? |
| 2 · Fazer escolhas | 4 · Oferta e diferenciação | O que vamos vender, que problema resolve e porque nos escolhem? |
| 2 · Fazer escolhas | 5 · Motor de crescimento | De onde virão as vendas necessárias? |
| 3 · Fazer as contas | 6 · Estrutura e capacidade | Que estrutura precisamos para crescer e entregar, com qualidade e margem? |
| 3 · Fazer as contas | 7 · Plano económico e de tesouraria | O plano gera resultados e temos dinheiro para o executar? |
| 4 · Defender e comprometer | 8 · Apostas, riscos e escolhas | O que precisa de ser verdade para o plano funcionar? |
| 4 · Defender e comprometer | 9 · Execução e controlo | Quem faz o quê, até quando, e como sabemos se estamos a avançar? |

Antes do bloco 1 há a abertura. Depois do bloco 9 há o fecho: o plano numa página, a defesa do plano e o teu compromisso para 2027.

Cada bloco termina numa decisão escrita e confirmada por ti. Quem não tem um número escreve "não sei", e isso passa a pendência com responsável e prazo.

## Comandos

Podes falar normalmente ou escrever: `COMEÇAR`, `ONDE ESTOU`, `BLOCO 1` a `BLOCO 9`, `MODELO FINANCEIRO`, `UMA PÁGINA`, `PLANO 90 DIAS`, `PENDÊNCIAS`, `FECHO` e `ENTREGÁVEIS`.

Também podes conversar sobre o plano a qualquer momento: pedir uma explicação, testar "e se as vendas ficarem 15% abaixo?" ou rever uma decisão anterior.

## O que fica no teu computador

- `REGISTO.md`: o estado, as decisões de cada bloco, as pendências e as hipóteses.
- `dados/modelo-financeiro.json`: os números do modelo financeiro. Podes pôr em `dados/` os teus próprios ficheiros (plano de 2026, balancetes).
- `entregaveis/`: os quatro materiais.

Os teus registos não são enviados para este repositório. Como acontece com qualquer agente, o conteúdo lido fica sujeito ao tratamento de dados da ferramenta que escolheres.

## Requisitos

Um agente que leia e escreva ficheiros e Python 3.10 ou superior. O instalador prepara sozinho as duas bibliotecas que escrevem o Excel e os PDF (`openpyxl` e `fpdf2`), num ambiente `.venv` dentro da tua pasta.

O modelo financeiro é uma ferramenta de gestão. A taxa de IRC e o limite de dividendos são estimativas: confirma com o teu contabilista.

## Para verificar ou manter o pacote

```text
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/verify_package.py
```

Consulta a [correspondência com a sessão e os planos financeiros](docs/FIDELITY.md) e os [limites da validação](docs/VALIDATION.md).

O pacote segue a licença do ficheiro `LICENSE`. O tipo de letra Inter, usado nos PDF, é distribuído com a SIL Open Font License 1.1: ver `skills/escalar-business-plan/assets/fonts/OFL.txt`.
