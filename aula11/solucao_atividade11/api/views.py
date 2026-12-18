from django.utils import timezone
from rest_framework import filters, mixins, viewsets
from rest_framework.exceptions import ValidationError

from catalogo.models import Produto, Produtor
from pedidos.models import Pedido, PontoRetirada

from . import serializers


class ProdutoViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = serializers.ProdutoSerializer
    lookup_field = "slug"
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["nome", "variedade", "produtor__nome"]
    ordering_fields = ["nome", "preco_centavos"]

    def get_queryset(self):
        produtos = Produto.objects.select_related(
            "categoria", "unidade", "produtor"
        ).prefetch_related("safras")
        categoria = self.request.query_params.get("categoria")
        if categoria:
            produtos = produtos.filter(categoria__slug=categoria)
        mes = self.request.query_params.get("mes")
        if mes:
            if mes not in [str(n) for n in range(1, 13)]:
                raise ValidationError({"mes": "Use um número de 1 a 12."})
            produtos = produtos.disponiveis_em(int(mes))
        return produtos

    def get_serializer_context(self):
        contexto = super().get_serializer_context()
        mes = timezone.localdate().month
        contexto["disponiveis"] = set(
            Produto.objects.disponiveis_em(mes).values_list("pk", flat=True)
        )
        return contexto


class PedidoViewSet(
    mixins.CreateModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet
):
    queryset = Pedido.objects.prefetch_related("itens")
    serializer_class = serializers.PedidoSerializer
    lookup_field = "codigo"


class ProdutorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Produtor.objects.all()
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.action == "retrieve":
            return serializers.ProdutorDetalheSerializer
        return serializers.ProdutorSerializer

    def get_queryset(self):
        if self.action == "retrieve":
            return Produtor.objects.prefetch_related("produtos__unidade")
        return Produtor.objects.all()


class PontoRetiradaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PontoRetirada.objects.all()
    serializer_class = serializers.PontoRetiradaSerializer

    def get_queryset(self):
        pontos = PontoRetirada.objects.prefetch_related("produtores")
        produtor = self.request.query_params.get("produtor")
        if produtor:
            pontos = pontos.filter(produtores__slug=produtor)
        return pontos
