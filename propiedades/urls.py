"""Rutas de la API."""
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from .views import (
    PropiedadViewSet, ServicioUrbanoViewSet, RegistroView, FavoritoViewSet, YoView,
)

router = DefaultRouter()
router.register(r"propiedades", PropiedadViewSet, basename="propiedad")
router.register(r"servicios", ServicioUrbanoViewSet, basename="servicio")
router.register(r"favoritos", FavoritoViewSet, basename="favorito")

urlpatterns = [
    path("", include(router.urls)),
    path("registro/", RegistroView.as_view(), name="registro"),
    path("login/", obtain_auth_token, name="login"),   # POST username+password -> token
    path("yo/", YoView.as_view(), name="yo"),          # GET -> datos del usuario autenticado
]
