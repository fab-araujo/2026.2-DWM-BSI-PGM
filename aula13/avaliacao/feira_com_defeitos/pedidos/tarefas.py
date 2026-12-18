from django.core.mail import send_mail
from django.tasks import task
from django.template.loader import render_to_string

from .models import Pedido


@task
def enviar_confirmacao(pedido_id):
    """Manda o e-mail de confirmação do pedido (se o comprador deu um e-mail)."""
    pedido = Pedido.objects.get(pk=pedido_id)
    if not pedido.email:
        return "sem e-mail"
    corpo = render_to_string(
        "pedidos/email_confirmacao.txt",
        {"pedido": pedido, "itens": pedido.itens.all()},
    )
    assunto = f"AgroFeira: recebemos o seu pedido {str(pedido.codigo)[:8]}"
    send_mail(assunto, corpo, None, [pedido.email])
    return f"enviado para {pedido.email}"
