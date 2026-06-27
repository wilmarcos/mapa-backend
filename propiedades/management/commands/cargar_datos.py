"""
Comando para cargar datos de ejemplo en la base de datos.
Uso:  python manage.py cargar_datos
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.contrib.gis.geos import Point
from propiedades.models import Propiedad, ServicioUrbano, Distrito, Perfil


DISTRITOS = ["Centro", "Sopocachi", "Miraflores", "San Pedro", "Calacoto",
             "Obrajes", "Cota Cota", "Achumani", "Irpavi", "Mallasa", "Villa Fátima"]

USUARIOS = [
    {"nombre": "Pablo Pérez", "correo": "propietario@demo.com", "rol": "propietario", "tel": "59171234567"},
    {"nombre": "Inmobiliaria Andina", "correo": "inmobiliaria@demo.com", "rol": "inmobiliaria", "tel": "59172345678"},
    {"nombre": "Administrador", "correo": "admin@demo.com", "rol": "admin", "tel": "59170000000"},
]

# (titulo, operacion, tipo, condicion, precio, sup, hab, ban, gar, distrito, lat, lng, dueño_correo, estado)
PROPIEDADES = [
    ("Moderna casa en Calacoto", "venta", "casa", "usada", 1250000, 280, 4, 3, 2, "Calacoto", -16.5400, -68.0850, "propietario@demo.com", "activa"),
    ("Departamento amplio en Sopocachi", "alquiler", "departamento", "usada", 3800, 95, 3, 2, 1, "Sopocachi", -16.5100, -68.1300, "inmobiliaria@demo.com", "activa"),
    ("Anticrético de monoambiente en San Pedro", "anticretico", "departamento", "usada", 110000, 48, 1, 1, 0, "San Pedro", -16.5050, -68.1350, "propietario@demo.com", "activa"),
    ("Casa familiar en Miraflores", "venta", "casa", "usada", 980000, 240, 5, 3, 2, "Miraflores", -16.4970, -68.1230, "inmobiliaria@demo.com", "activa"),
    ("Departamento nuevo en Obrajes", "venta", "departamento", "nueva", 720000, 110, 3, 2, 1, "Obrajes", -16.5300, -68.1050, "inmobiliaria@demo.com", "activa"),
    ("Local comercial en alquiler en el Centro", "alquiler", "local", "usada", 5200, 80, 0, 1, 0, "Centro", -16.4955, -68.1336, "inmobiliaria@demo.com", "activa"),
    ("Casa con vista en Cota Cota", "venta", "casa", "nueva", 1450000, 320, 5, 4, 3, "Cota Cota", -16.5550, -68.0700, "inmobiliaria@demo.com", "activa"),
    ("Anticrético de departamento en Achumani", "anticretico", "departamento", "usada", 180000, 85, 2, 2, 1, "Achumani", -16.5500, -68.0780, "propietario@demo.com", "activa"),
    ("Departamento en alquiler en Irpavi", "alquiler", "departamento", "usada", 4200, 100, 3, 2, 1, "Irpavi", -16.5430, -68.0820, "inmobiliaria@demo.com", "activa"),
    ("Terreno urbanizado en Mallasa", "venta", "terreno", "nueva", 350000, 400, 0, 0, 0, "Mallasa", -16.5800, -68.0950, "propietario@demo.com", "activa"),
    ("Casa en Villa Fátima", "venta", "casa", "usada", 650000, 200, 4, 2, 1, "Villa Fátima", -16.4830, -68.1180, "inmobiliaria@demo.com", "vendida"),
    ("Departamento económico en San Pedro", "alquiler", "departamento", "usada", 1800, 55, 2, 1, 0, "San Pedro", -16.5030, -68.1370, "propietario@demo.com", "activa"),
    ("Anticrético de casa en Obrajes", "anticretico", "casa", "usada", 250000, 160, 3, 2, 1, "Obrajes", -16.5320, -68.1080, "inmobiliaria@demo.com", "activa"),
    ("Departamento de lujo en Calacoto", "venta", "departamento", "nueva", 1100000, 145, 3, 3, 2, "Calacoto", -16.5380, -68.0830, "inmobiliaria@demo.com", "activa"),
    ("Habitación amplia en Sopocachi", "alquiler", "departamento", "usada", 1500, 30, 1, 1, 0, "Sopocachi", -16.5120, -68.1280, "propietario@demo.com", "activa"),
    ("Casa en construcción en Irpavi", "venta", "casa", "construccion", 890000, 260, 4, 3, 2, "Irpavi", -16.5450, -68.0800, "inmobiliaria@demo.com", "activa"),
]

SERVICIOS = [
    ("colegio", "Colegio San Calixto", -16.4990, -68.1360),
    ("colegio", "Colegio Alemán", -16.5260, -68.0900),
    ("colegio", "Colegio La Salle", -16.5080, -68.1250),
    ("hospital", "Hospital del Niño", -16.5010, -68.1280),
    ("hospital", "Hospital Arco Iris", -16.4940, -68.1300),
    ("hospital", "Clínica del Sur", -16.5360, -68.0870),
    ("supermercado", "Hipermaxi Calacoto", -16.5390, -68.0840),
    ("supermercado", "Ketal Sopocachi", -16.5110, -68.1290),
    ("supermercado", "Fidalga Miraflores", -16.4965, -68.1240),
    ("transporte", "Teleférico Verde - Irpavi", -16.5435, -68.0815),
    ("transporte", "Teleférico Amarillo - Sopocachi", -16.5130, -68.1310),
    ("transporte", "Terminal de Buses La Paz", -16.4920, -68.1430),
    ("parque", "Parque Urbano Central", -16.5000, -68.1320),
    ("parque", "Parque de la Costanera", -16.5350, -68.0950),
]


class Command(BaseCommand):
    help = "Carga distritos, usuarios, servicios urbanos y propiedades de ejemplo."

    def handle(self, *args, **options):
        self.stdout.write("Cargando datos de ejemplo…")

        # Distritos
        for d in DISTRITOS:
            Distrito.objects.get_or_create(nombre=d)

        # Usuarios (contraseña: 1234)
        dueños = {}
        for u in USUARIOS:
            user, creado = User.objects.get_or_create(
                username=u["correo"],
                defaults={"email": u["correo"], "first_name": u["nombre"]},
            )
            if creado:
                user.set_password("1234")
                if u["rol"] == "admin":
                    user.is_staff = True
                    user.is_superuser = True
                user.save()
            Perfil.objects.get_or_create(usuario=user, defaults={"rol": u["rol"], "telefono": u["tel"]})
            dueños[u["correo"]] = user

        # Servicios urbanos
        for cat, nombre, lat, lng in SERVICIOS:
            ServicioUrbano.objects.get_or_create(
                nombre=nombre, defaults={"categoria": cat, "geom": Point(lng, lat, srid=4326)}
            )

        # Propiedades
        creadas = 0
        for (titulo, op, tipo, cond, precio, sup, hab, ban, gar, dist, lat, lng, correo, estado) in PROPIEDADES:
            obj, creado = Propiedad.objects.get_or_create(
                titulo=titulo,
                defaults=dict(
                    operacion=op, tipo=tipo, condicion=cond, precio=precio, superficie=sup,
                    habitaciones=hab, banos=ban, garajes=gar, distrito=dist, estado=estado,
                    serv_agua=True, serv_luz=True, serv_gas=(tipo != "terreno"),
                    serv_internet=True, serv_seguridad=(op == "venta"),
                    telefono=dueños[correo].perfil.telefono,
                    propietario=dueños[correo],
                    geom=Point(lng, lat, srid=4326),
                ),
            )
            if creado:
                creadas += 1

        self.stdout.write(self.style.SUCCESS(
            f"Listo. {creadas} propiedades, {len(SERVICIOS)} servicios y {len(USUARIOS)} usuarios cargados."
        ))
        self.stdout.write("Cuentas: propietario@demo.com / inmobiliaria@demo.com / admin@demo.com  (clave: 1234)")
