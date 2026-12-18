from unittest import mock

import requests
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.urls import reverse

from catalogo.models import Produtor
from pedidos import integracoes
from pedidos.models import PontoRetirada

ALVO = "pedidos.integracoes.requests.get"
DOIS_MUNICIPIOS = [{"nome": "Paragominas"}, {"nome": "Ulianópolis"}]


def resposta_falsa(corpo=None, status=200):
    """O que o requests.get falso devolve: imita só o que o serviço usa."""
    resposta = mock.Mock(status_code=status, ok=status < 400)
    resposta.json.return_value = corpo
    if status >= 400:
        resposta.raise_for_status.side_effect = requests.HTTPError(str(status))
    return resposta


class SemCache(TestCase):
    def setUp(self):
        cache.clear()  # um teste não pode herdar o cache de outro


class MunicipiosTests(SemCache):
    def test_sucesso_devolve_os_nomes(self):
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS)):
            nomes = integracoes.municipios_do_para()
        self.assertEqual(nomes, ["Paragominas", "Ulianópolis"])

    def test_toda_chamada_tem_tempo_limite_e_se_identifica(self):
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS)) as get:
            integracoes.municipios_do_para()
        self.assertEqual(get.call_args.kwargs["timeout"], integracoes.TEMPO_LIMITE)
        self.assertIn("AgroFeira", get.call_args.kwargs["headers"]["User-Agent"])

    def test_tempo_esgotado_devolve_none(self):
        with mock.patch(ALVO, side_effect=requests.Timeout) as get:
            self.assertIsNone(integracoes.municipios_do_para())
        get.assert_called_once()  # o None veio do dublê, não de outro lugar

    def test_erro_de_conexao_devolve_none(self):
        with mock.patch(ALVO, side_effect=requests.ConnectionError):
            self.assertIsNone(integracoes.municipios_do_para())

    def test_resposta_500_devolve_none(self):
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS, 500)):
            self.assertIsNone(integracoes.municipios_do_para())

    def test_corpo_que_nao_e_json_devolve_none(self):
        resposta = resposta_falsa()
        resposta.json.side_effect = requests.exceptions.JSONDecodeError("x", "", 0)
        with mock.patch(ALVO, return_value=resposta):
            self.assertIsNone(integracoes.municipios_do_para())

    def test_formato_inesperado_devolve_none(self):
        for corpo in [{"erro": "x"}, [{"sem_nome": 1}], 42]:
            with self.subTest(corpo=corpo):
                with mock.patch(ALVO, return_value=resposta_falsa(corpo)):
                    self.assertIsNone(integracoes.municipios_do_para())

    def test_lista_vazia_devolve_none(self):
        with mock.patch(ALVO, return_value=resposta_falsa([])):
            self.assertIsNone(integracoes.municipios_do_para())

    def test_segunda_chamada_sai_do_cache(self):
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS)) as get:
            integracoes.municipios_do_para()
            integracoes.municipios_do_para()
        get.assert_called_once()

    def test_falha_nao_fica_no_cache(self):
        with mock.patch(ALVO, side_effect=requests.Timeout):
            integracoes.municipios_do_para()
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS)):
            self.assertIsNotNone(integracoes.municipios_do_para())


class PontoNoPainelTests(SemCache):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = User.objects.create_user("produtora", password="x")
        cls.produtor = Produtor.objects.create(
            nome="Dona Teste", slug="dona-teste", caf="T1",
            pedido_minimo_centavos=0, usuario=cls.usuario,
        )

    def setUp(self):
        super().setUp()
        self.client.force_login(self.usuario)
        self.url = reverse("catalogo:painel_ponto_novo")

    def enviar(self, municipio):
        return self.client.post(self.url, {
            "nome": "Banca", "municipio": municipio,
            "endereco": "Rua A, 1", "horario": "sábado",
        })

    def test_com_a_lista_o_municipio_e_uma_selecao(self):
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS)):
            pagina = self.client.get(self.url)
        self.assertContains(pagina, '<option value="Paragominas">')
        self.assertNotContains(pagina, "está indisponível")

    def test_municipio_de_fora_do_para_e_recusado(self):
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS)):
            pagina = self.enviar("Goiânia")
        self.assertEqual(pagina.status_code, 200)  # o formulário voltou
        self.assertFalse(PontoRetirada.objects.exists())

    def test_cadastro_liga_o_ponto_ao_produtor_logado(self):
        with mock.patch(ALVO, return_value=resposta_falsa(DOIS_MUNICIPIOS)):
            pagina = self.enviar("Paragominas")
        self.assertRedirects(pagina, reverse("catalogo:painel_pontos"))
        ponto = PontoRetirada.objects.get()
        self.assertEqual(list(ponto.produtores.all()), [self.produtor])

    def test_sem_o_ibge_a_pagina_abre_com_aviso(self):
        with mock.patch(ALVO, side_effect=requests.Timeout):
            pagina = self.client.get(self.url)
        self.assertContains(pagina, "está indisponível")

    def test_sem_o_ibge_o_cadastro_funciona_com_texto_livre(self):
        with mock.patch(ALVO, side_effect=requests.ConnectionError):
            pagina = self.enviar("Paragominas")
        # só confere para onde foi, sem abrir a página de destino
        self.assertRedirects(
            pagina, reverse("catalogo:painel_pontos"), fetch_redirect_response=False
        )
        self.assertEqual(PontoRetirada.objects.get().municipio, "Paragominas")

    def test_quem_nao_entrou_vai_para_a_entrada(self):
        self.client.logout()
        pagina = self.client.get(self.url)
        self.assertEqual(pagina.status_code, 302)
        self.assertIn(reverse("contas:entrar"), pagina.url)


ENDERECO = {
    "logradouro": "Rua de Teste", "bairro": "Bairro Falso",
    "localidade": "Paragominas", "uf": "PA",
}


class EnderecoPorCepTests(SemCache):
    def consultar(self, cep="68625-130", **dubles):
        with mock.patch(ALVO, **dubles) as get:
            return integracoes.endereco_por_cep(cep), get

    def test_sucesso(self):
        achado, get = self.consultar(return_value=resposta_falsa(ENDERECO))
        self.assertEqual(achado, ENDERECO)
        self.assertEqual(get.call_args.args[0], "https://viacep.com.br/ws/68625130/json/")
        self.assertEqual(get.call_args.kwargs["timeout"], integracoes.TEMPO_LIMITE)
        self.assertIn("AgroFeira", get.call_args.kwargs["headers"]["User-Agent"])

    def test_cep_inexistente(self):
        achado, _ = self.consultar(return_value=resposta_falsa({"erro": "true"}))
        self.assertIsNone(achado)

    def test_tempo_esgotado(self):
        self.assertIsNone(self.consultar(side_effect=requests.Timeout)[0])

    def test_erro_de_conexao(self):
        self.assertIsNone(self.consultar(side_effect=requests.ConnectionError)[0])

    def test_resposta_500(self):
        achado, _ = self.consultar(return_value=resposta_falsa(ENDERECO, 500))
        self.assertIsNone(achado)

    def test_corpo_que_nao_e_json(self):
        resposta = resposta_falsa()
        resposta.json.side_effect = requests.exceptions.JSONDecodeError("x", "", 0)
        self.assertIsNone(self.consultar(return_value=resposta)[0])

    def test_formato_inesperado(self):
        self.assertIsNone(self.consultar(return_value=resposta_falsa([1, 2]))[0])

    def test_cep_malformado_nao_vai_a_rede(self):
        for cep in ["123", "abcdefgh", "686251301", "68625 130", ""]:
            with self.subTest(cep=cep):
                achado, get = self.consultar(cep)
                self.assertIsNone(achado)
                get.assert_not_called()


class CepNoPainelTests(SemCache):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = User.objects.create_user("produtora", password="x")
        Produtor.objects.create(
            nome="Dona Teste", slug="dona-teste", caf="T1",
            pedido_minimo_centavos=0, usuario=cls.usuario,
        )

    def enviar(self, viacep, cep="68625-130", endereco=""):
        """viacep: o que a chamada à ViaCEP devolve, ou a exceção que levanta."""
        def get(url, **kwargs):
            if "ibge" in url:
                return resposta_falsa(DOIS_MUNICIPIOS)
            if isinstance(viacep, type):
                raise viacep()
            return viacep

        self.client.force_login(self.usuario)
        with mock.patch(ALVO, side_effect=get) as duble:
            pagina = self.client.post(reverse("catalogo:painel_ponto_novo"), {
                "nome": "Banca", "municipio": "Paragominas", "cep": cep,
                "endereco": endereco, "horario": "sábado",
            })
        return pagina, duble

    def test_cep_preenche_o_endereco(self):
        self.enviar(resposta_falsa(ENDERECO))
        self.assertEqual(PontoRetirada.objects.get().endereco, "Rua de Teste, Bairro Falso")

    def test_endereco_digitado_vale_e_nao_ha_consulta(self):
        _, duble = self.enviar(requests.Timeout, endereco="Praça, 1")
        self.assertEqual(PontoRetirada.objects.get().endereco, "Praça, 1")
        self.assertFalse(any("viacep" in c.args[0] for c in duble.call_args_list))

    def test_sem_endereco_o_formulario_volta_com_aviso(self):
        falhas = [
            requests.Timeout, requests.ConnectionError,
            resposta_falsa(None, 500), resposta_falsa({"erro": "true"}),
            resposta_falsa(dict(ENDERECO, logradouro="", bairro="")),
        ]
        for falha in falhas:
            with self.subTest(falha=falha):
                pagina, _ = self.enviar(falha)
                self.assertContains(pagina, "Digite o endereço")
                self.assertFalse(PontoRetirada.objects.exists())

    def test_cep_malformado_e_recusado_no_campo(self):
        pagina, _ = self.enviar(requests.Timeout, cep="123", endereco="Rua A")
        self.assertContains(pagina, "8 dígitos")
        self.assertFalse(PontoRetirada.objects.exists())

    def test_sem_cep_e_sem_endereco(self):
        pagina, _ = self.enviar(requests.Timeout, cep="")
        self.assertContains(pagina, "Informe o endereço ou um CEP")
