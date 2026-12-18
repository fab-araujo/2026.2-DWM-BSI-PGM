from .models import Produtor


def produtores_do_rodape(request):
    # um queryset é preguiçoso: só vai ao banco quando alguém o percorre
    return {"produtores_do_rodape": Produtor.objects.order_by("nome")}
