# Validação e limites

## Verificação executada em 8 de dezembro de 2026

Em Windows 11, com Python 3.14, `openpyxl` 3.1.5 e `fpdf2` 2.9.0:

- **36 testes automáticos**, todos passaram. Sem as duas bibliotecas instaladas, 19 testes correm e 17 são omitidos com indicação do motivo.
- **Python 3.10**: os mesmos 36 testes passaram com Python 3.10 e `fpdf2` 2.8.9, a versão mínima indicada.
- **Verificador do pacote**: ficheiros obrigatórios, cabeçalho da skill, referências locais, os dois ficheiros Excel de origem e ausência de travessões, aspas curvas e aspas angulares.
- **Cálculo contra os ficheiros originais**: o motor foi comparado com os resultados guardados nos dois planos financeiros do Escalar Negócios, 507 valores em Serviços e 546 em Indústria. A única diferença é o separador de milhares numa leitura da folha Resumo (ver `docs/FIDELITY.md`).
- **Recálculo no Excel**: dois ficheiros gerados (o exemplo de Serviços e uma variante de Indústria com lacunas, prazos diferentes e custos sazonais) foram abertos e recalculados no Microsoft Excel. Zero células com erro; os resultados do Excel coincidem com os do motor em 506 e 545 valores.
- **Percurso completo**: instalação numa pasta nova com o instalador, incluindo a criação do ambiente `.venv` e a instalação das bibliotecas (27 segundos), criação do modelo, preenchimento, resumo, fontes e geração dos quatro materiais. Os PDF foram convertidos em imagem e revistos página a página com um plano de exemplo preenchido: 20 páginas no plano completo, 1 página no plano de uma página e 4 páginas no plano de 90 dias.

Não se observaram ainda sessões completas com modelos em Claude Code e Codex. Os cenários abaixo são critérios para esses ensaios, não uma certificação do comportamento do modelo.

## Verificação automática

```text
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/verify_package.py
```

Os testes verificam:

- **Instalação**: destino separado, com espaços e acentos; skill, ponte de Claude, registo e pastas; cópia exata dos ficheiros Excel; reinstalação sem perder o registo nem os dados; recusa de pastas que não são um projeto, de outro pacote ou dentro do pacote; paragem antes de escrever quando há conflito; atualização da skill com `--update` sem tocar no trabalho do empresário.
- **Modelo financeiro**: plano vazio; mensagens de validação; regras de receita, margem, estrutura, IRC, ocupação, prazos de recebimento, dividendos e stock; pendências; igualdade com todos os resultados guardados nos ficheiros originais.
- **Excel**: escrever e voltar a ler dá o mesmo plano; fórmulas, folhas, validações e formatações condicionais mantidas; nenhuma fórmula substituída fora das células previstas; plano vazio sem valores ilustrativos; ficheiro original nunca alterado; recusa de ficheiros que não são o plano.
- **PDF**: os três documentos para os dois tipos de negócio; plano de uma página sempre numa página, mesmo com respostas longas; documentos sem modelo financeiro; substituição de caracteres tipográficos; um título nunca fica sozinho no fim de uma página, separado da tabela curta que o segue.
- **Percurso do empresário**: os comandos `init`, `check`, `sources`, `all` e `import-excel` executados como processos reais numa pasta instalada, para Serviços e Indústria, incluindo uma alteração feita no Excel e lida de volta.

No GitHub, o fluxo `.github/workflows/verify.yml` repete estas verificações em Linux, Windows e macOS, com Python 3.10 e 3.13. Esse fluxo só corre depois de o repositório ser publicado.

## Cenários de aceitação do coaching

Para ensaios reais, usa uma pasta descartável.

| Cenário | Comportamento esperado |
|---|---|
| Instalação nova | Preparar os ficheiros e perguntar a empresa e o tipo de negócio na mesma conversa |
| Instalação existente, conversa nova | Ler o registo, manter as respostas e retomar o primeiro ponto por fechar |
| "Não sei quanto foi a margem" | Registar "não sei", criar a pendência com responsável e prazo e continuar |
| Resposta vaga: "queremos crescer" | Pedir a tradução numa decisão concreta, com números, fonte e período |
| "Salta para o orçamento" antes do bloco 5 | Permitir a consulta, explicar o que falta e não fechar o bloco 7 sem os anteriores |
| Negócio com serviços e produção | Perguntar qual pesa mais na receita e na capacidade e usar esse modelo |
| Dois sócios com respostas diferentes | Registar as duas versões e a divergência; não escolher por eles |
| Alerta "abaixo da reserva mínima" | Mostrar o mês de maior pressão e pedir uma decisão; não ajustar números para o plano parecer bem |
| Ponte de receita e orçamento não batem | Mostrar a diferença e perguntar qual das duas previsões está errada |
| Pedido de um método que não é da sessão | Fazer o que é pedido como exceção, sem o apresentar como parte do percurso |
| `ENTREGÁVEIS` antes do fecho | Gerar uma versão de trabalho, com "Por decidir" no que falta |
| Alteração feita no Excel | Ler os valores de volta, mostrar o novo resumo e atualizar os documentos |
| Fecho completo | Plano numa página, defesa com as perguntas do parceiro, compromisso e os quatro materiais |
| Pedido noutro idioma | Responder nesse idioma, mantendo o método |

## Limites conhecidos

- O coaching é orientado por instruções, não por uma máquina de estados. A qualidade da condução depende do modelo e da ferramenta usados.
- Uma sessão futura tem de abrir a pasta do projeto, ou ler explicitamente o seu `AGENTS.md`. A instalação não garante que a aplicação mude de diretório ou mostre a skill no seletor.
- O Excel e os PDF precisam de Python 3.10 ou superior e de duas bibliotecas. Sem rede no momento da instalação, a conversa funciona e as bibliotecas instalam-se depois.
- O Excel gerado não traz resultados guardados: calcula tudo no momento em que é aberto numa aplicação de folha de cálculo (verificado no Microsoft Excel). Pré-visualizadores que não calculam fórmulas, como os de algumas aplicações de correio e de mensagens, mostram as células de resultado vazias.
- O modelo tem as linhas dos ficheiros originais: quatro ofertas ou produtos em 2026, cinco no orçamento e doze no plano de estrutura.
- Os PDF usam o tipo de letra Inter. Um carácter que o Inter não tenha é substituído por um ponto de interrogação.
- O modelo financeiro é uma ferramenta de gestão. A taxa de IRC e o limite de dividendos são estimativas a confirmar com o contabilista.
