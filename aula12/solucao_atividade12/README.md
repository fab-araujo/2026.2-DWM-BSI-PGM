# ✅ Solução da Atividade 12 — "Dois registros, uma requisição"

> **Esta pasta é a SOLUÇÃO da Atividade 12**, publicada pelo professor **depois do prazo** dela. Serve para duas coisas: conferir o que você fez, e dar um ponto de partida para a **Apostila 13** a quem não terminou a Apostila 12 ou a Atividade 12.
>
> Copiar esta solução agora **não vale nota** na Atividade 12 — o prazo dela já passou. Vale para você seguir o semestre sem ficar para trás.

## O que tem aqui

O projeto inteiro, do jeito que ele fica ao fim da Apostila 12 **mais** a Atividade 12:

| Arquivo | O que é |
|---|---|
| `api/` | a API com token (`rest_framework.authtoken`), permissões (`permissions.py`: `EhProdutor`, `EhDonoDoProduto`), limite de taxa, o painel do produtor, o registro do servidor (`middleware.py`) e a suíte com os testes de segurança, inclusive o teste do 403 da Parte E |
| `agrofeira/settings.py` | `REST_FRAMEWORK` com autenticação por token, permissões e limites, e o `LOGGING` da API |
| `cliente/` | o **portal do comprador**, um projeto Django separado, sem banco: `portal/servicos.py` (a `_pedir`, o cache e a `pontos_da_api` da Parte B) e `portal/views.py` |
| `requirements.txt` | o mesmo da Apostila 11 (token, permissão e limite vêm com o DRF) |
| `catalogo/`, `pedidos/`, `contas/`, `static/`, `templates/`, `servidor20/`, `.env.example` | o que já vinha das aulas anteriores |

Fica de fora, porque não é código: as capturas e a tabela dos registros (Parte C), as saídas do 401 e do 429 (Parte D) e as respostas (Parte F). A pasta `padroes/` também não vem aqui.

## Como usar esta solução para começar a Apostila 13

Só faça isto se o **seu** projeto não chegou ao fim da Apostila 12 e da Atividade 12 funcionando. Se chegou, siga direto para a Apostila 13.

1. Abra o codespace do seu repositório `agrofeira-servidor-<seu-usuário>`.
2. No terminal, na **raiz** do seu repositório, rode — é uma linha só:

```bash
curl -fsSL https://github.com/fab-araujo/2026.2-DWM-BSI-PGM/archive/refs/heads/main.tar.gz | tar xz --strip-components=3 --exclude=README.md 2026.2-DWM-BSI-PGM-main/aula12/solucao_atividade12
```

   Ele extrai **só o conteúdo desta pasta** na raiz do seu repositório. Arquivos com os mesmos nomes são **substituídos**; arquivos seus com outros nomes ficam. Os seus `.env` **não** são tocados (o do servidor e o do portal).

3. Instale o que o projeto pede e recrie o banco, um comando de cada vez:

```bash
pip install -r requirements.txt
rm -f db.sqlite3
python manage.py migrate
python manage.py loaddata catalogo pedidos
python manage.py criar_usuarios_produtores
python manage.py createsuperuser
```

4. Crie o usuário `portal` e o token dele (Apostila 12, Seção 4) e, se for usar o portal, o `cliente/.env` a partir do `cliente/.env.example`.
5. Confira: `python manage.py test` termina em `OK`. Salve no seu repositório (mensagem, **Confirmação**, **Sincronizar alterações**), republique no PythonAnywhere (Apostila 12, Seção 13: `migrate` para as tabelas do token) e comece a Apostila 13 pela Seção 1.

---

*Os nomes de produtores, sítios e compradores usados nos dados são fictícios; a geografia é real.*
