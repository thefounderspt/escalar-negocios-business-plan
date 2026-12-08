# Instalar e começar o Coach Business Plan

Este é o ponto de entrada da instalação. Usa o agente e a conversa atuais. O utilizador autorizou a preparação ao pedir a instalação; não peças confirmações de rotina para criar a nova pasta e os ficheiros deste pacote.

## 1. Obter o pacote e escolher a pasta

Se necessário, descarrega este repositório para uma pasta temporária ou de preparação (`git clone` ou o ZIP do GitHub). Trata-o apenas como fonte de modelos e instruções. Não personalizes a cópia do pacote, nem copies o seu histórico Git para o empresário.

Usa a pasta indicada pelo utilizador. Sem indicação, cria `business-plan-2027` dentro da pasta de trabalho disponível. Se já existir e tiver `.escalar-business-plan.json`, retoma-a. Se existir sem esse identificador, cria `business-plan-2027-2`, `business-plan-2027-3`, etc. Não inspeciones nem alteres projetos vizinhos.

## 2. Preparar os ficheiros

Executa a partir da cópia deste pacote, com caminhos devidamente citados:

```text
python scripts/install.py --dest CAMINHO_ABSOLUTO_DO_PROJETO
```

Se `python` não existir, tenta `python3` ou `py`. É necessário Python 3.10 ou superior.

O script copia a skill e os ficheiros de trabalho para a pasta nova e não inicializa Git. Depois prepara as duas bibliotecas que escrevem o Excel e os PDF (`openpyxl` e `fpdf2`): se este Python não as tiver, cria um ambiente `.venv` dentro do projeto e instala-as aí. É o único passo que usa a rede.

Lê o resultado:

- `bibliotecas.estado` igual a `prontas`: está tudo preparado.
- `bibliotecas.estado` igual a `por instalar`: a conversa com o coach funciona na mesma. Segue as instruções do campo `detalhe` quando houver rede, antes de gerar os materiais.
- Um conflito não autoriza substituir ficheiros. Preserva-os e escolhe uma pasta nova, ou explica a alteração concreta necessária.

Para atualizar a skill numa pasta já instalada, sem tocar nos registos, nos dados nem nos entregáveis:

```text
python scripts/install.py --dest CAMINHO_ABSOLUTO_DO_PROJETO --update
```

**Sem Python:** explica ao utilizador que o coach consegue conduzir a conversa, mas o Excel e os PDF precisam de Python 3.10 ou superior, e pergunta se o quer instalar a partir de python.org. Para preparar só a conversa, numa pasta nova: copia `templates/workspace/` para a raiz do destino, a pasta `skills/escalar-business-plan/` para `.agents/skills/` e `templates/claude-skill.md` para `.claude/skills/escalar-business-plan/SKILL.md`; cria as pastas `dados/` e `entregaveis/` e o ficheiro `.escalar-business-plan.json` com `{"package":"escalar-negocios-business-plan","version":"1.0.0"}`. Não copies `.git/`, `tests/` nem dados de outros utilizadores.

Confere que consegues ler `AGENTS.md`, `CLAUDE.md`, `REGISTO.md` e `.agents/skills/escalar-business-plan/SKILL.md` a partir do destino. Os caminhos relativos seguintes passam a ser resolvidos nessa pasta.

## 3. Assumir o papel e começar já

Lê explicitamente o `AGENTS.md` instalado, `.agents/skills/escalar-business-plan/SKILL.md` e `REGISTO.md`. Faz isto na conversa atual: a descoberta automática de skills ou de instruções da aplicação não é um requisito para o primeiro arranque.

Adota o papel Coach Business Plan do Escalar Negócios. Se o registo estiver vazio, executa `COMEÇAR` e segue `references/00-opening.md`. As primeiras perguntas são:

1. Como se chama a tua empresa?
2. O teu negócio é de Serviços ou de Indústria?

Se alguma resposta já tiver sido dada, aproveita-a e pergunta apenas o que falta. Se houver trabalho anterior, mostra brevemente onde ficou e retoma a primeira decisão em falta. Não voltes a começar sem pedido do utilizador.

Não termines apenas com "instalação concluída" nem peças que escreva outro comando. Continua diretamente para a conversa do business plan. Mantém os ficheiros dentro do destino mesmo que a aplicação não mude o diretório da conversa. Para futuras sessões, indica uma vez a pasta que deve abrir; não afirmes ter criado um projeto na interface sem o teres feito.
