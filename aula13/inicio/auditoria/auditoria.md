# Auditoria de implantação — AgroFeira de <seu nome>

Endereço público: https://<seu-usuário>.pythonanywhere.com
Repositório: <endereço>   ·   Commit auditado (7 caracteres): <código>

Cada verificação tem cinco itens: o que verifiquei, como verifiquei, a evidência, o resultado
e a documentação que sustenta. Falhar é um bom resultado, se for verdadeiro.

## Verificação 1 — Os e-mails do servidor não estão no repositório (dada: refaça no seu sistema)

- **O que verifiquei:** que a pasta `emails_enviados/` (dados do servidor, com nome e e-mail de compradores) nunca foi para o Git.
- **Como verifiquei:** `git ls-files | grep emails_enviados` (deve sair vazio) e `git log --all --oneline -- emails_enviados` (deve sair vazio), no repositório do Codespaces.
- **Evidência:** <cole a saída dos dois comandos e a linha `emails_enviados/` do `.gitignore`>
- **Resultado:** <passou | falhou | passou com ressalva> — <uma frase: o que um `git add .` faria sem o `.gitignore`>
- **Documentação que sustenta:** *gitignore*, do Git (https://git-scm.com/docs/gitignore): <uma frase sobre o que a página afirma e apoia a sua conclusão>

## Verificação 2 — <título: uma afirmação sobre o seu sistema>

- **O que verifiquei:** <uma frase>
- **Como verifiquei:** <o comando ou a ação, para quem quiser repetir>
- **Evidência:** <a saída do comando, ou o nome da captura>
- **Resultado:** <passou | falhou | passou com ressalva> — <uma frase>
- **Documentação que sustenta:** <título da página e endereço> — <uma frase>

## Verificação 3 — <título>

(os mesmos cinco itens)

## Verificação 4 — <título>

(os mesmos cinco itens)

## Verificação 5 — <título>

(os mesmos cinco itens)

## O aplicativo de celular que consumiria a minha API

<um texto de dez a quinze linhas: ao menos quatro endpoints (verbo e caminho) que ele chamaria e para quê; como se autentica e onde guarda o token; ao menos três coisas que faltariam na API e o que ele faz sem rede; e o que esta disciplina não construiu>
