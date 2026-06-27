# ⚙️ Backend — Django + GeoDjango + PostGIS

API REST geoespacial para el **Mapa Inmobiliario La Paz**. Entrega las propiedades
en formato **GeoJSON** para que el frontend (Leaflet) las dibuje en el mapa.

> Esta es la parte que NO se puede abrir con doble clic: necesita instalar
> PostgreSQL, PostGIS y Python. Sigue los pasos con calma; están explicados uno por uno.

---

## 🧱 Estructura

```
backend-django/
├── manage.py
├── requirements.txt
├── .env.example
├── mapa_inmobiliario/        ← configuración del proyecto
│   ├── settings.py           ← base de datos PostGIS, DRF, CORS
│   ├── urls.py
│   └── wsgi.py / asgi.py
└── propiedades/              ← la aplicación
    ├── models.py             ← Propiedad con PointField (PostGIS)
    ├── serializers.py        ← salida GeoJSON
    ├── views.py              ← filtros + cercanía (ST_DWithin) + auth
    ├── urls.py               ← rutas de la API
    ├── admin.py              ← panel de administración
    ├── permissions.py
    └── management/commands/cargar_datos.py   ← datos de ejemplo
```

---

## 1) Instalar lo necesario (una sola vez)

### a) Python 3.10 o superior
Descárgalo de https://www.python.org/ (en Windows marca **“Add Python to PATH”**).

### b) PostgreSQL + PostGIS
- **Windows:** instala **PostgreSQL** desde https://www.postgresql.org/download/windows/
  y, al final, en **Stack Builder**, instala la extensión **PostGIS**.
- **Mac:** lo más fácil es **Postgres.app** (https://postgresapp.com/), que ya trae PostGIS.
- **Linux (Ubuntu):**
  ```bash
  sudo apt update
  sudo apt install postgresql postgis gdal-bin libgdal-dev
  ```

> GeoDjango necesita las librerías **GDAL/GEOS/PROJ**. En Windows vienen con el
> instalador de PostGIS; en Mac con Postgres.app; en Linux con `gdal-bin libgdal-dev`.

---

## 2) Crear la base de datos

Abre la terminal de PostgreSQL (**psql** o **pgAdmin**) y ejecuta:

```sql
CREATE DATABASE mapa_inmobiliario;
\c mapa_inmobiliario
CREATE EXTENSION postgis;
```

La línea `CREATE EXTENSION postgis;` es la que activa las funciones geográficas.

---

## 3) Preparar el proyecto Python

Abre una terminal **dentro de la carpeta `backend-django`** y ejecuta:

```bash
# 1. Crear y activar un entorno virtual
python -m venv venv

# Activar:
#   Windows:
venv\Scripts\activate
#   Mac / Linux:
source venv/bin/activate

# 2. Instalar las dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
#    Copia .env.example a .env y ajusta DB_USER y DB_PASSWORD
#   Windows:
copy .env.example .env
#   Mac / Linux:
cp .env.example .env
```

Edita el archivo **`.env`** y pon tu usuario y contraseña de PostgreSQL.

---

## 4) Crear las tablas y cargar datos

```bash
python manage.py migrate
python manage.py cargar_datos
```

- `migrate` crea las tablas (incluida la columna geográfica en PostGIS).
- `cargar_datos` inserta 16 propiedades, servicios urbanos y 3 usuarios de prueba.

(Opcional) crea tu propio superusuario para el panel admin:
```bash
python manage.py createsuperuser
```

---

## 5) Ejecutar el servidor

```bash
python manage.py runserver
```

Quedará disponible en **http://127.0.0.1:8000/**

| URL | Para qué |
|-----|----------|
| http://127.0.0.1:8000/api/propiedades/ | Lista de propiedades (GeoJSON) |
| http://127.0.0.1:8000/api/propiedades/cercanas/?lat=-16.54&lng=-68.08&km=5 | Cercanas (5 km) |
| http://127.0.0.1:8000/api/servicios/ | Servicios urbanos |
| http://127.0.0.1:8000/api/registro/ | Crear usuario (POST) |
| http://127.0.0.1:8000/api/login/ | Obtener token (POST) |
| http://127.0.0.1:8000/admin/ | Panel de administración |

Cuentas de prueba: `propietario@demo.com`, `inmobiliaria@demo.com`, `admin@demo.com` — clave `1234`.

---

## 6) Conectar el frontend con el backend

En el frontend, el archivo `js/datos.js` trae datos fijos. Para usar la API real,
reemplaza esa carga por una llamada `fetch()`. Ejemplo:

```javascript
// En lugar de usar PROPIEDADES_EJEMPLO, pide los datos al backend:
const resp = await fetch("http://127.0.0.1:8000/api/propiedades/");
const geojson = await resp.json();

// geojson.features es un arreglo en formato GeoJSON.
// Cada feature trae: feature.properties (datos) y feature.geometry.coordinates [lng, lat].
const propiedades = geojson.features.map(f => ({
  id: f.id,
  ...f.properties,
  lng: f.geometry.coordinates[0],
  lat: f.geometry.coordinates[1],
}));
```

Para mostrar el GeoJSON directamente en Leaflet también puedes usar `L.geoJSON(geojson)`.

> El backend ya tiene **CORS abierto** en desarrollo, así que el frontend puede
> llamarlo desde otro puerto sin problemas.

---

## 🔎 Consultas espaciales que usa el proyecto (PostGIS)

| Función | Dónde se usa |
|---------|--------------|
| `geom = PointField(srid=4326)` | Guarda la ubicación de cada propiedad |
| `ST_DWithin` (`geom__dwithin`) | Propiedades dentro de un radio de 5 km |
| `ST_Distance` (`Distance`) | Ordenar resultados por cercanía |
| `ST_Contains` | (Distrito) saber en qué zona cae un punto |

---

## ❓ Problemas frecuentes

| Problema | Solución |
|----------|----------|
| `Could not find the GDAL library` | Falta GDAL. Instala PostGIS (Win), Postgres.app (Mac) o `gdal-bin libgdal-dev` (Linux). |
| `password authentication failed` | Revisa `DB_USER` y `DB_PASSWORD` en `.env`. |
| `type "geometry" does not exist` | Faltó `CREATE EXTENSION postgis;` en la base de datos. |
| El frontend no carga datos | Verifica que el servidor esté corriendo y la URL `http://127.0.0.1:8000/api/...`. |

---

Proyecto para la materia **Sistemas de Información Geográfica** — Universidad Pública de El Alto.
