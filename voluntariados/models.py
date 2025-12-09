from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.contrib.auth.models import User
import re

# Validaciones personalizadas siguiendo el estilo del proyecto base
def validar_email_organizacion(email):
    """Validador para emails de organizaciones"""
    if not email:
        raise ValidationError('El email es obligatorio.')
    
    patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(patron, email):
        raise ValidationError('Formato de email inválido.')

def validar_telefono_organizacion(telefono):
    """Validador para números de teléfono de organizaciones"""
    if not telefono:
        return  # Campo opcional
    
    # Patrón para teléfonos chilenos: +56 9 1234 5678 o 912345678
    patron = r'^(\+56\s?)?[9][0-9]{8}$|^[0-9]{9}$'
    if not re.match(patron, telefono.replace(' ', '')):
        raise ValidationError('Formato de teléfono inválido. Use: +56 9 1234 5678 o 912345678')

def validar_cupos_positivos(cupos):
    """Validador para número de cupos"""
    if cupos <= 0:
        raise ValidationError('El número de cupos debe ser mayor a 0.')
    
    if cupos > 1000:
        raise ValidationError('El número de cupos no puede superar los 1,000.')

def validar_fecha_actividad(fecha):
    """Validador para fechas de actividades"""
    if fecha < timezone.now().date():
        raise ValidationError('La fecha de la actividad debe ser posterior o igual a hoy.')

def validar_rut_chileno(rut):
    """Validador para RUT chileno"""
    if not isinstance(rut, int) or rut <= 0:
        raise ValidationError('El RUT debe ser un número entero positivo.')
    
    rut_str = str(rut)
    if len(rut_str) < 7 or len(rut_str) > 8:
        raise ValidationError('El RUT debe tener entre 7 y 8 dígitos.')

def validar_digito_verificador(dv):
    """Validador para dígito verificador del RUT"""
    if not dv or len(dv) != 1:
        raise ValidationError('El dígito verificador debe tener exactamente 1 carácter.')
    
    if not (dv.isdigit() or dv.upper() == 'K'):
        raise ValidationError('El dígito verificador debe ser un número del 0-9 o K.')


# Choices para diferentes campos siguiendo estilo del proyecto base
class TipoOrganizacion(models.TextChoices):
    ONG = 'ong', 'ONG'
    FUNDACION = 'fundacion', 'Fundación'
    GOBIERNO = 'gobierno', 'Gobierno'
    EMPRESA = 'empresa', 'Empresa'
    COMUNIDAD = 'comunidad', 'Comunidad'
    OTRO = 'otro', 'Otro'


class EstadoActividad(models.TextChoices):
    PROGRAMADA = 'programada', 'Programada'
    EN_CURSO = 'en_curso', 'En Curso'
    COMPLETADA = 'completada', 'Completada'
    CANCELADA = 'cancelada', 'Cancelada'
    SUSPENDIDA = 'suspendida', 'Suspendida'


class EstadoPostulacion(models.TextChoices):
    PENDIENTE = 'pendiente', 'Pendiente'
    ACEPTADA = 'aceptada', 'Aceptada'
    RECHAZADA = 'rechazada', 'Rechazada'
    CANCELADA = 'cancelada', 'Cancelada'
    COMPLETADA = 'completada', 'Completada'


class TipoHabilidad(models.TextChoices):
    EDUCACION = 'educacion', 'Educación'
    SALUD = 'salud', 'Salud'
    TECNOLOGIA = 'tecnologia', 'Tecnología'
    CONSTRUCCION = 'construccion', 'Construcción'
    ARTE = 'arte', 'Arte y Cultura'
    DEPORTE = 'deporte', 'Deporte'
    ADMINISTRACION = 'administracion', 'Administración'
    COMUNICACION = 'comunicacion', 'Comunicación'
    COCINA = 'cocina', 'Cocina'
    IDIOMAS = 'idiomas', 'Idiomas'
    OTRO = 'otro', 'Otro'


# Modelos principales
class Organizacion(models.Model):
    """
    Modelo para organizaciones que publican actividades de voluntariado.
    Siguiendo el estilo del proyecto base con validaciones personalizadas.
    """
    nombre = models.CharField(max_length=255, null=False, help_text="Nombre de la organización")
    tipo = models.CharField(
        max_length=10,
        choices=TipoOrganizacion.choices,
        default=TipoOrganizacion.ONG,
        help_text="Tipo de organización"
    )
    descripcion = models.TextField(null=True, blank=True, help_text="Descripción de la organización")
    email = models.EmailField(
        null=False,
        validators=[validar_email_organizacion],
        help_text="Email de contacto de la organización"
    )
    telefono = models.CharField(
        max_length=15,
        null=True,
        blank=True,
        validators=[validar_telefono_organizacion],
        help_text="Formato: +56 9 1234 5678 o 912345678"
    )
    direccion = models.CharField(max_length=255, null=True, blank=True)
    sitio_web = models.URLField(null=True, blank=True)
    habilitado = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'organizaciones'
        verbose_name = 'Organización'
        verbose_name_plural = 'Organizaciones'
        ordering = ['nombre']

    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"

    def clean(self):
        """Validaciones de lógica de negocio"""
        super().clean()
        
        # Validar que el nombre no esté vacío
        if not self.nombre or not self.nombre.strip():
            raise ValidationError({
                'nombre': 'El nombre de la organización es obligatorio.'
            })


class Actividad(models.Model):
    """
    Modelo para actividades de voluntariado publicadas por organizaciones.
    Incluye cupos y fechas, siguiendo validaciones del proyecto base.
    """
    organizacion = models.ForeignKey(
        Organizacion,
        on_delete=models.CASCADE,
        null=False,
        related_name='actividades',
        help_text="Organización que publica la actividad"
    )
    titulo = models.CharField(max_length=255, null=False, help_text="Título de la actividad")
    descripcion = models.TextField(null=True, blank=True, help_text="Descripción detallada")
    fecha_inicio = models.DateField(
        null=False,
        validators=[validar_fecha_actividad],
        help_text="Fecha de inicio de la actividad"
    )
    fecha_fin = models.DateField(
        null=True,
        blank=True,
        help_text="Fecha de finalización (opcional)"
    )
    hora_inicio = models.TimeField(null=True, blank=True, help_text="Hora de inicio")
    hora_fin = models.TimeField(null=True, blank=True, help_text="Hora de finalización")
    ubicacion = models.CharField(max_length=255, null=True, blank=True)
    cupos_totales = models.IntegerField(
        validators=[validar_cupos_positivos],
        help_text="Número total de cupos (1-1,000)"
    )
    cupos_disponibles = models.IntegerField(
        help_text="Cupos actualmente disponibles"
    )
    estado = models.CharField(
        max_length=12,
        choices=EstadoActividad.choices,
        default=EstadoActividad.PROGRAMADA,
        help_text="Estado actual de la actividad"
    )
    habilidades_requeridas = models.TextField(
        null=True,
        blank=True,
        help_text="Habilidades requeridas o deseadas (separadas por coma)"
    )
    requisitos = models.TextField(null=True, blank=True)
    beneficios = models.TextField(null=True, blank=True)
    habilitado = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'actividades'
        verbose_name = 'Actividad'
        verbose_name_plural = 'Actividades'
        ordering = ['-fecha_inicio']

    def __str__(self):
        return f"{self.titulo} - {self.organizacion.nombre}"

    def clean(self):
        """Validaciones de lógica de negocio"""
        super().clean()
        
        # Inicializar cupos_disponibles si es None (nueva actividad)
        if self.cupos_disponibles is None and self.cupos_totales is not None:
            self.cupos_disponibles = self.cupos_totales
        
        # Validar que la fecha de fin sea posterior a la fecha de inicio
        if self.fecha_fin and self.fecha_fin < self.fecha_inicio:
            raise ValidationError({
                'fecha_fin': 'La fecha de fin debe ser posterior a la fecha de inicio.'
            })
        
        # Validar que cupos disponibles no sean mayores a cupos totales
        if self.cupos_disponibles is not None and self.cupos_totales is not None:
            if self.cupos_disponibles > self.cupos_totales:
                raise ValidationError({
                    'cupos_disponibles': 'Los cupos disponibles no pueden ser mayores a los cupos totales.'
                })
            
            # Validar que cupos disponibles no sean negativos
            if self.cupos_disponibles < 0:
                raise ValidationError({
                    'cupos_disponibles': 'Los cupos disponibles no pueden ser negativos.'
                })

    def tiene_cupos_disponibles(self):
        """
        Verifica si la actividad tiene cupos disponibles.
        
        Esta función es crítica para:
        - Validar postulaciones antes de crearlas
        - Mostrar en la interfaz si una actividad acepta postulaciones
        - Filtrar actividades con cupos en la API (?con_cupos=true)
        
        Returns:
            bool: True si hay cupos disponibles Y la actividad está programada
        
        Ejemplo:
            >>> actividad = Actividad.objects.get(pk=1)
            >>> if actividad.tiene_cupos_disponibles():
            ...     # Permitir postulación
        """
        return self.cupos_disponibles > 0 and self.estado == EstadoActividad.PROGRAMADA

    def reducir_cupos(self):
        """
        Reduce un cupo disponible cuando se acepta una postulación.
        
        Este método se llama automáticamente desde Postulacion.save() cuando:
        - Una postulación cambia de estado PENDIENTE a ACEPTADA
        
        Flujo:
        1. Verifica que haya cupos disponibles (> 0)
        2. Reduce cupos_disponibles en 1
        3. Guarda la actividad en la base de datos
        
        Prevención:
        - Solo reduce si cupos_disponibles > 0 para evitar valores negativos
        - La validación en Postulacion.clean() previene postulaciones sin cupos
        
        Ejemplo de uso automático:
            >>> postulacion.estado = EstadoPostulacion.ACEPTADA
            >>> postulacion.save()  # Llama automáticamente a reducir_cupos()
        """
        if self.cupos_disponibles > 0:
            self.cupos_disponibles -= 1
            self.save()

    def aumentar_cupos(self):
        """
        Aumenta un cupo disponible cuando se cancela una postulación aceptada.
        
        Este método se llama automáticamente desde Postulacion.save() cuando:
        - Una postulación cambia de estado ACEPTADA a CANCELADA
        
        Flujo:
        1. Verifica que cupos_disponibles < cupos_totales
        2. Aumenta cupos_disponibles en 1
        3. Guarda la actividad en la base de datos
        
        Prevención:
        - Solo aumenta hasta el máximo de cupos_totales
        - Evita que cupos_disponibles supere el total asignado
        
        Ejemplo de uso automático:
            >>> postulacion.estado = EstadoPostulacion.CANCELADA  # Era ACEPTADA
            >>> postulacion.save()  # Llama automáticamente a aumentar_cupos()
        """
        if self.cupos_disponibles < self.cupos_totales:
            self.cupos_disponibles += 1
            self.save()


class Voluntario(models.Model):
    """
    Modelo para voluntarios que se registran y postulan a actividades.
    Incluye RUT y habilidades, siguiendo estilo del proyecto base.
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='voluntario',
        help_text="Usuario de Django asociado (opcional)"
    )
    rut = models.IntegerField(
        null=False,
        validators=[validar_rut_chileno],
        help_text="RUT sin puntos ni guión"
    )
    digito_verificador = models.CharField(
        max_length=1,
        null=False,
        validators=[validar_digito_verificador],
        help_text="Dígito verificador (0-9 o K)"
    )
    nombre = models.CharField(max_length=255, null=False)
    apellido = models.CharField(max_length=255, null=False)
    email = models.EmailField(null=False)
    telefono = models.CharField(
        max_length=15,
        null=True,
        blank=True,
        validators=[validar_telefono_organizacion],
        help_text="Formato: +56 9 1234 5678 o 912345678"
    )
    fecha_nacimiento = models.DateField(null=True, blank=True)
    direccion = models.CharField(max_length=255, null=True, blank=True)
    habilidades = models.TextField(
        null=True,
        blank=True,
        help_text="Habilidades del voluntario (separadas por coma)"
    )
    experiencia = models.TextField(null=True, blank=True)
    disponibilidad = models.TextField(null=True, blank=True)
    habilitado = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'voluntarios'
        verbose_name = 'Voluntario'
        verbose_name_plural = 'Voluntarios'
        ordering = ['apellido', 'nombre']
        unique_together = ['rut', 'digito_verificador']

    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.rut}-{self.digito_verificador})"

    def clean(self):
        """Validaciones de lógica de negocio"""
        super().clean()
        
        # Validar edad mínima (16 años)
        if self.fecha_nacimiento:
            edad = (timezone.now().date() - self.fecha_nacimiento).days / 365
            if edad < 16:
                raise ValidationError({
                    'fecha_nacimiento': 'El voluntario debe tener al menos 16 años.'
                })


class Postulacion(models.Model):
    """
    Modelo para postulaciones de voluntarios a actividades.
    Incluye validación de postulación única por actividad.
    """
    voluntario = models.ForeignKey(
        Voluntario,
        on_delete=models.CASCADE,
        null=False,
        related_name='postulaciones',
        help_text="Voluntario que postula"
    )
    actividad = models.ForeignKey(
        Actividad,
        on_delete=models.CASCADE,
        null=False,
        related_name='postulaciones',
        help_text="Actividad a la que postula"
    )
    fecha_postulacion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=10,
        choices=EstadoPostulacion.choices,
        default=EstadoPostulacion.PENDIENTE,
        help_text="Estado de la postulación"
    )
    mensaje = models.TextField(
        null=True,
        blank=True,
        help_text="Mensaje o motivación del voluntario"
    )
    respuesta_organizacion = models.TextField(null=True, blank=True)
    fecha_respuesta = models.DateTimeField(null=True, blank=True)
    calificacion = models.IntegerField(
        null=True,
        blank=True,
        help_text="Calificación de 1-5 (opcional)"
    )
    comentarios = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'postulaciones'
        verbose_name = 'Postulación'
        verbose_name_plural = 'Postulaciones'
        ordering = ['-fecha_postulacion']
        unique_together = ['voluntario', 'actividad']

    def __str__(self):
        return f"Postulación #{self.pk}: {self.voluntario} - {self.actividad.titulo}"

    def clean(self):
        """
        Validaciones de lógica de negocio para postulaciones.
        
        Este método implementa las reglas críticas del sistema:
        
        REGLA 1: UN VOLUNTARIO NO PUEDE POSTULAR DOS VECES A LA MISMA ACTIVIDAD
        -----------------------------------------------------------------------
        - Se valida con unique_together en Meta (restricción DB)
        - Se valida aquí programáticamente antes de guardar
        - Previene postulaciones duplicadas incluso si unique_together falla
        
        REGLA 2: SOLO SE PUEDE POSTULAR A ACTIVIDADES CON CUPOS DISPONIBLES
        --------------------------------------------------------------------
        - Verifica cupos_disponibles > 0
        - Verifica estado == PROGRAMADA
        - Previene overbooking de actividades
        
        REGLA 3: SOLO VOLUNTARIOS HABILITADOS PUEDEN POSTULAR
        -----------------------------------------------------
        - Verifica voluntario.habilitado == True
        - Permite deshabilitar voluntarios problemáticos
        
        REGLA 4: CALIFICACIONES DEBEN ESTAR ENTRE 1-5
        --------------------------------------------
        - Valida rango de calificaciones cuando se proporciona
        
        Raises:
            ValidationError: Si alguna regla de negocio se viola
        """
        super().clean()
        
        # REGLA 1: Validar que no exista postulación duplicada
        # Esto previene que un voluntario postule múltiples veces a la misma actividad
        if not self.pk:  # Solo para nuevas postulaciones (pk=None significa nueva)
            postulacion_existente = Postulacion.objects.filter(
                voluntario=self.voluntario,
                actividad=self.actividad
            ).exists()
            
            if postulacion_existente:
                raise ValidationError({
                    'actividad': 'Este voluntario ya tiene una postulación para esta actividad.'
                })
        
        # Validar que la actividad tenga cupos disponibles
        if not self.pk and not self.actividad.tiene_cupos_disponibles():
            raise ValidationError({
                'actividad': 'Esta actividad no tiene cupos disponibles.'
            })
        
        # Validar que el voluntario esté habilitado
        if not self.voluntario.habilitado:
            raise ValidationError({
                'voluntario': 'Este voluntario no está habilitado para postular.'
            })
        
        # Validar calificación
        if self.calificacion is not None:
            if self.calificacion < 1 or self.calificacion > 5:
                raise ValidationError({
                    'calificacion': 'La calificación debe estar entre 1 y 5.'
                })

    def save(self, *args, **kwargs):
        """
        Override del método save para gestión automática de cupos.
        
        GESTIÓN AUTOMÁTICA DE CUPOS:
        ============================
        
        Esta función implementa la lógica crítica de gestión de cupos:
        
        CASO 1: POSTULACIÓN ACEPTADA
        ---------------------------
        Cuando una postulación cambia de cualquier estado a ACEPTADA:
        - Reduce automáticamente los cupos_disponibles de la actividad
        - Registra la fecha_respuesta con la fecha actual
        - Garantiza que los cupos se contabilicen correctamente
        
        Flujo:
        1. Obtiene el estado anterior de la base de datos
        2. Compara: old_estado != ACEPTADA AND new_estado == ACEPTADA
        3. Si cumple: actividad.reducir_cupos()
        
        Ejemplo:
            >>> postulacion = Postulacion.objects.get(pk=1)
            >>> postulacion.estado = EstadoPostulacion.ACEPTADA
            >>> postulacion.save()  # Reduce cupos automáticamente
        
        CASO 2: POSTULACIÓN CANCELADA (ERA ACEPTADA)
        -------------------------------------------
        Cuando una postulación ACEPTADA cambia a CANCELADA:
        - Aumenta automáticamente los cupos_disponibles
        - Libera el cupo para otros voluntarios
        - Mantiene la integridad de los cupos
        
        Flujo:
        1. Obtiene el estado anterior de la base de datos
        2. Compara: old_estado == ACEPTADA AND new_estado == CANCELADA
        3. Si cumple: actividad.aumentar_cupos()
        
        Ejemplo:
            >>> postulacion.estado = EstadoPostulacion.CANCELADA
            >>> postulacion.save()  # Libera el cupo automáticamente
        
        PREVENCIÓN DE ERRORES:
        ---------------------
        - Solo opera en postulaciones existentes (self.pk != None)
        - Verifica el estado anterior antes de modificar cupos
        - Evita múltiples reducciones/aumentos de cupos
        
        Args:
            *args: Argumentos posicionales para save()
            **kwargs: Argumentos con nombre para save()
        """
        # Gestión automática de cupos: Solo para postulaciones existentes
        if self.pk:
            # Obtener estado anterior desde la base de datos
            old_postulacion = Postulacion.objects.get(pk=self.pk)
            
            # CASO 1: Postulación recién aceptada -> Reducir cupo
            if (old_postulacion.estado != EstadoPostulacion.ACEPTADA and 
                self.estado == EstadoPostulacion.ACEPTADA):
                self.actividad.reducir_cupos()
                self.fecha_respuesta = timezone.now()
            
            # CASO 2: Postulación aceptada se cancela -> Liberar cupo
            if (old_postulacion.estado == EstadoPostulacion.ACEPTADA and 
                self.estado == EstadoPostulacion.CANCELADA):
                self.actividad.aumentar_cupos()
        
        super().save(*args, **kwargs)
