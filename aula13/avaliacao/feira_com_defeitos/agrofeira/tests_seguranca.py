from django.core.cache import cache
from django.test import TestCase


class CabecalhosTests(TestCase):
    def test_cabecalhos_de_seguranca(self):
        resposta = self.client.get("/produtos/")
        self.assertEqual(resposta.headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(resposta.headers["X-Frame-Options"], "DENY")
        self.assertEqual(resposta.headers["Referrer-Policy"], "same-origin")
        self.assertEqual(resposta.headers["Content-Security-Policy"], "default-src 'self'")

    def test_a_documentacao_tem_politica_propria(self):
        resposta = self.client.get("/api/docs/")
        self.assertIn("https://cdn.jsdelivr.net", resposta.headers["Content-Security-Policy"])


class CacheTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_segunda_visita_ao_catalogo_nao_consulta_o_banco(self):
        self.client.get("/produtos/")
        with self.assertNumQueries(0):
            self.client.get("/produtos/")

    def test_o_rodape_e_guardado(self):
        self.client.get("/")  # a primeira visita enche o cache do fragmento
        with self.assertNumQueries(2):  # os destaques e a contagem da home; o rodapé não consulta
            self.client.get("/")
