# Instruções para o repositório do Coach Business Plan

Este repositório distribui o pacote de instalação. Não é o registo do business plan de um empresário.

- Se o pedido for instalar ou começar o business plan, lê `SETUP.md` e prepara um espaço de trabalho separado. Depois lê explicitamente a skill instalada e começa na mesma conversa.
- Se o pedido for manter este pacote, respeita `docs/FIDELITY.md`: a sessão Business Plan 2027 e os dois planos financeiros do Escalar Negócios definem o racional, a ordem, as perguntas, as contas e as saídas. Não acrescentes conteúdo de outras fontes.
- O que o agente diz ao empresário e os ficheiros do empresário ficam em português de Portugal. Nomes de ficheiros do pacote, código e comentários ficam em inglês.
- Escreve com aspas direitas e pontuação simples: sem travessões, sem aspas curvas e sem aspas angulares. `scripts/verify_package.py` recusa esses caracteres.
- Mantém uma única versão canónica da skill em `skills/`. A ponte de Claude limita-se a encaminhar para a versão instalada.
- Os dois ficheiros Excel em `skills/escalar-business-plan/assets/` são os originais do Escalar Negócios. Não lhes alteres fórmulas, folhas nem formatos: o código só preenche células de entrada numa cópia.
- Antes de publicar alterações, executa os testes e `scripts/verify_package.py`. Não publiques dados, respostas ou materiais empresariais de participantes.
