from django import template

register = template.Library()


@register.filter
def reais(centavos):
    """1250 -> 'R$ 12,50'."""
    return f"R$ {centavos / 100:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@register.filter
def mensagens(erros):
    """Os erros 400 da API (dicionários e listas, às vezes aninhados) viram uma lista de frases."""
    return list(_achatar(erros, ""))


def _achatar(erros, prefixo):
    if isinstance(erros, dict):
        for campo, filho in erros.items():
            yield from _achatar(filho, f"{prefixo}{campo}: ")
    elif isinstance(erros, list):
        for filho in erros:
            yield from _achatar(filho, prefixo)
    else:
        yield f"{prefixo}{erros}"
