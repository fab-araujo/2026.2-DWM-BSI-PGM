"""Conversa com serviços de outras organizações.

Cada função devolve dados do Python, ou None quando o serviço não ajudou.
Quem chama decide o que fazer com o None.
"""
import logging
import re

import requests
from django.core.cache import cache

logger = logging.getLogger(__name__)

TEMPO_LIMITE = 5  # segundos sem resposta antes de desistir
CABECALHOS = {"User-Agent": "AgroFeira-Paragominas/1.0 (projeto de aula)"}

URL_MUNICIPIOS = (
    "https://servicodados.ibge.gov.br/api/v1/localidades/estados/PA/municipios"
)
CHAVE_MUNICIPIOS = "ibge:municipios:PA"
UM_DIA = 60 * 60 * 24  # em segundos

URL_CEP = "https://viacep.com.br/ws/{}/json/"
FORMATO_CEP = r"[0-9]{5}-?[0-9]{3}"


def municipios_do_para():
    """Lista com os nomes dos municípios do Pará, ou None."""
    nomes = cache.get(CHAVE_MUNICIPIOS)
    if nomes is not None:
        return nomes

    try:
        resposta = requests.get(
            URL_MUNICIPIOS, headers=CABECALHOS, timeout=TEMPO_LIMITE
        )
        resposta.raise_for_status()
        nomes = [municipio["nome"] for municipio in resposta.json()]
    except (requests.RequestException, KeyError, TypeError) as erro:
        logger.warning("IBGE indisponível: %r", erro)
        return None

    if not nomes:  # 200 com lista vazia: o Pará tem municípios
        logger.warning("IBGE devolveu uma lista vazia")
        return None

    cache.set(CHAVE_MUNICIPIOS, nomes, UM_DIA)
    return nomes


def endereco_por_cep(cep):
    """Dicionário com logradouro, bairro, localidade e uf, ou None."""
    if not re.fullmatch(FORMATO_CEP, cep):
        return None  # nem pergunta: a ViaCEP responderia 400

    try:
        resposta = requests.get(
            URL_CEP.format(cep.replace("-", "")),
            headers=CABECALHOS, timeout=TEMPO_LIMITE,
        )
        resposta.raise_for_status()
        dados = resposta.json()
        if "erro" in dados:  # 200 com {"erro": "true"}: o CEP não existe
            return None
        return {c: dados[c] for c in ("logradouro", "bairro", "localidade", "uf")}
    except (requests.Timeout, requests.HTTPError, ValueError, KeyError, TypeError) as erro:
        logger.warning("ViaCEP indisponível: %r", erro)
        return None
