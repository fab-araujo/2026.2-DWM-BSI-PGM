from django.urls import path

from . import views

app_name = "portal"

urlpatterns = [
    path("", views.catalogo, name="catalogo"),
    path("pedido/", views.fazer_pedido, name="pedido"),
]
