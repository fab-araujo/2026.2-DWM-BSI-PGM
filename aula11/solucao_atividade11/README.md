# ✅ Solução da Atividade 11 — "A API do catálogo"

> **Esta pasta é a SOLUÇÃO da Atividade 11**, publicada pelo professor **depois do prazo** dela. Serve para duas coisas: conferir o que você fez, e dar um ponto de partida para a **Apostila 12** a quem não terminou a Apostila 11 ou a Atividade 11.
>
> Copiar esta solução agora **não vale nota** na Atividade 11 — o prazo dela já passou. Vale para você seguir o semestre sem ficar para trás.

## O que tem aqui

O projeto inteiro, do jeito que ele fica ao fim da Apostila 11 **mais** a Atividade 11:

| Arquivo | O que é |
|---|---|
| `api/serializers.py`, `api/views.py`, `api/urls.py` | os recursos da API: produtos, pedidos, e (Atividade 11) produtores e pontos de retirada, com duas representações, filtro `?produtor=` e sem N+1 |
| `api/tests.py` | a suíte da API: as regras do pedido, os produtores e os pontos |
| `agrofeira/settings.py`, `agrofeira/urls.py` | o `REST_FRAMEWORK`, o `drf-spectacular` e as rotas de `/api/` e `/api/docs/` |
| `requirements.txt` | com o `djangorestframework` e o `drf-spectacular` |
| `catalogo/`, `pedidos/`, `contas/`, `static/`, `templates/`, `servidor20/`, `.env.example` | o que já vinha das aulas anteriores |

Fica de fora, porque não é código: a ficha do contrato (Parte A), as capturas (Parte E) e as respostas (Parte F). A pasta `padroes/` também não vem aqui.

## Como usar esta solução para começar a Apostila 12

Só faça isto se o **seu** projeto não chegou ao fim da Apostila 11 e da Atividade 11 funcionando. Se chegou, siga direto para a Apostila 12.

1. Abra o codespace do seu repositório `agrofeira-servidor-<seu-usuário>`.
2. No terminal, na **raiz** do seu repositório (o `pwd` mostra `/workspaces/agrofeira-servidor-<seu-usuário>`), rode este comando — é uma linha só:

```bash
curl -fsSL https://github.com/fab-araujo/2026.2-DWM-BSI-PGM/archive/refs/heads/main.tar.gz | tar xz --strip-components=3 --exclude=README.md 2026.2-DWM-BSI-PGM-main/aula11/solucao_atividade11
```

   Ele extrai **só o conteúdo desta pasta** na raiz do seu repositório. Arquivos com os mesmos nomes que você já tinha são **substituídos**; arquivos seus com outros nomes ficam. O seu `.env` **não** é tocado.

3. Confira que o seu `.env` tem `DEBUG=1`. Instale o que o projeto pede e recrie o banco, um comando de cada vez:

```bash
pip install -r requirements.txt
rm -f db.sqlite3
python manage.py migrate
python manage.py loaddata catalogo pedidos
python manage.py criar_usuarios_produtores
python manage.py createsuperuser
```

4. Confira: `python manage.py test` termina em `OK`; suba o servidor (`python manage.py runserver 0.0.0.0:8000`) e abra `/api/` e `/api/docs/`.
5. Salve no seu repositório (mensagem, **Confirmação**, **Sincronizar alterações**), republique no PythonAnywhere (Apostila 11, Seção 12) e comece a Apostila 12 pela Seção 1.

---

*Os nomes de produtores, sítios e compradores usados nos dados são fictícios; a geografia é real.*
