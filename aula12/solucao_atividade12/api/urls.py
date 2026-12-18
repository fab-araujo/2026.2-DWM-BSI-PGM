from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework import routers

from . import views

router = routers.DefaultRouter()
router.register("produtos", views.ProdutoViewSet, basename="produto")
router.register("pedidos", views.PedidoViewSet)
router.register("produtores", views.ProdutorViewSet)
router.register("pontos-retirada", views.PontoRetiradaViewSet)
router.register("painel/produtos", views.PainelProdutoViewSet, basename="painel-produto")

urlpatterns = [
    path("", include(router.urls)),
    path("token/", views.ObterToken.as_view(), name="token"),
    path("schema/", SpectacularAPIView.as_view(), name="schema"),
    path("docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
