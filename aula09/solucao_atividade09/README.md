# ✅ Solução da Atividade 9 — "A AgroFeira no ar"

> **Esta pasta é a SOLUÇÃO da Atividade 9**, publicada pelo professor **depois do prazo** dela. Serve para duas coisas: conferir o que você fez, e dar um ponto de partida para a **Apostila 10** a quem não terminou a Apostila 9 ou a Atividade 9.
>
> Copiar esta solução agora **não vale nota** na Atividade 9 — o prazo dela já passou. Vale para você seguir o semestre sem ficar para trás.

## O que tem aqui

O projeto inteiro, do jeito que ele fica ao fim da Apostila 9 **mais** a Atividade 9:

| Arquivo | O que é |
|---|---|
| `agrofeira/settings.py` | a configuração lida do ambiente (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`), o `STATIC_ROOT` e o `LOGGING` (Apostila 9) |
| `.env.example`, `.gitignore` | as quatro variáveis, sem segredo; o `.env`, o `db.sqlite3` e a `staticfiles/` fora do Git (Parte A) |
| `.github/workflows/testes.yml` | o fluxo **Testes** do Actions, com a `SECRET_KEY` só para os testes (Parte A) |
| `templates/404.html`, `templates/500.html` | as páginas de erro próprias (Apostila 9) |
| `catalogo/models.py`, `catalogo/migrations/0007_produto_observacao.py` | o campo `observacao` do produto: o `migrate` que ninguém rodou (Parte D) |
| `catalogo/`, `contas/`, `pedidos/`, `static/`, `servidor20/` | o que já vinha das aulas anteriores |

Fica de fora, porque não é código: as capturas do endereço público (Partes B, C e D), a saída do `check --deploy` comentada (Parte E) e o relatório (Parte F). O `.env` também não vem: ele é **seu**, um por máquina, e nunca vai para o GitHub. A pasta `padroes/` da Apostila 8 também não vem aqui.

## Como usar esta solução para começar a Apostila 10

Só faça isto se o **seu** projeto não chegou ao fim da Apostila 9 e da Atividade 9 funcionando. Se chegou, siga direto para a Apostila 10.

1. Abra o codespace do seu repositório `agrofeira-servidor-<seu-usuário>`.
2. No terminal, na **raiz** do seu repositório (o comando `pwd` mostra `/workspaces/agrofeira-servidor-<seu-usuário>`), rode este comando — é uma linha só:

```bash
curl -fsSL https://github.com/fab-araujo/2026.2-DWM-BSI-PGM/archive/refs/heads/main.tar.gz | tar xz --strip-components=3 --exclude=README.md 2026.2-DWM-BSI-PGM-main/aula09/solucao_atividade09
```

   Ele extrai **só o conteúdo desta pasta** na raiz do seu repositório. Arquivos com os mesmos nomes que você já tinha são **substituídos**; arquivos seus com outros nomes ficam. O seu `.env` e o seu `README.md` **não** são tocados.

3. O projeto agora **exige** um `.env` (sem ele, qualquer comando para com `KeyError: 'SECRET_KEY'`). Confira com `cat .env`. Se ele não existir, crie-o como na Seção 3 da Apostila 9, um comando de cada vez:

```bash
echo "SECRET_KEY=$(python -c 'from django.core.management.utils import get_random_secret_key as g; print(g())')" > .env
echo "DEBUG=1" >> .env
echo "ALLOWED_HOSTS=127.0.0.1,localhost,.app.github.dev" >> .env
echo "CSRF_TRUSTED_ORIGINS=https://localhost:8000" >> .env
```

   Se ele já existir, só confira que tem `DEBUG=1` (para desenvolver no Codespaces; o do servidor continua `DEBUG=0`).

4. Instale o que o projeto pede e recrie o banco a partir do que veio, um comando de cada vez:

```bash
pip install -r requirements.txt
rm -f db.sqlite3
python manage.py migrate
python manage.py loaddata catalogo pedidos
python manage.py criar_usuarios_produtores
python manage.py createsuperuser
```

5. Confira: rode `python manage.py test` (tem que terminar em `OK`), suba o servidor (`python manage.py runserver 0.0.0.0:8000`) e abra `/produtos/`, `/entrar/` (com `tonico` e a senha da Apostila 8) e `/admin/`.
6. Salve no seu repositório pelo painel **Controle do Código-Fonte** (mensagem, **Confirmação**, **Sincronizar alterações**) e confira o ✓ na aba **Actions**. Depois, no **console do PythonAnywhere** (troque `<github>` pelo seu usuário, sem `<` e `>`):

```bash
workon agrofeira
cd ~/agrofeira-servidor-<github>
git pull
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

   E, na aba **Web**, clique em **Reload**. Comece a Apostila 10 pela Seção 1.

---

*Os nomes de produtores, sítios e compradores usados nos dados são fictícios; a geografia é real.*
