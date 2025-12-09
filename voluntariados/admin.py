from django.contrib import admin
from .models import Organizacion, Actividad, Voluntario, Postulacion


@admin.register(Organizacion)
class OrganizacionAdmin(admin.ModelAdmin):
    """Administrador para el modelo Organizacion"""
    list_display = ['nombre', 'tipo', 'email', 'telefono', 'habilitado', 'created_at']
    list_filter = ['tipo', 'habilitado', 'created_at']
    search_fields = ['nombre', 'email', 'descripcion']
    ordering = ['nombre']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'tipo', 'descripcion')
        }),
        ('Contacto', {
            'fields': ('email', 'telefono', 'direccion', 'sitio_web')
        }),
        ('Estado', {
            'fields': ('habilitado',)
        }),
    )


@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    """Administrador para el modelo Actividad"""
    list_display = [
        'titulo', 'organizacion', 'fecha_inicio', 'fecha_fin',
        'cupos_totales', 'cupos_disponibles', 'estado', 'habilitado'
    ]
    list_filter = ['estado', 'habilitado', 'fecha_inicio', 'organizacion']
    search_fields = ['titulo', 'descripcion', 'ubicacion', 'organizacion__nombre']
    ordering = ['-fecha_inicio']
    date_hierarchy = 'fecha_inicio'
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('organizacion', 'titulo', 'descripcion')
        }),
        ('Fechas y Horarios', {
            'fields': ('fecha_inicio', 'fecha_fin', 'hora_inicio', 'hora_fin')
        }),
        ('Ubicación', {
            'fields': ('ubicacion',)
        }),
        ('Cupos', {
            'fields': ('cupos_totales', 'cupos_disponibles')
        }),
        ('Requisitos', {
            'fields': ('habilidades_requeridas', 'requisitos', 'beneficios')
        }),
        ('Estado', {
            'fields': ('estado', 'habilitado')
        }),
    )
    
    readonly_fields = ['cupos_disponibles']


@admin.register(Voluntario)
class VoluntarioAdmin(admin.ModelAdmin):
    """Administrador para el modelo Voluntario"""
    list_display = [
        'get_nombre_completo', 'get_rut_completo', 'email',
        'telefono', 'fecha_nacimiento', 'habilitado'
    ]
    list_filter = ['habilitado', 'created_at']
    search_fields = ['nombre', 'apellido', 'email', 'rut']
    ordering = ['apellido', 'nombre']
    
    fieldsets = (
        ('Identificación', {
            'fields': ('rut', 'digito_verificador')
        }),
        ('Información Personal', {
            'fields': ('nombre', 'apellido', 'fecha_nacimiento')
        }),
        ('Contacto', {
            'fields': ('email', 'telefono', 'direccion')
        }),
        ('Habilidades y Experiencia', {
            'fields': ('habilidades', 'experiencia', 'disponibilidad')
        }),
        ('Usuario Django', {
            'fields': ('user',)
        }),
        ('Estado', {
            'fields': ('habilitado',)
        }),
    )
    
    def get_nombre_completo(self, obj):
        return f"{obj.nombre} {obj.apellido}"
    get_nombre_completo.short_description = 'Nombre Completo'
    
    def get_rut_completo(self, obj):
        return f"{obj.rut}-{obj.digito_verificador}"
    get_rut_completo.short_description = 'RUT'


@admin.register(Postulacion)
class PostulacionAdmin(admin.ModelAdmin):
    """Administrador para el modelo Postulacion"""
    list_display = [
        'id', 'voluntario', 'actividad', 'fecha_postulacion',
        'estado', 'calificacion'
    ]
    list_filter = ['estado', 'fecha_postulacion', 'calificacion']
    search_fields = [
        'voluntario__nombre', 'voluntario__apellido',
        'actividad__titulo', 'mensaje'
    ]
    ordering = ['-fecha_postulacion']
    date_hierarchy = 'fecha_postulacion'
    
    fieldsets = (
        ('Postulación', {
            'fields': ('voluntario', 'actividad', 'mensaje')
        }),
        ('Estado', {
            'fields': ('estado', 'respuesta_organizacion', 'fecha_respuesta')
        }),
        ('Evaluación', {
            'fields': ('calificacion', 'comentarios')
        }),
    )
    
    readonly_fields = ['fecha_postulacion', 'fecha_respuesta']
