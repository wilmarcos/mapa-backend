# Imagen base de Python
FROM python:3.12-slim

# Evita archivos .pyc y muestra los logs en tiempo real
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Librerías del sistema que GeoDjango necesita (GDAL, GEOS, PROJ)
# y el cliente de PostgreSQL.
RUN apt-get update && apt-get install -y --no-install-recommends \
    binutils \
    libproj-dev \
    libgeos-dev \
    gdal-bin \
    libgdal-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Instala las dependencias de Python primero (mejor uso de la caché)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia el resto del proyecto
COPY . .

# Permite ejecutar el script de arranque
RUN chmod +x entrypoint.sh

# Puerto en el que escucha la aplicación (Render usa la variable PORT)
EXPOSE 10000

# Al arrancar: migra, recolecta estáticos, carga datos y lanza Gunicorn
CMD ["./entrypoint.sh"]
