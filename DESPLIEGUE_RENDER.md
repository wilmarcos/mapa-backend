# Desplegar el backend (Django + PostGIS) en Render

Este backend ya está preparado para producción en Render usando **Docker**
(que incluye las librerías geográficas GDAL/GEOS) y **PostgreSQL + PostGIS**.

## Qué se modificó respecto al original
- `requirements.txt`: se añadió `gunicorn`, `dj-database-url`, `whitenoise`.
- `settings.py`: lee `DATABASE_URL`, hosts de Render, estáticos con WhiteNoise, CSRF.
- `Dockerfile`: imagen con GDAL/GEOS/PROJ + dependencias.
- `entrypoint.sh`: migra, recolecta estáticos, carga datos y lanza Gunicorn.
- `propiedades/migrations/0001_enable_postgis.py`: activa PostGIS antes de crear las tablas.
- `render.yaml`: crea la base de datos y el servicio web conectados (despliegue en 1 clic).

## Método recomendado (Blueprint, casi automático)
1. Sube TODO el contenido de esta carpeta a un repositorio de GitHub.
2. En Render: **New + → Blueprint** → elige el repositorio → **Apply**.
3. Render crea la base de datos y el servicio web, y los conecta solo.
4. Espera a que el build termine (la primera vez tarda varios minutos).

## Acceso una vez desplegado
- Panel de administración con mapas: `https://TU-SERVICIO.onrender.com/admin/`
- API en GeoJSON: `https://TU-SERVICIO.onrender.com/api/propiedades/`

Usuario administrador (creado automáticamente): `admin@demo.com` / `1234`

## Si el panel /admin/ no carga estilos
Es normal en el primer arranque; recarga tras un par de minutos. WhiteNoise
sirve los estáticos ya recolectados.

## Si aparece un error de "extension postgis"
La migración la activa sola. Si tu plan no lo permitiera, abre la consola PSQL
de la base de datos en Render y ejecuta: CREATE EXTENSION postgis;
Luego vuelve a desplegar.

Las instrucciones detalladas paso a paso están en el mensaje del chat.
