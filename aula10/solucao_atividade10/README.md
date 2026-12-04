# ✅ Solução da Atividade 10 — "Um dado que vem de fora"

> **Esta pasta é a SOLUÇÃO da Atividade 10**, publicada pelo professor **depois do prazo** dela. Serve para duas coisas: conferir o que você fez, e dar um ponto de partida para a **Apostila 11** a quem não terminou a Apostila 10 ou a Atividade 10.
>
> Copiar esta solução agora **não vale nota** na Atividade 10 — o prazo dela já passou. Vale para você seguir o semestre sem ficar para trás.

## O que tem aqui

O projeto inteiro, do jeito que ele fica ao fim da Apostila 10 **mais** a Atividade 10:

| Arquivo | O que é |
|---|---|
| `pedidos/integracoes.py` | os dois serviços: `municipios_do_para()` (apostila) e `endereco_por_cep(cep)` (Parte B da atividade), com tempo limite, `User-Agent`, tratamento das falhas e o cache da lista de municípios |
| `pedidos/models.py`, `pedidos/migrations/0003_...` e `0004_...` | os campos `municipio` (apostila) e `cep` (Parte C) do ponto de retirada |
| `pedidos/forms.py` | o formulário de ponto de retirada: município pela lista do IBGE, endereço pelo CEP, com a degradação declarada |
| `catalogo/views_painel.py`, `catalogo/urls.py`, `catalogo/templates/catalogo/painel/` | os pontos de retirada no painel do produtor |
| `pedidos/tests_integracoes.py` | os testes sem rede da apostila e os da Parte D |
| `requirements.txt` | com a `requests` |
| `agrofeira/`, `catalogo/`, `contas/`, `static/`, `templates/`, `servidor20/`, `.env.example` | o que já vinha das aulas anteriores |

Fica de fora, porque não é código: a ficha do contrato (Parte A), as capturas (Partes E e F) e as respostas (Parte G). A pasta `padroes/` da Apostila 6 também não vem aqui: são exemplos soltos de Python, que não fazem parte do projeto.

## Como usar esta solução para começar a Apostila 11

Só faça isto se o **seu** projeto não chegou ao fim da Apostila 10 e da Atividade 10 funcionando. Se chegou, siga direto para a Apostila 11.

1. Abra o codespace do seu repositório `agrofeira-servidor-<seu-usuário>`.
2. No terminal, na **raiz** do seu repositório (o comando `pwd` mostra `/workspaces/agrofeira-servidor-<seu-usuário>`), rode este comando — é uma linha só:

```bash
curl -fsSL https://github.com/fab-araujo/2026.2-DWM-BSI-PGM/archive/refs/heads/main.tar.gz | tar xz --strip-components=3 --exclude=README.md 2026.2-DWM-BSI-PGM-main/aula10/solucao_atividade10
```

   Ele extrai **só o conteúdo desta pasta** na raiz do seu repositório. Arquivos com os mesmos nomes que você já tinha são **substituídos**; arquivos seus com outros nomes ficam. O seu `.env` **não** é tocado (ele não vem nesta pasta).

3. Confira que o seu `.env` tem `DEBUG=1` (Apostila 10, Seção 1). Instale o que o projeto pede e recrie o banco a partir do que veio, um comando de cada vez:

```bash
pip install -r requirements.txt
rm -f db.sqlite3
python manage.py migrate
python manage.py loaddata catalogo pedidos
python manage.py criar_usuarios_produtores
python manage.py createsuperuser
```

4. Confira: rode `python manage.py test` (tem que terminar em `OK`, inclusive com a rede derrubada: `HTTPS_PROXY=http://127.0.0.1:9 python manage.py test`), suba o servidor (`python manage.py runserver 0.0.0.0:8000`) e abra `/produtos/`, `/entrar/` (com `tonico` e a senha da Apostila 8) e, no painel, **Pontos de retirada**.
5. Salve no seu repositório pelo painel **Controle do Código-Fonte** (mensagem, **Confirmação**, **Sincronizar alterações**), republique no PythonAnywhere (Apostila 10, Seção 11) e comece a Apostila 11 pela Seção 1.

---

*Os nomes de produtores, sítios e compradores usados nos dados são fictícios; a geografia é real.*
