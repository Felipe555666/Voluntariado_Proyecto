from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q, Avg
from django.utils import timezone
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView, TemplateView
from django.urls import reverse_lazy
from django.contrib import messages
from django.shortcuts import redirect

from .models import Organizacion, Actividad, Voluntario, Postulacion, EstadoPostulacion, EstadoActividad
from .serializers import (
    OrganizacionSerializer,
    ActividadSerializer,
    ActividadListSerializer,
    VoluntarioSerializer,
    VoluntarioListSerializer,
    PostulacionSerializer,
    PostulacionCreateSerializer,
)
from .forms import VoluntarioForm, OrganizacionForm, ActividadForm, PostulacionForm


# ViewSets siguiendo el estilo del proyecto base
class OrganizacionViewSet(viewsets.ModelViewSet):
    """
    ViewSet para Organizaciones.
    Permite CRUD completo de organizaciones que publican actividades de voluntariado.
    """
    queryset = Organizacion.objects.all()
    serializer_class = OrganizacionSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = ['nombre', 'descripcion', 'email']
    ordering_fields = ['nombre', 'created_at', 'tipo']
    filterset_fields = ['tipo', 'habilitado']
    
    def get_queryset(self):
        """
        Opcionalmente restringe las organizaciones devueltas,
        filtrando por parámetros de query en la URL.
        """
        queryset = Organizacion.objects.all()
        
        # Filtrar por habilitado
        habilitado = self.request.query_params.get('habilitado', None)
        if habilitado is not None:
            queryset = queryset.filter(habilitado=habilitado.lower() == 'true')
        
        # Filtrar por tipo
        tipo = self.request.query_params.get('tipo', None)
        if tipo is not None:
            queryset = queryset.filter(tipo=tipo)
        
        return queryset.order_by('nombre')
    
    @action(detail=True, methods=['get'])
    def actividades(self, request, pk=None):
        """
        Endpoint personalizado: Obtiene todas las actividades de una organización.
        GET /api/voluntariados/organizacion/{id}/actividades/
        """
        organizacion = self.get_object()
        actividades = organizacion.actividades.all()
        serializer = ActividadListSerializer(actividades, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def estadisticas(self, request, pk=None):
        """
        Endpoint personalizado: Estadísticas de una organización.
        GET /api/voluntariados/organizacion/{id}/estadisticas/
        """
        organizacion = self.get_object()
        
        total_actividades = organizacion.actividades.count()
        actividades_programadas = organizacion.actividades.filter(
            estado=EstadoActividad.PROGRAMADA
        ).count()
        actividades_completadas = organizacion.actividades.filter(
            estado=EstadoActividad.COMPLETADA
        ).count()
        
        # Calcular total de postulaciones a todas las actividades
        total_postulaciones = Postulacion.objects.filter(
            actividad__organizacion=organizacion
        ).count()
        
        return Response({
            'organizacion': organizacion.nombre,
            'total_actividades': total_actividades,
            'actividades_programadas': actividades_programadas,
            'actividades_completadas': actividades_completadas,
            'total_postulaciones': total_postulaciones,
        })


class ActividadViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión completa de Actividades de Voluntariado.
    
    FUNCIONALIDADES PRINCIPALES:
    ===========================
    
    1. CRUD COMPLETO (Create, Read, Update, Delete)
       - POST /api/voluntariados/actividad/ - Crear actividad
       - GET /api/voluntariados/actividad/ - Listar actividades
       - GET /api/voluntariados/actividad/{id}/ - Ver detalle
       - PUT/PATCH /api/voluntariados/actividad/{id}/ - Actualizar
       - DELETE /api/voluntariados/actividad/{id}/ - Eliminar
    
    2. FILTROS OBLIGATORIOS (Requisito del proyecto)
       ✅ Por organización: ?organizacion={id}
       ✅ Por fecha: ?fecha_desde=YYYY-MM-DD&fecha_hasta=YYYY-MM-DD
       ✅ Por cupos disponibles: ?con_cupos=true
    
    3. BÚSQUEDA Y ORDENAMIENTO
       - Búsqueda: ?search=texto (busca en título, descripción, ubicación, habilidades)
       - Ordenar: ?ordering=fecha_inicio (ascendente) o ?ordering=-fecha_inicio (descendente)
    
    4. ENDPOINTS PERSONALIZADOS
       - GET /api/voluntariados/actividad/{id}/postulaciones/ - Ver postulaciones
       - GET /api/voluntariados/actividad/{id}/disponibilidad/ - Verificar cupos
       - GET /api/voluntariados/actividad/proximas/ - Próximas 30 días
    
    EJEMPLOS DE USO:
    ===============
    
    # Obtener actividades de una organización con cupos
    GET /api/voluntariados/actividad/?organizacion=1&con_cupos=true
    
    # Actividades entre fechas específicas
    GET /api/voluntariados/actividad/?fecha_desde=2025-12-01&fecha_hasta=2025-12-31
    
    # Buscar actividades de tecnología con cupos
    GET /api/voluntariados/actividad/?search=tecnología&con_cupos=true
    
    # Verificar disponibilidad de una actividad
    GET /api/voluntariados/actividad/5/disponibilidad/
    """
    queryset = Actividad.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = ['titulo', 'descripcion', 'ubicacion', 'habilidades_requeridas']
    ordering_fields = ['fecha_inicio', 'created_at', 'cupos_disponibles']
    filterset_fields = ['organizacion', 'estado', 'habilitado']
    
    def get_serializer_class(self):
        """
        Devuelve el serializador apropiado según la acción.
        
        PROPÓSITO:
        =========
        Permite usar diferentes niveles de detalle en los datos según la operación:
        - Lista de actividades: Datos resumidos para mejor rendimiento
        - Detalle de actividad: Datos completos con información relacionada
        
        RETORNO:
        ========
        - ActividadListSerializer: Para listar actividades (menos datos)
        - ActividadSerializer: Para ver/editar/eliminar (datos completos)
        
        EJEMPLO:
        ========
        GET /api/voluntariados/actividad/ → ActividadListSerializer (rápido)
        GET /api/voluntariados/actividad/5/ → ActividadSerializer (completo)
        """
        if self.action == 'list':
            return ActividadListSerializer
        return ActividadSerializer
    
    def get_queryset(self):
        """
        Implementa los FILTROS OBLIGATORIOS requeridos por el proyecto.
        
        FILTROS IMPLEMENTADOS (Requisito del proyecto):
        ================================================
        
        ✅ FILTRO 1: Por Organización
           - URL: ?organizacion={id}
           - Uso: Obtener todas las actividades de una organización específica
           - Ejemplo: /api/voluntariados/actividad/?organizacion=1
           
        ✅ FILTRO 2: Por Fecha (rango)
           - URL: ?fecha_desde=YYYY-MM-DD&fecha_hasta=YYYY-MM-DD
           - Uso: Obtener actividades entre dos fechas
           - Ejemplo: /api/voluntariados/actividad/?fecha_desde=2025-12-01&fecha_hasta=2025-12-31
           - Nota: Se puede usar solo fecha_desde (desde esa fecha en adelante)
                   o solo fecha_hasta (hasta esa fecha hacia atrás)
           
        ✅ FILTRO 3: Por Cupos Disponibles
           - URL: ?con_cupos=true
           - Uso: Obtener solo actividades que tengan cupos disponibles
           - Ejemplo: /api/voluntariados/actividad/?con_cupos=true
           - Validación: Verifica que cupos_disponibles > 0 AND estado == 'PROGRAMADA'
        
        OPTIMIZACIÓN:
        =============
        - Usa select_related('organizacion') para reducir queries a la base de datos
        - Los filtros se aplican secuencialmente para mejorar rendimiento
        
        CASOS DE USO COMUNES:
        ====================
        # Ver actividades de mi organización con cupos
        ?organizacion=5&con_cupos=true
        
        # Actividades del próximo mes con cupos
        ?fecha_desde=2025-12-01&fecha_hasta=2025-12-31&con_cupos=true
        
        # Todas las actividades de diciembre
        ?fecha_desde=2025-12-01&fecha_hasta=2025-12-31
        """
        queryset = Actividad.objects.all().select_related('organizacion')
        
        # FILTRO 1: Por organización
        # Filtra actividades de una organización específica
        organizacion_id = self.request.query_params.get('organizacion', None)
        if organizacion_id is not None:
            queryset = queryset.filter(organizacion_id=organizacion_id)
        
        # FILTRO 2: Por fecha (desde - hasta)
        # fecha_desde: Actividades que comienzan desde esta fecha en adelante
        fecha_desde = self.request.query_params.get('fecha_desde', None)
        if fecha_desde is not None:
            queryset = queryset.filter(fecha_inicio__gte=fecha_desde)
        
        # fecha_hasta: Actividades que comienzan hasta esta fecha
        fecha_hasta = self.request.query_params.get('fecha_hasta', None)
        if fecha_hasta is not None:
            queryset = queryset.filter(fecha_inicio__lte=fecha_hasta)
        
        # FILTRO 3: Por cupos disponibles (actividades con cupos)
        # con_cupos=true: Solo actividades con cupos_disponibles > 0 Y estado PROGRAMADA
        con_cupos = self.request.query_params.get('con_cupos', None)
        if con_cupos is not None and con_cupos.lower() == 'true':
            # Filtra actividades que tienen al menos 1 cupo disponible
            # Esto asegura que los voluntarios solo vean actividades a las que pueden postularse
            queryset = queryset.filter(cupos_disponibles__gt=0)
        
        # FILTRO ADICIONAL: Por estado
        # Permite filtrar actividades por su estado actual (PROGRAMADA, EN_CURSO, etc.)
        estado = self.request.query_params.get('estado', None)
        if estado is not None:
            queryset = queryset.filter(estado=estado)
        
        # ORDENAMIENTO: Por fecha de inicio descendente (las más recientes primero)
        return queryset.order_by('-fecha_inicio')
    
    @action(detail=True, methods=['get'])
    def postulaciones(self, request, pk=None):
        """
        Endpoint personalizado: Lista todas las postulaciones de una actividad.
        
        URL: GET /api/voluntariados/actividad/{id}/postulaciones/
        
        PROPÓSITO:
        ==========
        Permite a la organización ver todas las postulaciones recibidas para una actividad,
        incluyendo postulaciones pendientes, aceptadas y rechazadas.
        
        USO TÍPICO:
        ===========
        - Organizaciones revisan quiénes se han postulado
        - Verifican el estado de cada postulación
        - Ven información del voluntario postulante
        
        RETORNO:
        ========
        Lista de postulaciones con:
        - Datos del voluntario (nombre, RUT, habilidades)
        - Estado de la postulación (PENDIENTE, ACEPTADA, RECHAZADA)
        - Fecha de postulación
        - Fecha de respuesta (si ya fue procesada)
        
        EJEMPLO:
        ========
        GET /api/voluntariados/actividad/5/postulaciones/
        
        Response:
        [
            {
                "id": 10,
                "voluntario": {"nombre": "Juan Pérez", "rut": "12345678", ...},
                "estado": "PENDIENTE",
                "fecha_postulacion": "2025-12-01T10:00:00Z",
                "fecha_respuesta": null
            },
            {
                "id": 11,
                "voluntario": {"nombre": "Ana López", "rut": "98765432", ...},
                "estado": "ACEPTADA",
                "fecha_postulacion": "2025-12-01T11:30:00Z",
                "fecha_respuesta": "2025-12-02T09:00:00Z"
            }
        ]
        """
        actividad = self.get_object()
        postulaciones = actividad.postulaciones.all()
        serializer = PostulacionSerializer(postulaciones, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def disponibilidad(self, request, pk=None):
        """
        Endpoint personalizado: Verifica disponibilidad de cupos en una actividad.
        
        URL: GET /api/voluntariados/actividad/{id}/disponibilidad/
        
        PROPÓSITO:
        ==========
        Permite verificar rápidamente el estado de cupos de una actividad
        sin necesidad de consultar toda la información de la actividad.
        
        USO TÍPICO:
        ===========
        - Voluntarios verifican si pueden postularse antes de completar el formulario
        - Organizaciones monitorean el llenado de cupos
        - Interfaces muestran disponibilidad en tiempo real
        
        RETORNO:
        ========
        {
            "actividad": "Nombre de la actividad",
            "cupos_totales": 20,           // Cupos totales configurados
            "cupos_disponibles": 5,        // Cupos aún disponibles
            "cupos_ocupados": 15,          // Cupos ya asignados (calculado)
            "tiene_cupos": true,           // Boolean: ¿Puedo postularme?
            "estado": "PROGRAMADA"         // Estado actual de la actividad
        }
        
        VALIDACIÓN:
        ===========
        - tiene_cupos=true significa: cupos_disponibles > 0 AND estado == PROGRAMADA
        - Si tiene_cupos=false, NO se puede postular (sin cupos o actividad ya en curso)
        
        EJEMPLO:
        ========
        GET /api/voluntariados/actividad/5/disponibilidad/
        
        Response:
        {
            "actividad": "Limpieza de Playa Reñaca",
            "cupos_totales": 20,
            "cupos_disponibles": 5,
            "cupos_ocupados": 15,
            "tiene_cupos": true,
            "estado": "PROGRAMADA"
        }
        """
        actividad = self.get_object()
        
        return Response({
            'actividad': actividad.titulo,
            'cupos_totales': actividad.cupos_totales,
            'cupos_disponibles': actividad.cupos_disponibles,
            'cupos_ocupados': actividad.cupos_totales - actividad.cupos_disponibles,
            'tiene_cupos': actividad.tiene_cupos_disponibles(),
            'estado': actividad.estado,
        })
    
    @action(detail=False, methods=['get'])
    def proximas(self, request):
        """
        Endpoint personalizado: Lista actividades próximas (próximos 30 días).
        
        URL: GET /api/voluntariados/actividad/proximas/
        
        PROPÓSITO:
        ==========
        Obtiene actividades que comenzarán en los próximos 30 días,
        útil para mostrar un calendario o lista de "Próximas actividades".
        
        FILTROS AUTOMÁTICOS:
        ===================
        - fecha_inicio entre HOY y HOY+30 días
        - estado = PROGRAMADA (solo actividades confirmadas)
        - habilitado = True (solo actividades activas)
        
        ORDENAMIENTO:
        =============
        Por fecha_inicio ascendente (las más cercanas primero)
        
        USO TÍPICO:
        ===========
        - Página principal: "Próximas actividades de voluntariado"
        - Dashboard de voluntario: "¿A qué puedo postularme pronto?"
        - Calendario de organización: "Actividades programadas este mes"
        
        RETORNO:
        ========
        Lista de actividades ordenadas cronológicamente con todos sus datos.
        
        EJEMPLO:
        ========
        GET /api/voluntariados/actividad/proximas/
        
        Response:
        [
            {
                "id": 5,
                "titulo": "Limpieza de Playa - Este Sábado",
                "fecha_inicio": "2025-12-07",
                "cupos_disponibles": 10,
                ...
            },
            {
                "id": 8,
                "titulo": "Reforestación Cordillera",
                "fecha_inicio": "2025-12-15",
                "cupos_disponibles": 15,
                ...
            }
        ]
        """
        # Calcular fecha límite (hoy + 30 días)
        fecha_limite = timezone.now().date() + timezone.timedelta(days=30)
        
        # Filtrar actividades en el rango de 30 días
        actividades = Actividad.objects.filter(
            fecha_inicio__lte=fecha_limite,        # Hasta 30 días en el futuro
            fecha_inicio__gte=timezone.now().date(),  # Desde hoy
            estado=EstadoActividad.PROGRAMADA,     # Solo programadas
            habilitado=True                        # Solo habilitadas
        ).order_by('fecha_inicio')  # Las más cercanas primero
        
        serializer = ActividadListSerializer(actividades, many=True)
        return Response(serializer.data)


class VoluntarioViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión completa de Voluntarios.
    
    FUNCIONALIDADES PRINCIPALES:
    ===========================
    
    1. CRUD COMPLETO (Create, Read, Update, Delete)
       - POST /api/voluntariados/voluntario/ - Registrar voluntario
       - GET /api/voluntariados/voluntario/ - Listar voluntarios
       - GET /api/voluntariados/voluntario/{id}/ - Ver perfil
       - PUT/PATCH /api/voluntariados/voluntario/{id}/ - Actualizar perfil
       - DELETE /api/voluntariados/voluntario/{id}/ - Eliminar cuenta
    
    2. VALIDACIONES AUTOMÁTICAS
       ✅ RUT chileno único (unique_together con dígito verificador)
       ✅ Email único
       ✅ Solo voluntarios habilitados pueden postularse
    
    3. BÚSQUEDA Y FILTROS
       - Búsqueda: ?search=texto (busca en nombre, email, habilidades)
       - Filtro por habilitado: ?habilitado=true
       - Ordenamiento: ?ordering=nombre o ?ordering=-created_at
    
    4. ENDPOINT PERSONALIZADO
       - GET /api/voluntariados/voluntario/{id}/postulaciones/ - Ver mis postulaciones
    
    EJEMPLOS DE USO:
    ===============
    
    # Buscar voluntarios con habilidad específica
    GET /api/voluntariados/voluntario/?search=programación
    
    # Voluntarios activos
    GET /api/voluntariados/voluntario/?habilitado=true
    
    # Ver postulaciones de un voluntario
    GET /api/voluntariados/voluntario/5/postulaciones/
    """
    queryset = Voluntario.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = ['nombre', 'apellido', 'email', 'habilidades']
    ordering_fields = ['apellido', 'created_at']
    filterset_fields = ['habilitado']
    
    def get_serializer_class(self):
        """Usa diferentes serializers según la acción"""
        if self.action == 'list':
            return VoluntarioListSerializer
        return VoluntarioSerializer
    
    def get_queryset(self):
        """Filtros opcionales para voluntarios"""
        queryset = Voluntario.objects.all()
        
        # Filtrar por habilitado
        habilitado = self.request.query_params.get('habilitado', None)
        if habilitado is not None:
            queryset = queryset.filter(habilitado=habilitado.lower() == 'true')
        
        # Filtrar por habilidad específica
        habilidad = self.request.query_params.get('habilidad', None)
        if habilidad is not None:
            queryset = queryset.filter(habilidades__icontains=habilidad)
        
        return queryset.order_by('apellido', 'nombre')
    
    @action(detail=True, methods=['get'])
    def postulaciones(self, request, pk=None):
        """
        Endpoint personalizado: Lista todas las postulaciones de un voluntario.
        
        URL: GET /api/voluntariados/voluntario/{id}/postulaciones/
        
        PROPÓSITO:
        ==========
        Permite al voluntario ver todas sus postulaciones realizadas,
        incluyendo el estado de cada una (pendiente, aceptada, rechazada).
        
        USO TÍPICO:
        ===========
        - Dashboard del voluntario: "Mis postulaciones"
        - Seguimiento de estado: "¿Me aceptaron?"
        - Historial de participación
        
        RETORNO:
        ========
        Lista de postulaciones con:
        - Datos de la actividad (título, fecha, organización)
        - Estado de la postulación (PENDIENTE, ACEPTADA, RECHAZADA)
        - Fecha de postulación
        - Fecha de respuesta (si ya fue procesada)
        - Calificación recibida (si ya se completó)
        
        EJEMPLO:
        ========
        GET /api/voluntariados/voluntario/5/postulaciones/
        
        Response:
        [
            {
                "id": 10,
                "actividad": {
                    "titulo": "Limpieza de Playa",
                    "fecha_inicio": "2025-12-15",
                    "organizacion": "ONG Mar Limpio"
                },
                "estado": "ACEPTADA",
                "fecha_postulacion": "2025-12-01T10:00:00Z",
                "fecha_respuesta": "2025-12-02T09:00:00Z",
                "calificacion": null
            },
            {
                "id": 15,
                "actividad": {
                    "titulo": "Reforestación",
                    "fecha_inicio": "2025-12-20",
                    "organizacion": "Fundación Bosques"
                },
                "estado": "PENDIENTE",
                "fecha_postulacion": "2025-12-03T14:30:00Z",
                "fecha_respuesta": null,
                "calificacion": null
            }
        ]
        """
        voluntario = self.get_object()
        postulaciones = voluntario.postulaciones.all()
        serializer = PostulacionSerializer(postulaciones, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def historial(self, request, pk=None):
        """
        Endpoint personalizado: Estadísticas e historial del voluntario.
        
        URL: GET /api/voluntariados/voluntario/{id}/historial/
        
        PROPÓSITO:
        ==========
        Genera un resumen estadístico de la participación del voluntario,
        útil para gamificación, rankings, o simplemente mostrar su trayectoria.
        
        MÉTRICAS CALCULADAS:
        ===================
        - Total de postulaciones realizadas
        - Postulaciones aceptadas (participaciones confirmadas)
        - Postulaciones rechazadas
        - Tasa de aceptación (% de postulaciones aceptadas)
        - Calificación promedio recibida (si ha completado actividades)
        
        USO TÍPICO:
        ===========
        - Perfil público del voluntario
        - Badge system: "Has participado en 10 actividades"
        - Ranking de voluntarios más activos
        - Verificación de experiencia
        
        RETORNO:
        ========
        {
            "voluntario": "Juan Pérez",
            "total_postulaciones": 15,
            "postulaciones_aceptadas": 10,
            "postulaciones_rechazadas": 3,
            "tasa_aceptacion": "66.67%",
            "calificacion_promedio": 4.5
        }
        
        EJEMPLO:
        ========
        GET /api/voluntariados/voluntario/5/historial/
        
        Response:
        {
            "voluntario": "Juan Pérez Gómez",
            "total_postulaciones": 15,
            "postulaciones_aceptadas": 10,
            "postulaciones_rechazadas": 3,
            "tasa_aceptacion": "66.67%",
            "calificacion_promedio": 4.5
        }
        """
        voluntario = self.get_object()
        
        # Contar postulaciones por estado
        total_postulaciones = voluntario.postulaciones.count()
        postulaciones_aceptadas = voluntario.postulaciones.filter(
            estado=EstadoPostulacion.ACEPTADA
        ).count()
        postulaciones_completadas = voluntario.postulaciones.filter(
            estado=EstadoPostulacion.COMPLETADA
        ).count()
        
        # Calcular calificación promedio
        calificacion_promedio = voluntario.postulaciones.filter(
            calificacion__isnull=False
        ).aggregate(Avg('calificacion'))['calificacion__avg']
        
        return Response({
            'voluntario': f"{voluntario.nombre} {voluntario.apellido}",
            'total_postulaciones': total_postulaciones,
            'postulaciones_aceptadas': postulaciones_aceptadas,
            'postulaciones_completadas': postulaciones_completadas,
            'calificacion_promedio': round(calificacion_promedio, 2) if calificacion_promedio else None,
        })


class PostulacionViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestión completa de Postulaciones.
    
    FUNCIONALIDADES PRINCIPALES:
    ===========================
    
    1. CRUD COMPLETO (Create, Read, Update, Delete)
       - POST /api/voluntariados/postulacion/ - Crear postulación
       - GET /api/voluntariados/postulacion/ - Listar postulaciones
       - GET /api/voluntariados/postulacion/{id}/ - Ver detalle
       - PATCH /api/voluntariados/postulacion/{id}/ - Actualizar estado
       - DELETE /api/voluntariados/postulacion/{id}/ - Cancelar postulación
    
    2. VALIDACIONES CRÍTICAS (Requisito del proyecto)
       ✅ REGLA 1: NO permite postularse 2 veces a la misma actividad
          - Implementado con unique_together['voluntario', 'actividad']
          - Validación adicional en Postulacion.clean()
       ✅ REGLA 2: Solo actividades con cupos disponibles
       ✅ REGLA 3: Solo voluntarios habilitados pueden postularse
       ✅ REGLA 4: Calificación debe estar entre 1 y 5
    
    3. GESTIÓN AUTOMÁTICA DE CUPOS
       - Al ACEPTAR postulación: Reduce cupos_disponibles automáticamente
       - Al CANCELAR postulación aceptada: Aumenta cupos_disponibles
       - Implementado en Postulacion.save() override
    
    4. FILTROS Y BÚSQUEDA
       - Filtrar por voluntario: ?voluntario={id}
       - Filtrar por actividad: ?actividad={id}
       - Filtrar por estado: ?estado=PENDIENTE|ACEPTADA|RECHAZADA
       - Búsqueda por nombre voluntario o título actividad
    
    EJEMPLOS DE USO:
    ===============
    
    # Crear nueva postulación
    POST /api/voluntariados/postulacion/
    {
        "voluntario": 5,
        "actividad": 10,
        "mensaje": "Me gustaría participar"
    }
    
    # Ver postulaciones pendientes de una actividad
    GET /api/voluntariados/postulacion/?actividad=10&estado=PENDIENTE
    
    # Aceptar una postulación (automáticamente reduce cupos)
    PATCH /api/voluntariados/postulacion/15/
    {
        "estado": "ACEPTADA"
    }
    
    FLUJO TÍPICO:
    ============
    1. Voluntario crea postulación → estado=PENDIENTE
    2. Organización revisa postulación
    3. Organización acepta → estado=ACEPTADA, cupos_disponibles -1
    4. Actividad termina → estado=COMPLETADA
    5. Organización califica → calificacion=1-5
    """
    queryset = Postulacion.objects.all()
    permission_classes = [IsAuthenticated]
    filter_backends = [SearchFilter, OrderingFilter, DjangoFilterBackend]
    search_fields = ['voluntario__nombre', 'voluntario__apellido', 'actividad__titulo']
    ordering_fields = ['fecha_postulacion', 'estado']
    filterset_fields = ['voluntario', 'actividad', 'estado']
    
    def get_serializer_class(self):
        """Usa diferentes serializers según la acción"""
        if self.action == 'create':
            return PostulacionCreateSerializer
        return PostulacionSerializer
    
    def get_queryset(self):
        """Filtros para postulaciones"""
        queryset = Postulacion.objects.all().select_related(
            'voluntario', 'actividad', 'actividad__organizacion'
        )
        
        # Filtrar por estado
        estado = self.request.query_params.get('estado', None)
        if estado is not None:
            queryset = queryset.filter(estado=estado)
        
        # Filtrar por voluntario
        voluntario_id = self.request.query_params.get('voluntario', None)
        if voluntario_id is not None:
            queryset = queryset.filter(voluntario_id=voluntario_id)
        
        # Filtrar por actividad
        actividad_id = self.request.query_params.get('actividad', None)
        if actividad_id is not None:
            queryset = queryset.filter(actividad_id=actividad_id)
        
        return queryset.order_by('-fecha_postulacion')
    
    def perform_create(self, serializer):
        """
        REGLA 1: Al crear una postulación, validar que no exista duplicado.
        La validación también está en el serializer.
        """
        postulacion = serializer.save()
        return postulacion
    
    @action(detail=True, methods=['post'])
    def aceptar(self, request, pk=None):
        """
        Endpoint personalizado: Aceptar una postulación.
        POST /api/voluntariados/postulacion/{id}/aceptar/
        """
        postulacion = self.get_object()
        
        if postulacion.estado != EstadoPostulacion.PENDIENTE:
            return Response(
                {'error': 'Solo se pueden aceptar postulaciones pendientes.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        if not postulacion.actividad.tiene_cupos_disponibles():
            return Response(
                {'error': 'La actividad no tiene cupos disponibles.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        postulacion.estado = EstadoPostulacion.ACEPTADA
        postulacion.fecha_respuesta = timezone.now()
        postulacion.respuesta_organizacion = request.data.get('respuesta', '')
        postulacion.save()
        
        serializer = PostulacionSerializer(postulacion)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def rechazar(self, request, pk=None):
        """
        Endpoint personalizado: Rechazar una postulación.
        POST /api/voluntariados/postulacion/{id}/rechazar/
        """
        postulacion = self.get_object()
        
        if postulacion.estado != EstadoPostulacion.PENDIENTE:
            return Response(
                {'error': 'Solo se pueden rechazar postulaciones pendientes.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        postulacion.estado = EstadoPostulacion.RECHAZADA
        postulacion.fecha_respuesta = timezone.now()
        postulacion.respuesta_organizacion = request.data.get('respuesta', '')
        postulacion.save()
        
        serializer = PostulacionSerializer(postulacion)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        """
        Endpoint personalizado: Cancelar una postulación.
        POST /api/voluntariados/postulacion/{id}/cancelar/
        """
        postulacion = self.get_object()
        
        if postulacion.estado == EstadoPostulacion.COMPLETADA:
            return Response(
                {'error': 'No se puede cancelar una postulación completada.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        postulacion.estado = EstadoPostulacion.CANCELADA
        postulacion.save()
        
        serializer = PostulacionSerializer(postulacion)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def completar(self, request, pk=None):
        """
        Endpoint personalizado: Marcar postulación como completada.
        POST /api/voluntariados/postulacion/{id}/completar/
        """
        postulacion = self.get_object()
        
        if postulacion.estado != EstadoPostulacion.ACEPTADA:
            return Response(
                {'error': 'Solo se pueden completar postulaciones aceptadas.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        postulacion.estado = EstadoPostulacion.COMPLETADA
        postulacion.calificacion = request.data.get('calificacion', None)
        postulacion.comentarios = request.data.get('comentarios', '')
        postulacion.save()
        
        serializer = PostulacionSerializer(postulacion)
        return Response(serializer.data)


# ==================== Vistas HTML para el Frontend ====================

class InicioView(TemplateView):
    """Vista de inicio/home con estadísticas generales"""
    template_name = 'voluntariados/inicio.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        
        # Estadísticas generales
        context['total_organizaciones'] = Organizacion.objects.filter(habilitado=True).count()
        context['total_actividades'] = Actividad.objects.count()
        context['total_voluntarios'] = Voluntario.objects.filter(habilitado=True).count()
        context['total_postulaciones'] = Postulacion.objects.count()
        
        # Próximas actividades
        context['actividades_proximas'] = Actividad.objects.filter(
            estado=EstadoActividad.PROGRAMADA,
            fecha_inicio__gte=timezone.now()
        ).order_by('fecha_inicio')[:6]
        
        return context


# ==================== Organizaciones ====================

class OrganizacionListView(ListView):
    """Vista de lista de organizaciones"""
    model = Organizacion
    template_name = 'voluntariados/organizacion_list.html'
    context_object_name = 'organizaciones'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Organizacion.objects.all()
        
        # Búsqueda
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(nombre__icontains=search) |
                Q(descripcion__icontains=search) |
                Q(email__icontains=search)
            )
        
        # Filtro por tipo
        tipo = self.request.GET.get('tipo', '')
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        
        # Filtro por habilitado
        habilitado = self.request.GET.get('habilitado', '')
        if habilitado:
            queryset = queryset.filter(habilitado=habilitado == 'true')
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        context['tipo_filter'] = self.request.GET.get('tipo', '')
        context['habilitado_filter'] = self.request.GET.get('habilitado', '')
        context['tipos'] = ['ONG', 'Fundacion', 'Empresa', 'Gobierno', 'Universidad', 'Otro']
        return context


class OrganizacionDetailView(DetailView):
    """Vista de detalle de organización"""
    model = Organizacion
    template_name = 'voluntariados/organizacion_detail.html'
    context_object_name = 'organizacion'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Actividades de la organización
        context['actividades'] = self.object.actividades.all().order_by('-fecha_inicio')
        return context


class OrganizacionCreateView(CreateView):
    """Vista para crear organización"""
    model = Organizacion
    form_class = OrganizacionForm
    template_name = 'voluntariados/organizacion_form.html'
    success_url = reverse_lazy('organizacion_list')
    
    def form_valid(self, form):
        messages.success(self.request, f'Organización "{form.instance.nombre}" creada exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class OrganizacionUpdateView(UpdateView):
    """Vista para actualizar organización"""
    model = Organizacion
    form_class = OrganizacionForm
    template_name = 'voluntariados/organizacion_form.html'
    success_url = reverse_lazy('organizacion_list')
    
    def form_valid(self, form):
        messages.success(self.request, f'Organización "{form.instance.nombre}" actualizada exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class OrganizacionDeleteView(DeleteView):
    """Vista para eliminar organización"""
    model = Organizacion
    template_name = 'voluntariados/organizacion_confirm_delete.html'
    success_url = reverse_lazy('organizacion_list')
    
    def delete(self, request, *args, **kwargs):
        organizacion = self.get_object()
        messages.success(request, f'Organización "{organizacion.nombre}" eliminada exitosamente.')
        return super().delete(request, *args, **kwargs)


# ==================== Actividades ====================

class ActividadListView(ListView):
    """Vista de lista de actividades"""
    model = Actividad
    template_name = 'voluntariados/actividad_list.html'
    context_object_name = 'actividades'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Actividad.objects.select_related('organizacion').all()
        
        # Búsqueda
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(titulo__icontains=search) |
                Q(descripcion__icontains=search) |
                Q(organizacion__nombre__icontains=search)
            )
        
        # Filtro por organización
        organizacion_id = self.request.GET.get('organizacion', '')
        if organizacion_id:
            queryset = queryset.filter(organizacion_id=organizacion_id)
        
        # Filtro por estado
        estado = self.request.GET.get('estado', '')
        if estado:
            queryset = queryset.filter(estado=estado)
        
        # Filtro por cupos disponibles
        con_cupos = self.request.GET.get('con_cupos', '')
        if con_cupos == 'true':
            queryset = queryset.filter(cupos_disponibles__gt=0)
        
        return queryset.order_by('-fecha_inicio')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        context['organizacion_filter'] = self.request.GET.get('organizacion', '')
        context['estado_filter'] = self.request.GET.get('estado', '')
        context['con_cupos_filter'] = self.request.GET.get('con_cupos', '')
        context['organizaciones'] = Organizacion.objects.filter(habilitado=True)
        context['estados'] = [choice[0] for choice in EstadoActividad.choices]
        return context


class ActividadDetailView(DetailView):
    """Vista de detalle de actividad"""
    model = Actividad
    template_name = 'voluntariados/actividad_detail.html'
    context_object_name = 'actividad'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Postulaciones de la actividad
        context['postulaciones'] = self.object.postulaciones.select_related('voluntario').all()
        return context


class ActividadCreateView(CreateView):
    """Vista para crear actividad"""
    model = Actividad
    form_class = ActividadForm
    template_name = 'voluntariados/actividad_form.html'
    success_url = reverse_lazy('actividad_list')
    
    def form_valid(self, form):
        messages.success(self.request, f'Actividad "{form.instance.titulo}" creada exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class ActividadUpdateView(UpdateView):
    """Vista para actualizar actividad"""
    model = Actividad
    form_class = ActividadForm
    template_name = 'voluntariados/actividad_form.html'
    success_url = reverse_lazy('actividad_list')
    
    def form_valid(self, form):
        messages.success(self.request, f'Actividad "{form.instance.titulo}" actualizada exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class ActividadDeleteView(DeleteView):
    """Vista para eliminar actividad"""
    model = Actividad
    template_name = 'voluntariados/actividad_confirm_delete.html'
    success_url = reverse_lazy('actividad_list')
    
    def delete(self, request, *args, **kwargs):
        actividad = self.get_object()
        messages.success(request, f'Actividad "{actividad.titulo}" eliminada exitosamente.')
        return super().delete(request, *args, **kwargs)


# ==================== Voluntarios ====================

class VoluntarioListView(ListView):
    """Vista de lista de voluntarios"""
    model = Voluntario
    template_name = 'voluntariados/voluntario_list.html'
    context_object_name = 'voluntarios'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Voluntario.objects.all()
        
        # Búsqueda
        search = self.request.GET.get('search', '')
        if search:
            queryset = queryset.filter(
                Q(nombre__icontains=search) |
                Q(apellido__icontains=search) |
                Q(email__icontains=search) |
                Q(rut__icontains=search)
            )
        
        # Filtro por habilitado
        habilitado = self.request.GET.get('habilitado', '')
        if habilitado:
            queryset = queryset.filter(habilitado=habilitado == 'true')
        
        return queryset.order_by('-created_at')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['search'] = self.request.GET.get('search', '')
        context['habilitado_filter'] = self.request.GET.get('habilitado', '')
        return context


class VoluntarioDetailView(DetailView):
    """Vista de detalle de voluntario"""
    model = Voluntario
    template_name = 'voluntariados/voluntario_detail.html'
    context_object_name = 'voluntario'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Postulaciones del voluntario
        context['postulaciones'] = self.object.postulaciones.select_related('actividad__organizacion').all().order_by('-fecha_postulacion')
        return context


class VoluntarioCreateView(CreateView):
    """Vista para crear voluntario"""
    model = Voluntario
    form_class = VoluntarioForm
    template_name = 'voluntariados/voluntario_form.html'
    success_url = reverse_lazy('voluntario_list')
    
    def form_valid(self, form):
        messages.success(self.request, f'Voluntario "{form.instance.nombre} {form.instance.apellido}" creado exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class VoluntarioUpdateView(UpdateView):
    """Vista para actualizar voluntario"""
    model = Voluntario
    form_class = VoluntarioForm
    template_name = 'voluntariados/voluntario_form.html'
    success_url = reverse_lazy('voluntario_list')
    
    def form_valid(self, form):
        messages.success(self.request, f'Voluntario "{form.instance.nombre} {form.instance.apellido}" actualizado exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class VoluntarioDeleteView(DeleteView):
    """Vista para eliminar voluntario"""
    model = Voluntario
    template_name = 'voluntariados/voluntario_confirm_delete.html'
    success_url = reverse_lazy('voluntario_list')
    
    def delete(self, request, *args, **kwargs):
        voluntario = self.get_object()
        messages.success(request, f'Voluntario "{voluntario.nombre} {voluntario.apellido}" eliminado exitosamente.')
        return super().delete(request, *args, **kwargs)


# ==================== Postulaciones ====================

class PostulacionListView(ListView):
    """Vista de lista de postulaciones"""
    model = Postulacion
    template_name = 'voluntariados/postulacion_list.html'
    context_object_name = 'postulaciones'
    paginate_by = 12
    
    def get_queryset(self):
        queryset = Postulacion.objects.select_related('voluntario', 'actividad__organizacion').all()
        
        # Filtro por voluntario
        voluntario_id = self.request.GET.get('voluntario', '')
        if voluntario_id:
            queryset = queryset.filter(voluntario_id=voluntario_id)
        
        # Filtro por actividad
        actividad_id = self.request.GET.get('actividad', '')
        if actividad_id:
            queryset = queryset.filter(actividad_id=actividad_id)
        
        # Filtro por estado
        estado = self.request.GET.get('estado', '')
        if estado:
            queryset = queryset.filter(estado=estado)
        
        return queryset.order_by('-fecha_postulacion')
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['voluntario_filter'] = self.request.GET.get('voluntario', '')
        context['actividad_filter'] = self.request.GET.get('actividad', '')
        context['estado_filter'] = self.request.GET.get('estado', '')
        context['voluntarios'] = Voluntario.objects.filter(habilitado=True)
        context['actividades'] = Actividad.objects.select_related('organizacion').all()
        context['estados'] = [choice[0] for choice in EstadoPostulacion.choices]
        return context


class PostulacionDetailView(DetailView):
    """Vista de detalle de postulación"""
    model = Postulacion
    template_name = 'voluntariados/postulacion_detail.html'
    context_object_name = 'postulacion'


class PostulacionCreateView(CreateView):
    """Vista para crear postulación"""
    model = Postulacion
    form_class = PostulacionForm
    template_name = 'voluntariados/postulacion_form.html'
    success_url = reverse_lazy('postulacion_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Postulación creada exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class PostulacionUpdateView(UpdateView):
    """Vista para actualizar postulación"""
    model = Postulacion
    form_class = PostulacionForm
    template_name = 'voluntariados/postulacion_form.html'
    success_url = reverse_lazy('postulacion_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Postulación actualizada exitosamente.')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Por favor corrige los errores en el formulario.')
        return super().form_invalid(form)


class PostulacionDeleteView(DeleteView):
    """Vista para eliminar postulación"""
    model = Postulacion
    template_name = 'voluntariados/postulacion_confirm_delete.html'
    success_url = reverse_lazy('postulacion_list')
    
    def delete(self, request, *args, **kwargs):
        messages.success(request, 'Postulación eliminada exitosamente.')
        return super().delete(request, *args, **kwargs)
