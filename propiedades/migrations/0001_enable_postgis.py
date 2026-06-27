"""
Habilita la extensión PostGIS en la base de datos.
Debe ejecutarse ANTES de crear las tablas con campos geográficos (PointField, etc.).
"""
from django.contrib.postgres.operations import CreateExtension
from django.db import migrations


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        CreateExtension("postgis"),
    ]
