"""A única porta do portal para a API da AgroFeira."""
import logging
import os
import time

import requests
from django.core.cache import cache

logger = logging.getLogger(__name__)

API = os.environ["API_URL"].rstrip("/")
CABECALHOS = {"Authorization": f"Token {os.environ['API_TOKEN']}"}
TEMPO_LIMITE = 5  # segundos sem resposta antes de desistir
UM_MINUTO = 60
CINCO_MINUTOS = 5 * 60


def _pedir(metodo, caminho, **opcoes):
    """Faz a chamada, escreve as duas linhas de registro e devolve a resposta (ou None)."""
    url = f"{API}{caminho}"
    logger.info("-> %s %s", metodo, url)
    inicio = time.perf_counter()
    try:
        resposta = requests.request(
            metodo, url, headers=CABECALHOS, timeout=TEMPO_LIMITE, **opcoes
        )
    except requests.RequestException as erro:
        logger.warning("<- sem resposta de %s: %r", url, erro)
        return None
    milissegundos = (time.perf_counter() - inicio) * 1000
    logger.info("<- %s %s em %.0f ms", resposta.status_code, url, milissegundos)
    return resposta


def produtos_da_api():
    """A primeira página do catálogo (um dicionário com count e results), ou None."""
    pagina = cache.get("portal:produtos")
    if pagina is not None:
        return pagina

    resposta = _pedir("GET", "/produtos/")
    if resposta is None or resposta.status_code != 200:
        return None

    pagina = resposta.json()
    cache.set("portal:produtos", pagina, UM_MINUTO)
    return pagina


def pontos_da_api():
    """Lista de (id, nome) dos pontos de retirada, ou None."""
    pontos = cache.get("portal:pontos")
    if pontos is not None:
        return pontos

    resposta = _pedir("GET", "/pontos-retirada/")
    if resposta is None or resposta.status_code != 200:
        return None

    pontos = [(ponto["id"], ponto["nome"]) for ponto in resposta.json()["results"]]
    cache.set("portal:pontos", pontos, CINCO_MINUTOS)
    return pontos


def criar_pedido_na_api(comprador, telefone, ponto, produto, quantidade):
    """Devolve (estado, dado): ("criado", pedido), ("recusado", erros) ou ("indisponivel", None)."""
    corpo = {
        "comprador": comprador,
        "telefone": telefone,
        "ponto_retirada": int(ponto),
        "itens": [{"produto": produto, "quantidade": quantidade}],
    }
    resposta = _pedir("POST", "/pedidos/", json=corpo)
    if resposta is None:
        return "indisponivel", None
    if resposta.status_code == 201:
        return "criado", resposta.json()
    if resposta.status_code == 400:
        return "recusado", resposta.json()
    # 401, 403, 429, 500...: o problema não é do comprador, e ele não deve ver o detalhe
    logger.error("A API recusou o portal: %s %s", resposta.status_code, resposta.text[:200])
    return "indisponivel", None
