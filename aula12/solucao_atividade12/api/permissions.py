from rest_framework import permissions


class EhProdutor(permissions.BasePermission):
    """Só quem tem uma ficha de produtor ligada à conta entra no painel."""

    message = "Esta área é só para produtores."

    def has_permission(self, request, view):
        return request.user.is_authenticated and hasattr(request.user, "produtor")


class EhDonoDoProduto(permissions.BasePermission):
    """Um produto só pode ser visto pelo produtor que o vende."""

    message = "Este produto é de outro produtor."

    def has_object_permission(self, request, view, produto):
        return produto.produtor.usuario_id == request.user.id
