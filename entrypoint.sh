#!/usr/bin/env bash
# Script que se ejecuta cada vez que arranca el servidor en Render.
set -e

echo "==> Generando migraciones de la app (si faltan)..."
python manage.py makemigrations propiedades --noinput || true

echo "==> Aplicando migraciones (con reintentos por si la BD aún no responde)..."
intento=0
until python manage.py migrate --noinput; do
  intento=$((intento + 1))
  if [ "$intento" -ge 10 ]; then
    echo "ERROR: no se pudo conectar a la base de datos tras 10 intentos."
    exit 1
  fi
  echo "La base de datos no está lista. Reintento $intento en 5s..."
  sleep 5
done

echo "==> Recolectando archivos estáticos..."
python manage.py collectstatic --noinput

echo "==> Cargando datos de ejemplo..."
python manage.py cargar_datos || true

echo "==> Iniciando Gunicorn..."
exec gunicorn mapa_inmobiliario.wsgi:application \
  --bind "0.0.0.0:${PORT:-10000}" \
  --workers 2 \
  --timeout 120
