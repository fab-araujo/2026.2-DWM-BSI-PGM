from django.shortcuts import render

from . import servicos


def catalogo(request):
    return render(request, "portal/catalogo.html", {"pagina": servicos.produtos_da_api()})


def fazer_pedido(request):
    contexto = {"pagina": servicos.produtos_da_api(), "pontos": servicos.pontos_da_api()}
    if request.method == "POST":
        estado, dado = servicos.criar_pedido_na_api(
            request.POST["comprador"],
            request.POST["telefone"],
            request.POST["ponto"],
            request.POST["produto"],
            request.POST["quantidade"],
        )
        if estado == "criado":
            return render(request, "portal/pedido_feito.html", {"pedido": dado})
        contexto.update(estado=estado, erros=dado)
    return render(request, "portal/pedido.html", contexto)
