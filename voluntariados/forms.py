"""
Formularios personalizados para la aplicación de voluntariados
"""
from django import forms
from django.core.exceptions import ValidationError
from .models import Voluntario, Organizacion, Actividad, Postulacion


class VoluntarioForm(forms.ModelForm):
    """Formulario personalizado para voluntarios con validación mejorada"""
    
    rut = forms.IntegerField(
        label='RUT',
        help_text='RUT sin puntos ni guión (ej: 12345678)',
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': '12345678',
            'min': '1000000',
            'max': '99999999'
        }),
        min_value=1000000,
        max_value=99999999,
        error_messages={
            'required': 'El RUT es obligatorio.',
            'invalid': 'Ingrese un RUT válido (solo números, 7-8 dígitos).',
            'min_value': 'El RUT debe tener al menos 7 dígitos.',
            'max_value': 'El RUT no puede tener más de 8 dígitos.'
        }
    )
    
    digito_verificador = forms.CharField(
        label='Dígito Verificador',
        max_length=1,
        help_text='Dígito verificador (0-9 o K)',
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'K',
            'maxlength': '1',
            'style': 'text-transform: uppercase;'
        }),
        error_messages={
            'required': 'El dígito verificador es obligatorio.',
            'invalid': 'Ingrese un dígito verificador válido (0-9 o K).',
            'max_length': 'El dígito verificador debe ser un solo carácter.'
        }
    )
    
    class Meta:
        model = Voluntario
        fields = ['rut', 'digito_verificador', 'nombre', 'apellido', 'fecha_nacimiento', 
                  'email', 'telefono', 'direccion', 'habilidades', 'experiencia', 
                  'disponibilidad', 'habilitado']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Juan'}),
            'apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pérez'}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56912345678'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Dirección completa'}),
            'habilidades': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe tus habilidades'}),
            'experiencia': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe tu experiencia previa'}),
            'disponibilidad': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Indica tu disponibilidad horaria'}),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'nombre': 'Nombre',
            'apellido': 'Apellido',
            'fecha_nacimiento': 'Fecha de Nacimiento',
            'email': 'Correo Electrónico',
            'telefono': 'Teléfono',
            'direccion': 'Dirección',
            'habilidades': 'Habilidades',
            'experiencia': 'Experiencia',
            'disponibilidad': 'Disponibilidad',
            'habilitado': 'Habilitado',
        }
        help_texts = {
            'telefono': 'Formato: +56912345678',
            'fecha_nacimiento': 'Debe tener al menos 16 años',
        }
    
    def clean_digito_verificador(self):
        """Limpia y valida el dígito verificador"""
        dv = self.cleaned_data.get('digito_verificador', '').strip().upper()
        
        if not dv:
            raise ValidationError('El dígito verificador es obligatorio.')
        
        if len(dv) != 1:
            raise ValidationError('El dígito verificador debe ser un solo carácter.')
        
        if not (dv.isdigit() or dv == 'K'):
            raise ValidationError('El dígito verificador debe ser 0-9 o K.')
        
        return dv
    
    def clean(self):
        """Validación adicional del formulario"""
        cleaned_data = super().clean()
        rut = cleaned_data.get('rut')
        digito_verificador = cleaned_data.get('digito_verificador')
        
        # Verificar si ya existe el RUT+DV
        if rut and digito_verificador:
            # Si es una actualización, excluir la instancia actual
            queryset = Voluntario.objects.filter(rut=rut, digito_verificador=digito_verificador)
            if self.instance and self.instance.pk:
                queryset = queryset.exclude(pk=self.instance.pk)
            
            if queryset.exists():
                raise ValidationError(f'Ya existe un voluntario con RUT {rut}-{digito_verificador}.')
        
        return cleaned_data


class OrganizacionForm(forms.ModelForm):
    """Formulario personalizado para organizaciones"""
    
    class Meta:
        model = Organizacion
        fields = ['nombre', 'tipo', 'descripcion', 'email', 'telefono', 'direccion', 
                  'sitio_web', 'habilitado']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre de la organización'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe tu organización'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'contacto@organizacion.cl'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+56223456789'}),
            'direccion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Dirección completa'}),
            'sitio_web': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.ejemplo.cl'}),
            'habilitado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ActividadForm(forms.ModelForm):
    """Formulario personalizado para actividades"""
    
    class Meta:
        model = Actividad
        fields = ['organizacion', 'titulo', 'descripcion', 'fecha_inicio', 'fecha_fin', 
                  'ubicacion', 'cupos_totales', 'requisitos', 'beneficios', 'estado']
        widgets = {
            'organizacion': forms.Select(attrs={'class': 'form-select'}),
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Título de la actividad'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe la actividad'}),
            'fecha_inicio': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'ubicacion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ubicación de la actividad'}),
            'cupos_totales': forms.NumberInput(attrs={'class': 'form-control', 'min': '1', 'max': '1000'}),
            'requisitos': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Requisitos para participar'}),
            'beneficios': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Beneficios para los voluntarios'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def clean(self):
        """Validación de fechas"""
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')
        
        if fecha_inicio and fecha_fin and fecha_fin <= fecha_inicio:
            raise ValidationError('La fecha de fin debe ser posterior a la fecha de inicio.')
        
        return cleaned_data
    
    def save(self, commit=True):
        """Sobrescribir save para inicializar cupos_disponibles"""
        instance = super().save(commit=False)
        if not instance.pk:  # Solo para nuevas instancias
            instance.cupos_disponibles = instance.cupos_totales
        if commit:
            instance.save()
        return instance


class PostulacionForm(forms.ModelForm):
    """Formulario personalizado para postulaciones"""
    
    class Meta:
        model = Postulacion
        fields = ['actividad', 'voluntario', 'mensaje', 'estado']
        widgets = {
            'actividad': forms.Select(attrs={'class': 'form-select'}),
            'voluntario': forms.Select(attrs={'class': 'form-select'}),
            'mensaje': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': '¿Por qué quieres participar?'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }
