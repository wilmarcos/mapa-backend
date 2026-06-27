"""
Serializadores. PropiedadSerializer usa GeoFeatureModelSerializer para
entregar los datos en formato GeoJSON, que Leaflet consume directamente.
"""
from django.contrib.auth.models import User
from django.contrib.gis.geos import Point
from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from .models import Propiedad, ServicioUrbano, Perfil, Favorito


class PropiedadSerializer(GeoFeatureModelSerializer):
    """Salida y entrada en GeoJSON. 'geom' es la geometría del Feature."""
    propietario_nombre = serializers.CharField(source="propietario.get_full_name", read_only=True)
    operacion_display = serializers.CharField(source="get_operacion_display", read_only=True)

    class Meta:
        model = Propiedad
        geo_field = "geom"
        fields = (
            "id", "titulo", "direccion", "operacion", "operacion_display", "tipo",
            "condicion", "precio", "superficie", "habitaciones", "banos", "garajes",
            "distrito", "descripcion",
            "serv_agua", "serv_luz", "serv_gas", "serv_internet", "serv_seguridad",
            "telefono", "estado", "propietario", "propietario_nombre", "creado",
        )
        read_only_fields = ("propietario", "creado")


class ServicioUrbanoSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = ServicioUrbano
        geo_field = "geom"
        fields = ("id", "categoria", "nombre")


class RegistroSerializer(serializers.Serializer):
    """Crea un usuario con su perfil/rol (RF-10)."""
    nombre = serializers.CharField()
    correo = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=4)
    telefono = serializers.CharField(required=False, allow_blank=True)
    rol = serializers.ChoiceField(choices=[r[0] for r in Perfil.ROLES], default="comprador")

    def validate_correo(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("Ese correo ya está registrado.")
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["correo"],
            email=validated_data["correo"],
            password=validated_data["password"],
            first_name=validated_data["nombre"],
        )
        Perfil.objects.create(
            usuario=user,
            rol=validated_data.get("rol", "comprador"),
            telefono=validated_data.get("telefono", ""),
        )
        return user


class FavoritoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorito
        fields = ("id", "propiedad", "creado")
        read_only_fields = ("creado",)
