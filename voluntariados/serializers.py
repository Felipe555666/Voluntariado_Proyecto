from rest_framework import serializers
from .models import Organizacion, Actividad, Voluntario, Postulacion
from django.utils import timezone


class OrganizacionSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Organizacion"""
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    total_actividades = serializers.SerializerMethodField()
    
    class Meta:
        model = Organizacion
        fields = '__all__'
    
    def get_total_actividades(self, obj):
        """Devuelve el total de actividades de la organización"""
        return obj.actividades.count()


class ActividadSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Actividad"""
    organizacion_nombre = serializers.CharField(source='organizacion.nombre', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    total_postulaciones = serializers.SerializerMethodField()
    postulaciones_aceptadas = serializers.SerializerMethodField()
    
    class Meta:
        model = Actividad
        fields = '__all__'
    
    def get_total_postulaciones(self, obj):
        """Devuelve el total de postulaciones para esta actividad"""
        return obj.postulaciones.count()
    
    def get_postulaciones_aceptadas(self, obj):
        """Devuelve el total de postulaciones aceptadas"""
        return obj.postulaciones.filter(estado='aceptada').count()
    
    def validate(self, data):
        """Validaciones personalizadas"""
        # Validar que la fecha de fin sea posterior a la fecha de inicio
        if data.get('fecha_fin') and data.get('fecha_inicio'):
            if data['fecha_fin'] < data['fecha_inicio']:
                raise serializers.ValidationError({
                    'fecha_fin': 'La fecha de fin debe ser posterior a la fecha de inicio.'
                })
        
        # Validar que cupos disponibles no sean mayores a cupos totales
        if data.get('cupos_disponibles') and data.get('cupos_totales'):
            if data['cupos_disponibles'] > data['cupos_totales']:
                raise serializers.ValidationError({
                    'cupos_disponibles': 'Los cupos disponibles no pueden ser mayores a los cupos totales.'
                })
        
        return data


class VoluntarioSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Voluntario"""
    total_postulaciones = serializers.SerializerMethodField()
    postulaciones_aceptadas = serializers.SerializerMethodField()
    edad = serializers.SerializerMethodField()
    
    class Meta:
        model = Voluntario
        fields = '__all__'
    
    def get_total_postulaciones(self, obj):
        """Devuelve el total de postulaciones del voluntario"""
        return obj.postulaciones.count()
    
    def get_postulaciones_aceptadas(self, obj):
        """Devuelve el total de postulaciones aceptadas"""
        return obj.postulaciones.filter(estado='aceptada').count()
    
    def get_edad(self, obj):
        """Calcula la edad del voluntario"""
        if obj.fecha_nacimiento:
            edad = (timezone.now().date() - obj.fecha_nacimiento).days / 365
            return int(edad)
        return None
    
    def validate(self, data):
        """Validaciones personalizadas"""
        # Validar edad mínima
        if data.get('fecha_nacimiento'):
            edad = (timezone.now().date() - data['fecha_nacimiento']).days / 365
            if edad < 16:
                raise serializers.ValidationError({
                    'fecha_nacimiento': 'El voluntario debe tener al menos 16 años.'
                })
        
        return data


class PostulacionSerializer(serializers.ModelSerializer):
    """Serializer para el modelo Postulacion"""
    voluntario_nombre = serializers.CharField(
        source='voluntario.nombre', 
        read_only=True
    )
    voluntario_apellido = serializers.CharField(
        source='voluntario.apellido', 
        read_only=True
    )
    actividad_titulo = serializers.CharField(
        source='actividad.titulo', 
        read_only=True
    )
    organizacion_nombre = serializers.CharField(
        source='actividad.organizacion.nombre', 
        read_only=True
    )
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    
    class Meta:
        model = Postulacion
        fields = '__all__'
        read_only_fields = ['fecha_postulacion', 'fecha_respuesta']
    
    def validate(self, data):
        """Validaciones personalizadas"""
        # REGLA 1: Validar que no exista postulación duplicada
        if self.instance is None:  # Solo para creación
            postulacion_existente = Postulacion.objects.filter(
                voluntario=data.get('voluntario'),
                actividad=data.get('actividad')
            ).exists()
            
            if postulacion_existente:
                raise serializers.ValidationError({
                    'actividad': 'Este voluntario ya tiene una postulación para esta actividad.'
                })
        
        # Validar que la actividad tenga cupos disponibles
        actividad = data.get('actividad')
        if self.instance is None and actividad:
            if not actividad.tiene_cupos_disponibles():
                raise serializers.ValidationError({
                    'actividad': 'Esta actividad no tiene cupos disponibles.'
                })
        
        # Validar que el voluntario esté habilitado
        voluntario = data.get('voluntario')
        if voluntario and not voluntario.habilitado:
            raise serializers.ValidationError({
                'voluntario': 'Este voluntario no está habilitado para postular.'
            })
        
        # Validar calificación
        if data.get('calificacion') is not None:
            if data['calificacion'] < 1 or data['calificacion'] > 5:
                raise serializers.ValidationError({
                    'calificacion': 'La calificación debe estar entre 1 y 5.'
                })
        
        return data


# Serializers adicionales para operaciones específicas
class ActividadListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listar actividades"""
    organizacion_nombre = serializers.CharField(source='organizacion.nombre', read_only=True)
    cupos_ocupados = serializers.SerializerMethodField()
    
    class Meta:
        model = Actividad
        fields = [
            'id', 'titulo', 'organizacion_nombre', 'fecha_inicio', 
            'fecha_fin', 'ubicacion', 'cupos_totales', 'cupos_disponibles',
            'cupos_ocupados', 'estado', 'habilitado'
        ]
    
    def get_cupos_ocupados(self, obj):
        """Calcula los cupos ocupados"""
        return obj.cupos_totales - obj.cupos_disponibles


class VoluntarioListSerializer(serializers.ModelSerializer):
    """Serializer simplificado para listar voluntarios"""
    class Meta:
        model = Voluntario
        fields = [
            'id', 'rut', 'digito_verificador', 'nombre', 'apellido',
            'email', 'telefono', 'habilidades', 'habilitado'
        ]


class PostulacionCreateSerializer(serializers.ModelSerializer):
    """Serializer para crear postulaciones"""
    class Meta:
        model = Postulacion
        fields = ['voluntario', 'actividad', 'mensaje']
    
    def validate(self, data):
        """Validaciones para creación de postulación"""
        # REGLA 1: Validar que no exista postulación duplicada
        postulacion_existente = Postulacion.objects.filter(
            voluntario=data.get('voluntario'),
            actividad=data.get('actividad')
        ).exists()
        
        if postulacion_existente:
            raise serializers.ValidationError(
                'Este voluntario ya tiene una postulación para esta actividad.'
            )
        
        # Validar que la actividad tenga cupos disponibles
        actividad = data.get('actividad')
        if not actividad.tiene_cupos_disponibles():
            raise serializers.ValidationError(
                'Esta actividad no tiene cupos disponibles.'
            )
        
        # Validar que el voluntario esté habilitado
        voluntario = data.get('voluntario')
        if not voluntario.habilitado:
            raise serializers.ValidationError(
                'Este voluntario no está habilitado para postular.'
            )
        
        return data


class EstadisticasOrganizacionSerializer(serializers.Serializer):
    """Serializer para estadísticas de organizaciones"""
    total_organizaciones = serializers.IntegerField()
    organizaciones_activas = serializers.IntegerField()
    total_actividades_publicadas = serializers.IntegerField()
    promedio_actividades_por_organizacion = serializers.FloatField()


class EstadisticasActividadSerializer(serializers.Serializer):
    """Serializer para estadísticas de actividades"""
    total_actividades = serializers.IntegerField()
    actividades_programadas = serializers.IntegerField()
    actividades_completadas = serializers.IntegerField()
    actividades_canceladas = serializers.IntegerField()
    total_cupos_disponibles = serializers.IntegerField()
    tasa_ocupacion = serializers.FloatField()
