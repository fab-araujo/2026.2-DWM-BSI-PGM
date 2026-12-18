import logging
import time

logger = logging.getLogger(__name__)


class RegistroDaApiMiddleware:
    """Escreve uma linha por requisição à API: método, caminho, status, usuário, tempo."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith("/api/"):
            return self.get_response(request)
        inicio = time.perf_counter()
        resposta = self.get_response(request)
        milissegundos = (time.perf_counter() - inicio) * 1000
        usuario = request.user.username if request.user.is_authenticated else "anônimo"
        logger.info(
            "%s %s -> %s, usuário %s (%s), %.0f ms",
            request.method, request.get_full_path(), resposta.status_code,
            usuario, request.headers.get("Authorization", "-"), milissegundos,
        )
        return resposta
