"""
Vistas (API). Incluye filtros, la consulta espacial de cercanía (ST_DWithin)
y el registro/login de usuarios.
"""
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D
from rest_framework import viewsets, generics, status
from rest_framework.views import APIView
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from rest_framework.permissions import AllowAny, IsAuthenticated

from .models import Propiedad, ServicioUrbano, Favorito
from .serializers import (
    PropiedadSerializer, ServicioUrbanoSerializer,
    RegistroSerializer, FavoritoSerializer,
)
from .permissions import EsPropietarioOSoloLectura


class PropiedadViewSet(viewsets.ModelViewSet):
    """
    CRUD de propiedades (RF-11) + filtros (RF-03) + cercanía (RF-07).

    Filtros por querystring:
      ?operacion=venta&tipo=casa&distrito=Calacoto&condicion=nueva
      &hab=3&ban=2&min=100000&max=900000&q=texto
    """
    serializer_class = PropiedadSerializer
    permission_classes = [EsPropietarioOSoloLectura]

    def get_queryset(self):
        qs = Propiedad.objects.exclude(estado="inactiva")
        p = self.request.query_params
        if p.get("operacion"): qs = qs.filter(operacion=p["operacion"])
        if p.get("tipo"): qs = qs.filter(tipo=p["tipo"])
        if p.get("distrito"): qs = qs.filter(distrito=p["distrito"])
        if p.get("condicion"): qs = qs.filter(condicion=p["condicion"])
        if p.get("hab"): qs = qs.filter(habitaciones__gte=p["hab"])
        if p.get("ban"): qs = qs.filter(banos__gte=p["ban"])
        if p.get("min"): qs = qs.filter(precio__gte=p["min"])
        if p.get("max"): qs = qs.filter(precio__lte=p["max"])
        if p.get("q"):
            from django.db.models import Q
            qs = qs.filter(Q(titulo__icontains=p["q"]) | Q(direccion__icontains=p["q"]))
        return qs

    def perform_create(self, serializer):
        # El propietario es siempre el usuario autenticado.
        serializer.save(propietario=self.request.user)

    @action(detail=False, methods=["get"])
    def cercanas(self, request):
        """
        Propiedades dentro de un radio (km) de un punto (RF-07).
        Ejemplo: /api/propiedades/cercanas/?lat=-16.54&lng=-68.08&km=5
        Usa la consulta espacial ST_DWithin de PostGIS.
        """
        try:
            lat = float(request.query_params["lat"])
            lng = float(request.query_params["lng"])
        except (KeyError, ValueError):
            return Response({"error": "Debes enviar lat y lng."}, status=status.HTTP_400_BAD_REQUEST)
        km = float(request.query_params.get("km", 5))
        punto = Point(lng, lat, srid=4326)
        qs = (Propiedad.objects.exclude(estado="inactiva")
              .filter(geom__dwithin=(punto, D(km=km)))
              .annotate(distancia=Distance("geom", punto))
              .order_by("distancia"))
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


class ServicioUrbanoViewSet(viewsets.ReadOnlyModelViewSet):
    """Servicios urbanos para las capas de contexto (RF-08)."""
    serializer_class = ServicioUrbanoSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        qs = ServicioUrbano.objects.all()
        cat = self.request.query_params.get("categoria")
        return qs.filter(categoria=cat) if cat else qs


class RegistroView(generics.CreateAPIView):
    """POST /api/registro/  -> crea usuario y devuelve token."""
    serializer_class = RegistroSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {"token": token.key, "nombre": user.first_name, "correo": user.email,
             "rol": user.perfil.rol},
            status=status.HTTP_201_CREATED,
        )


class FavoritoViewSet(viewsets.ModelViewSet):
    """Favoritos del usuario autenticado (RF-09)."""
    serializer_class = FavoritoSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Favorito.objects.filter(usuario=self.request.user)

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class YoView(APIView):
    """GET /api/yo/  -> datos del usuario autenticado (para el frontend)."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        u = request.user
        perfil = getattr(u, "perfil", None)
        return Response({
            "id": u.id,
            "nombre": u.get_full_name() or u.username,
            "correo": u.email or u.username,
            "rol": getattr(perfil, "rol", "comprador"),
            "telefono": getattr(perfil, "telefono", ""),
        })
