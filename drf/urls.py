from django.contrib import admin
from django.urls import path, include
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from rest_framework.authtoken.views import obtain_auth_token

# Configuración de Swagger para documentación de la API
schema_view = get_schema_view(
   openapi.Info(
      title="API Voluntariados y Actividades Comunitarias",
      default_version='v1',
      description="""
      API REST completa para Plataforma de Voluntariados y Actividades Comunitarias.
      
      **Funcionalidades principales:**
      - Gestión de Organizaciones
      - Publicación y gestión de Actividades de voluntariado
      - Registro y gestión de Voluntarios
      - Sistema de Postulaciones con validaciones de negocio
      
      **Autenticación:** 
      Token-based authentication (TokenAuthentication)
      
      **Reglas de negocio implementadas:**
      1. Un voluntario NO puede postular dos veces a la misma actividad
      2. Filtros disponibles para actividades: organización, fecha, cupos disponibles
      
      **Endpoints principales:**
      - `/api/organizacion/` - CRUD de organizaciones
      - `/api/actividad/` - CRUD de actividades con filtros
      - `/api/voluntario/` - CRUD de voluntarios
      - `/api/postulacion/` - CRUD de postulaciones
      """,
      terms_of_service="https://www.example.com/policies/terms/",
      contact=openapi.Contact(email="contacto@voluntariados.local"),
      license=openapi.License(name="MIT License"),
   ),
   public=True,
   permission_classes=(permissions.AllowAny,),
)

urlpatterns = [ 
    # Panel de Administración de Django
    path('admin/', admin.site.urls),
    
    # Autenticación por Token
    path('api/auth/login/', obtain_auth_token, name='api_token_auth'),
    
    # Documentación de la API con Swagger/ReDoc
    path('swagger/', schema_view.with_ui('swagger', cache_timeout=0), name='schema-swagger-ui'),
    path('redoc/', schema_view.with_ui('redoc', cache_timeout=0), name='schema-redoc'),
    path('swagger.json', schema_view.without_ui(cache_timeout=0), name='schema-json'),
    
    # Aplicación Web - Voluntariados (HTML y API)
    path('', include('voluntariados.urls')),
]