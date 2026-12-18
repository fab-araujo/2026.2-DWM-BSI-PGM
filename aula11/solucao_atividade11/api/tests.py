from decimal import Decimal

from rest_framework import status
from rest_framework.test import APITestCase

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

    def pedir(self, *itens):
        dados = {
            "comprador": "Ana", "telefone": "91 90000-0000",
            "ponto_retirada": self.ponto.pk,
            "itens": [{"produto": slug, "quantidade": q} for slug, q in itens],
        }
        return self.client.post("/api/pedidos/", dados, format="json")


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
        resposta = self.client.post("/api/produtos/", {"nome": "X"}, format="json")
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
        resposta = self.client.get(f"/api/pedidos/{codigo}/")
        self.assertEqual(resposta.status_code, status.HTTP_200_OK)
        self.assertEqual(resposta.data["itens_do_pedido"][0]["nome_produto"], "Farinha seca")

    def test_quantidade_quebrada_de_unidade_inteira_e_400(self):
        resposta = self.pedir(("banana-prata", "1.5"))
        self.assertEqual(resposta.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("inteiro", resposta.data["itens"][0])
        self.assertFalse(Pedido.objects.exists())

    def test_nao_existe_lista_de_pedidos(self):
        resposta = self.client.get("/api/pedidos/")
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)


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
        resposta = self.client.get("/api/pedidos/00000000-0000-0000-0000-000000000000/")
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
        resposta = self.client.delete("/api/produtores/seu-tonico/")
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
        resposta = self.client.post("/api/pontos-retirada/", {}, format="json")
        self.assertEqual(resposta.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
