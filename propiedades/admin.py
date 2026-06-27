"""Registro en el panel de administración de Django (RF-12)."""
from django.contrib import admin
from django.contrib.gis.admin import GISModelAdmin
from .models import Propiedad, ServicioUrbano, Distrito, Perfil, Favorito


@admin.register(Propiedad)
class PropiedadAdmin(GISModelAdmin):
    list_display = ("titulo", "operacion", "tipo", "precio", "distrito", "estado", "propietario")
    list_filter = ("operacion", "tipo", "condicion", "estado", "distrito")
    search_fields = ("titulo", "direccion", "descripcion")


@admin.register(ServicioUrbano)
class ServicioUrbanoAdmin(GISModelAdmin):
    list_display = ("nombre", "categoria")
    list_filter = ("categoria",)


@admin.register(Distrito)
class DistritoAdmin(GISModelAdmin):
    list_display = ("nombre",)


admin.site.register(Perfil)
admin.site.register(Favorito)
