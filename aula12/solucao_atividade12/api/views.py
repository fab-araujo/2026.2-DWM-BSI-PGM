from django.utils import timezone
from rest_framework import filters, mixins, viewsets
from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import ScopedRateThrottle

from catalogo.models import Produto, Produtor
from pedidos.models import Pedido, PontoRetirada

from . import serializers
from .permissions import EhDonoDoProduto, EhProdutor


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
    permission_classes = [IsAuthenticated]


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


class ObterToken(ObtainAuthToken):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "token"


class PainelProdutoViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = serializers.PainelProdutoSerializer
    permission_classes = [IsAuthenticated, EhProdutor, EhDonoDoProduto]
    lookup_field = "slug"

    def get_queryset(self):
        if getattr(self, "swagger_fake_view", False):  # o gerador do contrato não tem usuário
            return Produto.objects.none()
        produtos = Produto.objects.select_related("unidade", "produtor")
        if self.action == "list":
            produtos = produtos.filter(produtor__usuario=self.request.user)
        return produtos
