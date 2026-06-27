"""
Modelos del sistema. Usa GeoDjango: los campos geográficos se almacenan
en PostGIS y permiten consultas espaciales (distancia, contención, etc.).
"""
from django.contrib.gis.db import models
from django.contrib.auth.models import User


class Perfil(models.Model):
    """Datos extra del usuario, incluido su rol (RF-10)."""
    ROLES = [
        ("comprador", "Comprador / Arrendatario"),
        ("propietario", "Propietario"),
        ("inmobiliaria", "Inmobiliaria"),
        ("admin", "Administrador"),
    ]
    usuario = models.OneToOneField(User, on_delete=models.CASCADE, related_name="perfil")
    rol = models.CharField(max_length=20, choices=ROLES, default="comprador")
    telefono = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return f"{self.usuario.username} ({self.rol})"


class Distrito(models.Model):
    """
    Distrito o zona de la ciudad. El polígono (geom) permite consultas como
    ST_Contains para saber en qué distrito cae una propiedad.
    """
    nombre = models.CharField(max_length=80, unique=True)
    geom = models.MultiPolygonField(srid=4326, null=True, blank=True)

    class Meta:
        verbose_name_plural = "Distritos"

    def __str__(self):
        return self.nombre


class Propiedad(models.Model):
    """Vivienda en venta, alquiler o anticrético."""
    OPERACIONES = [("venta", "Venta"), ("alquiler", "Alquiler"), ("anticretico", "Anticrético")]
    TIPOS = [("casa", "Casa"), ("departamento", "Departamento"), ("terreno", "Terreno"), ("local", "Local comercial")]
    CONDICIONES = [("nueva", "Nueva"), ("usada", "Usada"), ("construccion", "En construcción")]
    ESTADOS = [("activa", "Activa"), ("vendida", "Vendida"), ("inactiva", "Inactiva")]

    titulo = models.CharField(max_length=150)
    direccion = models.CharField(max_length=200, blank=True)
    operacion = models.CharField(max_length=15, choices=OPERACIONES)
    tipo = models.CharField(max_length=15, choices=TIPOS)
    condicion = models.CharField(max_length=15, choices=CONDICIONES, default="usada")
    precio = models.DecimalField(max_digits=12, decimal_places=2)
    superficie = models.PositiveIntegerField(default=0, help_text="m²")
    habitaciones = models.PositiveIntegerField(default=0)
    banos = models.PositiveIntegerField(default=0)
    garajes = models.PositiveIntegerField(default=0)
    distrito = models.CharField(max_length=80, blank=True)
    descripcion = models.TextField(blank=True)

    # Servicios disponibles
    serv_agua = models.BooleanField(default=False)
    serv_luz = models.BooleanField(default=False)
    serv_gas = models.BooleanField(default=False)
    serv_internet = models.BooleanField(default=False)
    serv_seguridad = models.BooleanField(default=False)

    propietario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="propiedades")
    telefono = models.CharField(max_length=20, blank=True)
    estado = models.CharField(max_length=12, choices=ESTADOS, default="activa")

    # CAMPO GEOGRÁFICO: ubicación como punto (lat/lng), SRID 4326 (WGS84)
    geom = models.PointField(srid=4326)

    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Propiedades"
        ordering = ["-creado"]
        indexes = [models.Index(fields=["operacion", "tipo", "distrito"])]

    def __str__(self):
        return f"{self.titulo} ({self.get_operacion_display()})"


class ServicioUrbano(models.Model):
    """Punto de contexto urbano: colegio, hospital, etc. (RF-08)."""
    CATEGORIAS = [
        ("colegio", "Colegio"),
        ("hospital", "Hospital"),
        ("supermercado", "Supermercado"),
        ("transporte", "Transporte"),
        ("parque", "Parque"),
    ]
    categoria = models.CharField(max_length=15, choices=CATEGORIAS)
    nombre = models.CharField(max_length=120)
    geom = models.PointField(srid=4326)

    class Meta:
        verbose_name_plural = "Servicios urbanos"

    def __str__(self):
        return f"{self.nombre} ({self.categoria})"


class Favorito(models.Model):
    """Propiedad guardada por un usuario (RF-09)."""
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="favoritos")
    propiedad = models.ForeignKey(Propiedad, on_delete=models.CASCADE, related_name="favoritos")
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("usuario", "propiedad")

    def __str__(self):
        return f"{self.usuario.username} ❤ {self.propiedad.titulo}"
