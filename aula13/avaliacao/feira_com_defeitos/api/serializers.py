from django.core.exceptions import ValidationError as ErroDoDjango
from rest_framework import serializers

from catalogo.models import JanelaSafra, Produto, Produtor, Unidade
from pedidos.models import ItemPedido, Pedido, PontoRetirada
from pedidos.servicos import criar_pedido


class UnidadeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Unidade
        fields = ["nome", "sigla", "fracionavel"]


class ProdutorResumoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produtor
        fields = ["nome", "slug", "comunidade"]


class JanelaSafraSerializer(serializers.ModelSerializer):
    class Meta:
        model = JanelaSafra
        fields = ["mes_inicio", "mes_fim", "situacao"]


class ProdutoSerializer(serializers.ModelSerializer):
    categoria = serializers.SlugRelatedField(slug_field="slug", read_only=True)
    unidade = UnidadeSerializer(read_only=True)
    produtor = ProdutorResumoSerializer(read_only=True)
    safras = JanelaSafraSerializer(many=True, read_only=True)
    disponivel_agora = serializers.SerializerMethodField()

    class Meta:
        model = Produto
        fields = [
            "slug", "nome", "variedade", "categoria", "preco_centavos",
            "estoque", "unidade", "produtor", "safras", "disponivel_agora",
        ]

    def get_disponivel_agora(self, produto) -> bool:
        return produto.pk in self.context["disponiveis"]


class ProdutoResumoSerializer(serializers.ModelSerializer):
    unidade = serializers.SlugRelatedField(slug_field="sigla", read_only=True)

    class Meta:
        model = Produto
        fields = ["slug", "nome", "preco_centavos", "unidade"]


class PainelProdutoSerializer(serializers.ModelSerializer):
    unidade = serializers.SlugRelatedField(slug_field="sigla", read_only=True)

    class Meta:
        model = Produto
        fields = ["slug", "nome", "preco_centavos", "estoque", "unidade"]


class ProdutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Produtor
        fields = ["nome", "slug", "comunidade", "cooperativa", "formas_pagamento"]


class ProdutorDetalheSerializer(serializers.ModelSerializer):
    produtos = ProdutoResumoSerializer(many=True, read_only=True)

    class Meta:
        model = Produtor
        fields = [
            "nome", "slug", "comunidade", "descricao", "cooperativa",
            "formas_pagamento", "chave_pix", "pedido_minimo_centavos", "produtos",
        ]


class PontoRetiradaSerializer(serializers.ModelSerializer):
    produtores = serializers.SlugRelatedField(slug_field="slug", many=True, read_only=True)

    class Meta:
        model = PontoRetirada
        fields = ["id", "nome", "municipio", "endereco", "horario", "produtores"]


class ItemEntradaSerializer(serializers.Serializer):
    produto = serializers.SlugRelatedField(slug_field="slug", queryset=Produto.objects.all())
    quantidade = serializers.DecimalField(max_digits=8, decimal_places=3)


class ItemSaidaSerializer(serializers.ModelSerializer):
    class Meta:
        model = ItemPedido
        fields = ["nome_produto", "nome_unidade", "preco_unitario_centavos", "quantidade"]


class PedidoSerializer(serializers.ModelSerializer):
    itens = ItemEntradaSerializer(many=True, write_only=True)
    itens_do_pedido = ItemSaidaSerializer(source="itens", many=True, read_only=True)

    class Meta:
        model = Pedido
        fields = [
            "codigo", "comprador", "telefone", "email", "ponto_retirada",
            "situacao", "criado_em", "itens", "itens_do_pedido",
        ]
        read_only_fields = ["codigo", "situacao", "criado_em"]
        extra_kwargs = {"telefone": {"write_only": True}, "email": {"write_only": True}}

    def validate_itens(self, itens):
        if not itens:
            raise serializers.ValidationError("O pedido precisa de pelo menos um item.")
        slugs = [item["produto"].slug for item in itens]
        if len(slugs) != len(set(slugs)):
            raise serializers.ValidationError("Cada produto aparece uma vez só.")
        return itens

    def create(self, dados):
        carrinho = {
            str(item["produto"].pk): str(item["quantidade"]) for item in dados["itens"]
        }
        try:
            return criar_pedido(carrinho, dados)
        except ErroDoDjango as erro:
            raise serializers.ValidationError({"itens": erro.messages})
