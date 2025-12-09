# API REST - Plataforma de Voluntariados y Actividades Comunitarias

API REST completa desarrollada con **Django** y **Django REST Framework** para gestionar una plataforma de voluntariados donde organizaciones publican actividades y voluntarios postulan a ellas.

---

## Estructura del Proyecto

```
Voluntariado_Proyecto/
├── drf/                      # Proyecto Django principal
│   ├── __init__.py
│   ├── settings.py           # Configuración del proyecto
│   ├── urls.py               # URLs principales
│   ├── wsgi.py               # WSGI para producción
│   └── asgi.py               # ASGI para async
├── voluntariados/            # App principal de voluntariados
│   ├── models.py             # Modelos de datos
│   ├── serializers.py        # Serializers de DRF
│   ├── views.py              # Views y ViewSets
│   ├── urls.py               # URLs de la API
│   ├── admin.py              # Configuración del admin
│   ├── forms.py              # Formularios
│   ├── migrations/           # Migraciones de BD
│   ├── templates/            # Templates HTML
│   └── static/               # Archivos estáticos
├── .venv/                    # Entorno virtual
├── manage.py                 # Utilidad de Django
├── database_setup.sql        # Script para crear BD MySQL
├── requirements.txt          # Dependencias del proyecto
└── README.md                 # Este archivo
```

---

## Tecnologías Utilizadas

- **Python 3.13**
- **Django 5.2.7**
- **Django REST Framework 3.16.1** - Framework para API REST
- **MySQL** - Base de datos principal
- **mysqlclient 2.2.7** - Conector MySQL para Python
- **drf-yasg 1.21.11** - Documentación automática con Swagger/ReDoc
- **django-filter 25.2** - Sistema avanzado de filtros

## Funcionalidades Principales

### 1. Gestión de Organizaciones
- CRUD completo de organizaciones
- Tipos: ONG, Fundación, Gobierno, Empresa, Comunidad
- Estadísticas por organización
- Listado de actividades por organización

### 2. Gestión de Actividades
- CRUD completo de actividades de voluntariado
- **Filtros implementados (REGLA 2):**
  - Por organización
  - Por fecha (desde/hasta)
  - Por cupos disponibles
  - Por estado
- Control automático de cupos
- Estados: Programada, En Curso, Completada, Cancelada, Suspendida

### 3. Gestión de Voluntarios
- CRUD completo de voluntarios
- Validación de RUT chileno
- Registro de habilidades y experiencia
- Historial de postulaciones
- Calificaciones promedio

### 4. Sistema de Postulaciones
- **REGLA 1:** Un voluntario NO puede postular dos veces a la misma actividad
- Control automático de cupos al aceptar postulaciones
- Estados: Pendiente, Aceptada, Rechazada, Cancelada, Completada
- Sistema de calificaciones (1-5)
- Endpoints personalizados:
  - `POST /api/postulacion/{id}/aceptar/` - Aceptar postulación
  - `POST /api/postulacion/{id}/rechazar/` - Rechazar postulación
  - `POST /api/postulacion/{id}/cancelar/` - Cancelar postulación
  - `POST /api/postulacion/{id}/completar/` - Marcar como completada

## Estructura de la Base de Datos

### Tablas Principales

#### `organizaciones`
- `id`, `nombre`, `tipo`, `descripcion`
- `email`, `telefono`, `direccion`, `sitio_web`
- `habilitado`, `created_at`, `updated_at`

#### `actividades`
- `id`, `organizacion_id`, `titulo`, `descripcion`
- `fecha_inicio`, `fecha_fin`, `hora_inicio`, `hora_fin`
- `ubicacion`, `cupos_totales`, `cupos_disponibles`
- `estado`, `habilidades_requeridas`, `requisitos`, `beneficios`
- `habilitado`, `created_at`, `updated_at`

#### `voluntarios`
- `id`, `user_id`, `rut`, `digito_verificador`
- `nombre`, `apellido`, `email`, `telefono`
- `fecha_nacimiento`, `direccion`
- `habilidades`, `experiencia`, `disponibilidad`
- `habilitado`, `created_at`, `updated_at`

#### `postulaciones`
- `id`, `voluntario_id`, `actividad_id`
- `fecha_postulacion`, `estado`, `mensaje`
- `respuesta_organizacion`, `fecha_respuesta`
- `calificacion`, `comentarios`
- `created_at`, `updated_at`
- **Constraint único:** `(voluntario_id, actividad_id)` - Implementa REGLA 1

## Instalación y Configuración

### 1. Clonar el repositorio
```bash
git clone https://github.com/Felipe555666/Voluntariado_Proyecto.git
cd Voluntariado_Proyecto
```

### 2. Crear y activar entorno virtual
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
source .venv/bin/activate  # Linux/Mac
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Configurar la base de datos MySQL

#### Opción 1: Usando el script SQL incluido
1. Abre WAMP y asegúrate que MySQL esté corriendo
2. Accede a phpMyAdmin (http://localhost/phpmyadmin)
3. Ve a la pestaña "SQL"
4. Ejecuta el contenido del archivo `database_setup.sql`

#### Opción 2: Crear manualmente
```sql
CREATE DATABASE voluntariados_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 5. Configurar variables de entorno (opcional)

Si quieres usar credenciales personalizadas, crea un archivo `.env`:

```env
VOLUNTARIADOS_DB_NAME=voluntariados_db
VOLUNTARIADOS_DB_USER=root
VOLUNTARIADOS_DB_PASSWORD=
VOLUNTARIADOS_DB_HOST=localhost
VOLUNTARIADOS_DB_PORT=3306
```

Por defecto usa:
- Usuario: `root`
- Password: vacía
- Host: `localhost`
- Puerto: `3306`

### 6. Ejecutar migraciones
```bash
python manage.py migrate
```

### 7. Crear superusuario
```bash
python manage.py createsuperuser
```

### 8. Ejecutar el servidor
```bash
python manage.py runserver
```

## Documentación de la API

### Acceder a la documentación interactiva

Una vez el servidor esté corriendo, accede a:

- **Swagger UI**: http://127.0.0.1:8000/
- **Swagger UI (alt)**: http://127.0.0.1:8000/swagger/
- **ReDoc**: http://127.0.0.1:8000/redoc/
- **Panel Admin**: http://127.0.0.1:8000/admin/

### Endpoints Principales

#### Organizaciones
```
GET    /api/organizacion/              # Listar todas
POST   /api/organizacion/              # Crear nueva
GET    /api/organizacion/{id}/         # Ver detalle
PUT    /api/organizacion/{id}/         # Actualizar
DELETE /api/organizacion/{id}/         # Eliminar
GET    /api/organizacion/{id}/actividades/    # Actividades de la org
GET    /api/organizacion/{id}/estadisticas/   # Estadísticas de la org
```

#### Actividades
```
GET    /api/actividad/                 # Listar todas
POST   /api/actividad/                 # Crear nueva
GET    /api/actividad/{id}/            # Ver detalle
PUT    /api/actividad/{id}/            # Actualizar
DELETE /api/actividad/{id}/            # Eliminar
GET    /api/actividad/{id}/postulaciones/     # Postulaciones de la actividad
GET    /api/actividad/{id}/disponibilidad/    # Ver cupos disponibles
GET    /api/actividad/proximas/               # Actividades próximas (30 días)

# Filtros disponibles (Query params)
?organizacion=1              # Filtrar por organización
?fecha_desde=2025-01-01      # Fecha de inicio desde
?fecha_hasta=2025-12-31      # Fecha de inicio hasta
?con_cupos=true              # Solo con cupos disponibles
?estado=programada           # Por estado
?search=educacion            # Búsqueda en título/descripción
?ordering=-fecha_inicio      # Ordenar por fecha descendente
```

#### Voluntarios
```
GET    /api/voluntario/                # Listar todos
POST   /api/voluntario/                # Crear nuevo
GET    /api/voluntario/{id}/           # Ver detalle
PUT    /api/voluntario/{id}/           # Actualizar
DELETE /api/voluntario/{id}/           # Eliminar
GET    /api/voluntario/{id}/postulaciones/    # Postulaciones del voluntario
GET    /api/voluntario/{id}/historial/        # Historial completo

# Filtros disponibles
?habilitado=true             # Solo habilitados
?habilidad=tecnologia        # Por habilidad específica
?search=Juan                 # Búsqueda en nombre/apellido
```

#### Postulaciones
```
GET    /api/postulacion/               # Listar todas
POST   /api/postulacion/               # Crear nueva
GET    /api/postulacion/{id}/          # Ver detalle
PUT    /api/postulacion/{id}/          # Actualizar
DELETE /api/postulacion/{id}/          # Eliminar
POST   /api/postulacion/{id}/aceptar/  # Aceptar postulación
POST   /api/postulacion/{id}/rechazar/ # Rechazar postulación
POST   /api/postulacion/{id}/cancelar/ # Cancelar postulación
POST   /api/postulacion/{id}/completar/ # Marcar completada

# Filtros disponibles
?voluntario=1                # Por voluntario
?actividad=1                 # Por actividad
?estado=pendiente            # Por estado
?ordering=-fecha_postulacion # Ordenar por fecha
```

## Autenticación

La API usa **Token Authentication**. 

### Obtener Token
```bash
POST /api/auth/login/
Content-Type: application/json

{
    "username": "tu_usuario",
    "password": "tu_password"
}

# Respuesta:
{
    "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

### Usar Token en Requests
```bash
GET /api/organizacion/
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

### Permisos
- **IsAuthenticatedOrReadOnly**: 
  - Organizaciones, Actividades, Voluntarios: Lectura pública, escritura autenticada
- **IsAuthenticated**: 
  - Postulaciones: Requiere autenticación para todas las operaciones

## Validaciones Implementadas

### Validaciones de Modelos

#### Organizacion
- ✅ Nombre obligatorio y no vacío
- ✅ Email con formato válido
- ✅ Teléfono con formato chileno válido

#### Actividad
- ✅ Fecha de fin posterior a fecha de inicio
- ✅ Cupos disponibles ≤ cupos totales
- ✅ Cupos disponibles ≥ 0
- ✅ Cupos totales: 1-1,000
- ✅ Fecha de inicio ≥ hoy

#### Voluntario
- ✅ RUT chileno válido (7-8 dígitos)
- ✅ Dígito verificador válido (0-9 o K)
- ✅ RUT único (constraint)
- ✅ Edad mínima: 16 años
- ✅ Teléfono con formato chileno válido

#### Postulacion
- ✅ **REGLA 1**: No duplicar postulación (voluntario + actividad único)
- ✅ Actividad debe tener cupos disponibles
- ✅ Voluntario debe estar habilitado
- ✅ Calificación entre 1-5
- ✅ Control automático de cupos al aceptar/cancelar

## Reglas de Negocio

### REGLA 1: Postulación Única
Un voluntario **NO puede postular dos veces** a la misma actividad.

**Implementación:**
- Constraint `unique_together` en modelo
- Validación en serializer
- Validación en método `clean()` del modelo

### REGLA 2: Filtros Obligatorios
Se debe poder filtrar actividades al menos por:

**✅ Implementado:**
1. **Organización**: `?organizacion=1`
2. **Fecha**: `?fecha_desde=2025-01-01&fecha_hasta=2025-12-31`
3. **Cupos disponibles**: `?con_cupos=true`

## Características Adicionales

### Control Automático de Cupos
- Al **aceptar** una postulación: cupos_disponibles -1
- Al **cancelar** una postulación aceptada: cupos_disponibles +1
- Validación automática de disponibilidad

### Endpoints Personalizados
- `/actividad/proximas/` - Actividades de los próximos 30 días
- `/organizacion/{id}/estadisticas/` - Métricas de la organización
- `/voluntario/{id}/historial/` - Historial con calificación promedio
- `/actividad/{id}/disponibilidad/` - Estado de cupos en tiempo real

### Búsqueda y Filtros
- **SearchFilter**: Búsqueda en múltiples campos
- **OrderingFilter**: Ordenamiento flexible
- **DjangoFilterBackend**: Filtros complejos

## Ejemplos de Uso

### Crear una Organización
```bash
POST /api/organizacion/
Authorization: Token <tu_token>
Content-Type: application/json

{
    "nombre": "Fundación Ayuda Social",
    "tipo": "fundacion",
    "descripcion": "Trabajamos por una comunidad mejor",
    "email": "contacto@fundacion.cl",
    "telefono": "+56912345678",
    "direccion": "Av. Principal 123, Santiago",
    "sitio_web": "https://fundacion.cl"
}
```

### Crear una Actividad
```bash
POST /api/actividad/
Authorization: Token <tu_token>
Content-Type: application/json

{
    "organizacion": 1,
    "titulo": "Limpieza de Playas",
    "descripcion": "Actividad de limpieza ambiental",
    "fecha_inicio": "2025-12-15",
    "fecha_fin": "2025-12-15",
    "hora_inicio": "09:00:00",
    "hora_fin": "13:00:00",
    "ubicacion": "Playa Las Torpederas, Valparaíso",
    "cupos_totales": 50,
    "cupos_disponibles": 50,
    "habilidades_requeridas": "Trabajo en equipo, Compromiso ambiental",
    "requisitos": "Mayores de 16 años, llevar bloqueador solar",
    "beneficios": "Certificado de participación, almuerzo incluido"
}
```

### Registrar un Voluntario
```bash
POST /api/voluntario/
Content-Type: application/json

{
    "rut": 12345678,
    "digito_verificador": "5",
    "nombre": "Juan",
    "apellido": "Pérez",
    "email": "juan.perez@email.com",
    "telefono": "+56987654321",
    "fecha_nacimiento": "2000-05-15",
    "habilidades": "Tecnología, Educación, Comunicación",
    "experiencia": "2 años como voluntario en programas educativos",
    "disponibilidad": "Fines de semana"
}
```

### Crear una Postulación
```bash
POST /api/postulacion/
Authorization: Token <tu_token>
Content-Type: application/json

{
    "voluntario": 1,
    "actividad": 1,
    "mensaje": "Me encantaría participar en esta actividad. Tengo experiencia previa en actividades ambientales."
}
```

### Aceptar una Postulación
```bash
POST /api/postulacion/1/aceptar/
Authorization: Token <tu_token>
Content-Type: application/json

{
    "respuesta": "¡Bienvenido! Tu postulación ha sido aceptada. Te esperamos el día de la actividad."
}
```

## Solución de Problemas

### Error de conexión a MySQL
```
django.db.utils.OperationalError: (2003, "Can't connect to MySQL server")
```
**Solución:** Asegúrate que WAMP/MySQL esté corriendo y que las credenciales sean correctas.

### Error "Table doesn't exist"
**Solución:** Ejecuta las migraciones:
```bash
python manage.py migrate
```

### Error al crear postulación duplicada
```
ValidationError: Este voluntario ya tiene una postulación para esta actividad.
```
**Solución:** Esto es esperado (REGLA 1). No se pueden crear postulaciones duplicadas.

## Licencia

Este proyecto fue desarrollado como proyecto educativo siguiendo las mejores prácticas de Django y DRF.

---

**Proyecto desarrollado con Django REST Framework para gestión de voluntariados y actividades comunitarias.**
