from decimal import Decimal
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from rest_framework.throttling import AnonRateThrottle

from catalogo.models import Categoria, JanelaSafra, Produto, Produtor, Unidade
from pedidos.models import Pedido, PontoRetirada


class DadosDaFeira(APITestCase):
    @classmethod
    def setUpTestData(cls):
        mandioca = Categoria.objects.create(nome="Mandioca", slug="mandioca")
        frutas = Categoria.objects.create(nome="Frutas", slug="frutas")
        quilo = Unidade.objects.create(nome="quilo", sigla="kg", fracionavel=True)
        cacho = Unidade.objects.create(nome="cacho", sigla="cacho", fracionavel=False)
        cls.tonico = Produtor.objects.create(
            nome="Seu Tonico", slug="seu-tonico", comunidade="Uraim", caf="T1",
            formas_pagamento="Pix", chave_pix="x", pedido_minimo_centavos=2000,
        )
        cls.farinha = Produto.objects.create(
            nome="Farinha seca", slug="farinha-seca", categoria=mandioca,
            produtor=cls.tonico, unidade=quilo, preco_centavos=1000, estoque=10,
        )
        cls.banana = Produto.objects.create(
            nome="Banana prata", slug="banana-prata", categoria=frutas,
            produtor=cls.tonico, unidade=cacho, preco_centavos=2500, estoque=5,
        )
        JanelaSafra.objects.create(
            produto=cls.farinha, mes_inicio=1, mes_fim=12, situacao="disponivel"
        )
        JanelaSafra.objects.create(
            produto=cls.banana, mes_inicio=6, mes_fim=8, situacao="pico"
        )
        cls.ponto = PontoRetirada.objects.create(
            nome="Feira do Produtor", endereco="Rua A, 1", horario="sábado",
        )
        cls.ponto.produtores.add(cls.tonico)
        comprador = User.objects.create_user("portal", password="x")
        cls.com_token = {"HTTP_AUTHORIZATION": f"Token {Token.objects.create(user=comprador).key}"}

    def setUp(self):
        cache.clear()  # o contador do limite de taxa mora no cache: cada teste começa do zero

    def pedir(self, *itens):
        dados = {
            "comprador": "Ana", "telefone": "91 90000-0000",
            "ponto_retirada": self.ponto.pk,
            "itens": [{"produto": slug, "quantidade": q} for slug, q in itens],
        }
        return self.client.post("/api/pedidos/", dados, format="json", **self.com_token)


class ProdutosApiTests(DadosDaFeira):
    def test_lista_e_paginada(self):
        resposta = self.client.get("/api/produtos/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["count"], 2)
        self.assertEqual(len(resposta.data["results"]), 2)

    def test_lista_sem_n_mais_1(self):
        with self.assertNumQueries(4):
            self.client.get("/api/produtos/")

    def test_detalhe_por_slug_traz_produtor_unidade_e_safras(self):
        resposta = self.client.get("/api/produtos/farinha-seca/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["produtor"]["slug"], "seu-tonico")
        self.assertEqual(resposta.data["unidade"]["sigla"], "kg")
        self.assertEqual(resposta.data["safras"][0]["situacao"], "disponivel")
        self.assertTrue(resposta.data["disponivel_agora"])

    def test_slug_que_nao_existe_e_404(self):
        resposta = self.client.get("/api/produtos/nao-existe/")
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_busca_pelo_nome(self):
        resposta = self.client.get("/api/produtos/", {"search": "banana"})
        self.assertEqual([p["slug"] for p in resposta.data["results"]], ["banana-prata"])

    def test_ordena_pelo_preco(self):
        resposta = self.client.get("/api/produtos/", {"ordering": "-preco_centavos"})
        self.assertEqual(resposta.data["results"][0]["slug"], "banana-prata")

    def test_filtra_pela_categoria(self):
        resposta = self.client.get("/api/produtos/", {"categoria": "frutas"})
        self.assertEqual([p["slug"] for p in resposta.data["results"]], ["banana-prata"])

    def test_mes_filtra_pela_safra(self):
        resposta = self.client.get("/api/produtos/", {"mes": 3})
        self.assertEqual([p["slug"] for p in resposta.data["results"]], ["farinha-seca"])

    def test_mes_invalido_e_400(self):
        resposta = self.client.get("/api/produtos/", {"mes": 13})
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("mes", resposta.data)

    def test_catalogo_e_so_leitura(self):
        resposta = self.client.post("/api/produtos/", {"nome": "X"}, format="json", **self.com_token)
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class PedidosApiTests(DadosDaFeira):
    def test_cria_o_pedido_e_baixa_o_estoque(self):
        resposta = self.pedir(("farinha-seca", "2.5"))
        self.assertEqual(resposta.status_code, status.HTTP_201_CREATED)
        self.assertIn("codigo", resposta.data)
        self.assertNotIn("telefone", resposta.data)
        self.farinha.refresh_from_db()
        self.assertEqual(self.farinha.estoque, Decimal("7.5"))

    def test_consulta_pelo_codigo(self):
        codigo = self.pedir(("farinha-seca", "3")).data["codigo"]
        resposta = self.client.get(f"/api/pedidos/{codigo}/", **self.com_token)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["itens_do_pedido"][0]["nome_produto"], "Farinha seca")

    def test_quantidade_quebrada_de_unidade_inteira_e_400(self):
        resposta = self.pedir(("banana-prata", "1.5"))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("inteiro", resposta.data["itens"][0])
        self.assertFalse(Pedido.objects.exists())

    def test_nao_existe_lista_de_pedidos(self):
        resposta = self.client.get("/api/pedidos/", **self.com_token)
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


# ---- Apostila 12: token, permissões e limite de taxa ----

class TokenApiTests(DadosDaFeira):
    def test_usuario_e_senha_viram_token(self):
        resposta = self.client.post("/api/token/", {"username": "portal", "password": "x"})
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["token"], self.com_token["HTTP_AUTHORIZATION"][6:])

    def test_senha_errada_e_400(self):
        resposta = self.client.post("/api/token/", {"username": "portal", "password": "errada"})
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)

    def test_pedido_sem_token_e_401(self):
        resposta = self.client.post("/api/pedidos/", {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(resposta.headers["WWW-Authenticate"], "Token")

    def test_token_inventado_e_401(self):
        resposta = self.client.post(
            "/api/pedidos/", {}, format="json", HTTP_AUTHORIZATION="Token inventado"
        )
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertFalse(Pedido.objects.exists())

    def test_consulta_de_pedido_sem_token_e_401(self):
        codigo = self.pedir(("farinha-seca", "3")).data["codigo"]
        resposta = self.client.get(f"/api/pedidos/{codigo}/")
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_leitura_continua_publica(self):
        for caminho in ["/api/produtos/", "/api/produtores/", "/api/pontos-retirada/"]:
            self.assertEqual(self.client.get(caminho).status_code, status.HTTP_200_OK)


class PainelApiTests(DadosDaFeira):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        dono = User.objects.create_user("tonico", password="x")
        cls.tonico.usuario = dono
        cls.tonico.save()
        cls.do_tonico = {"HTTP_AUTHORIZATION": f"Token {Token.objects.create(user=dono).key}"}

    def test_painel_sem_token_e_401(self):
        self.assertEqual(self.client.get("/api/painel/produtos/").status_code, 401)

    def test_comprador_sem_ficha_de_produtor_e_403(self):
        resposta = self.client.get("/api/painel/produtos/", **self.com_token)
        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)

    def test_lista_so_os_produtos_do_dono(self):
        outro = Produtor.objects.create(
            nome="Dona Graça", slug="dona-graca", comunidade="Centro", caf="G1",
            formas_pagamento="Pix", chave_pix="y",
        )
        Produto.objects.create(
            nome="Mel", slug="mel", categoria=self.farinha.categoria, produtor=outro,
            unidade=self.farinha.unidade, preco_centavos=3000, estoque=4,
        )
        resposta = self.client.get("/api/painel/produtos/", **self.do_tonico)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        slugs = sorted(item["slug"] for item in resposta.data["results"])
        self.assertEqual(slugs, ["banana-prata", "farinha-seca"])


class LimiteDeTaxaTests(DadosDaFeira):
    @patch.object(AnonRateThrottle, "THROTTLE_RATES", {"anon": "3/min"})
    def test_o_quarto_pedido_anonimo_e_429(self):
        codigos = [self.client.get("/api/produtos/").status_code for _ in range(4)]
        self.assertEqual(codigos, [200, 200, 200, 429])

    @patch.object(AnonRateThrottle, "THROTTLE_RATES", {"anon": "3/min"})
    def test_429_diz_quando_tentar_de_novo(self):
        for _ in range(3):
            self.client.get("/api/produtos/")
        resposta = self.client.get("/api/produtos/")
        self.assertIn("Retry-After", resposta.headers)

# ---- daqui para baixo: o que a Atividade 11 pede (referência do professor) ----

class RegrasDoPedidoTests(DadosDaFeira):
    def test_estoque_insuficiente_e_400_e_nao_baixa(self):
        resposta = self.pedir(("farinha-seca", "11"))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("Estoque", resposta.data["itens"][0])
        self.farinha.refresh_from_db()
        self.assertEqual(self.farinha.estoque, 10)

    def test_pedido_minimo_e_400(self):
        resposta = self.pedir(("farinha-seca", "1"))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("pedido mínimo", resposta.data["itens"][0])
        self.assertFalse(Pedido.objects.exists())

    def test_codigo_que_nao_existe_e_404(self):
        resposta = self.client.get("/api/pedidos/00000000-0000-0000-0000-000000000000/", **self.com_token)
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)


class ProdutoresApiTests(DadosDaFeira):
    def test_lista(self):
        resposta = self.client.get("/api/produtores/")
        self.assertEqual(resposta.data["count"], 1)
        self.assertNotIn("usuario", resposta.data["results"][0])
        self.assertNotIn("produtos", resposta.data["results"][0])

    def test_detalhe_traz_os_produtos(self):
        resposta = self.client.get("/api/produtores/seu-tonico/")
        slugs = sorted(p["slug"] for p in resposta.data["produtos"])
        self.assertEqual(slugs, ["banana-prata", "farinha-seca"])
        self.assertNotIn("usuario", resposta.data)

    def test_slug_que_nao_existe_e_404(self):
        resposta = self.client.get("/api/produtores/nao-existe/")
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)

    def test_detalhe_sem_n_mais_1(self):
        with self.assertNumQueries(3):
            self.client.get("/api/produtores/seu-tonico/")

    def test_so_leitura(self):
        resposta = self.client.delete("/api/produtores/seu-tonico/", **self.com_token)
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


class PontosApiTests(DadosDaFeira):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        PontoRetirada.objects.create(nome="Banca da Vila", endereco="Rua B", horario="domingo")

    def test_lista_com_os_slugs_dos_produtores(self):
        resposta = self.client.get("/api/pontos-retirada/")
        self.assertEqual(resposta.data["count"], 2)
        feira = [p for p in resposta.data["results"] if p["nome"] == "Feira do Produtor"][0]
        self.assertEqual(feira["produtores"], ["seu-tonico"])

    def test_filtro_por_produtor(self):
        resposta = self.client.get("/api/pontos-retirada/", {"produtor": "seu-tonico"})
        self.assertEqual([p["nome"] for p in resposta.data["results"]], ["Feira do Produtor"])

    def test_filtro_com_produtor_que_nao_existe(self):
        resposta = self.client.get("/api/pontos-retirada/", {"produtor": "ninguem"})
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["count"], 0)

    def test_lista_sem_n_mais_1(self):
        with self.assertNumQueries(3):
            self.client.get("/api/pontos-retirada/")

    def test_so_leitura(self):
        resposta = self.client.post("/api/pontos-retirada/", {}, format="json", **self.com_token)
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


# ---- Atividade 12: o dono do produto (referência do professor) ----

class PainelDonoTests(DadosDaFeira):
    @classmethod
    def setUpTestData(cls):
        super().setUpTestData()
        dono = User.objects.create_user("tonico", password="x")
        cls.tonico.usuario = dono
        cls.tonico.save()
        cls.do_tonico = {"HTTP_AUTHORIZATION": f"Token {Token.objects.create(user=dono).key}"}
        outro = Produtor.objects.create(
            nome="Dona Graça", slug="dona-graca", comunidade="Centro", caf="G1",
            formas_pagamento="Pix", chave_pix="y",
            usuario=User.objects.create_user("graca", password="x"),
        )
        cls.do_outro = {"HTTP_AUTHORIZATION": f"Token {Token.objects.create(user=outro.usuario).key}"}

    def test_o_dono_ve_o_detalhe(self):
        resposta = self.client.get("/api/painel/produtos/farinha-seca/", **self.do_tonico)
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["slug"], "farinha-seca")

    def test_token_de_outro_produtor_e_403(self):
        resposta = self.client.get("/api/painel/produtos/farinha-seca/", **self.do_outro)
        self.assertEqual(resposta.status_code, status.HTTP_403_FORBIDDEN)

    def test_sem_token_e_401_e_nao_403(self):
        resposta = self.client.get("/api/painel/produtos/farinha-seca/")
        self.assertEqual(resposta.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_painel_e_so_leitura(self):
        resposta = self.client.delete("/api/painel/produtos/farinha-seca/", **self.do_tonico)
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
