"""
Formularios del CRM Admisión 360
Con validaciones personalizadas y reglas de negocio
"""
from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from datetime import date, datetime
from .models import (
    Persona, Postulacion, ProgramaEstudio, Convocatoria, Vacante,
    DocumentoPostulante, Evaluacion, Comunicacion, Actividad,
    Perfil, Rol, ModalidadAdmision, TipoExoneracion,
    TipoDocumento, ResultadoAdmisionModel, Notificacion, Auditoria,
    Campana, EstadoPersona, EstadoPostulacion, EstadoConvocatoria,
    TipoEvaluacion, ResultadoAdmision
)


# ============================================================
# FORMULARIO DE REGISTRO DE USUARIO (RF-G02)
# ============================================================

class UsuarioRegistroForm(UserCreationForm):
    """Formulario para registro de nuevos usuarios con perfil"""
    email = forms.EmailField(required=True)
    nombres = forms.CharField(max_length=100, required=True)
    apellidos = forms.CharField(max_length=100, required=True)
    rol = forms.ModelChoiceField(queryset=Rol.objects.filter(estado=True), required=False)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2', 'first_name', 'last_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

class UsuarioForm(forms.ModelForm):
    """Formulario para crear/editar usuarios con rol"""
    rol = forms.ModelChoiceField(
        queryset=Rol.objects.filter(estado=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        label='Rol'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'is_active', 'is_staff']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_staff': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Si es edición, cargar el rol actual del perfil
        if self.instance and self.instance.pk:
            if hasattr(self.instance, 'perfil') and self.instance.perfil.rol:
                self.fields['rol'].initial = self.instance.perfil.rol.pk

class PerfilForm(forms.ModelForm):
    """Formulario para editar perfil de usuario (RF-G05)"""
    class Meta:
        model = Perfil
        fields = ['nombres', 'apellidos', 'telefono_corporativo', 'cargo', 'area', 'foto']
        widgets = {
            'nombres': forms.TextInput(attrs={'class': 'form-control'}),
            'apellidos': forms.TextInput(attrs={'class': 'form-control'}),
            'telefono_corporativo': forms.TextInput(attrs={'class': 'form-control'}),
            'cargo': forms.TextInput(attrs={'class': 'form-control'}),
            'area': forms.TextInput(attrs={'class': 'form-control'}),
            'foto': forms.FileInput(attrs={'class': 'form-control'}),
        }


# ============================================================
# FORMULARIO DE PERSONA (INTERESADO/POSTULANTE) - RF-AD03
# ============================================================

class PersonaForm(forms.ModelForm):
    """Formulario para registro de interesados/postulantes"""
    class Meta:
        model = Persona
        fields = [
            'tipo_documento', 'numero_documento', 'nombres', 'apellido_paterno',
            'apellido_materno', 'fecha_nacimiento', 'sexo', 'telefono', 'correo',
            'direccion', 'canal', 'programa_interes', 'observaciones'
        ]
        widgets = {
            'tipo_documento': forms.Select(attrs={'class': 'form-select'}),
            'numero_documento': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese número de documento'}),
            'nombres': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombres completos'}),
            'apellido_paterno': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido paterno'}),
            'apellido_materno': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido materno'}),
            'fecha_nacimiento': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'sexo': forms.Select(attrs={'class': 'form-select'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '999999999'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
            'direccion': forms.TextInput(attrs={'class': 'form-control'}),
            'canal': forms.Select(attrs={'class': 'form-select'}),
            'programa_interes': forms.Select(attrs={'class': 'form-select'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean_numero_documento(self):
        numero = self.cleaned_data.get('numero_documento')
        if numero and not numero.isdigit():
            raise ValidationError("El número de documento debe contener solo dígitos")
        if numero and len(numero) < 8:
            raise ValidationError("El número de documento debe tener al menos 8 caracteres")
        return numero

    def clean_correo(self):
        correo = self.cleaned_data.get('correo')
        if correo and '@' not in correo:
            raise ValidationError("Ingrese un correo electrónico válido")
        return correo

    def clean_fecha_nacimiento(self):
        fecha = self.cleaned_data.get('fecha_nacimiento')
        if fecha and fecha > date.today():
            raise ValidationError("La fecha de nacimiento no puede ser futura")
        if fecha:
            edad = (date.today() - fecha).days // 365
            if edad < 14:
                raise ValidationError("El postulante debe tener al menos 14 años")
            if edad > 80:
                raise ValidationError("La fecha de nacimiento parece incorrecta")
        return fecha

    def clean(self):
        cleaned_data = super().clean()
        nombres = cleaned_data.get('nombres', '').strip()
        apellido_paterno = cleaned_data.get('apellido_paterno', '').strip()
        
        if len(nombres) < 2:
            self.add_error('nombres', 'Los nombres deben tener al menos 2 caracteres')
        if len(apellido_paterno) < 2:
            self.add_error('apellido_paterno', 'El apellido paterno debe tener al menos 2 caracteres')
        
        return cleaned_data


# ============================================================
# FORMULARIO DE POSTULACIÓN - RF-AD11
# ============================================================

class PostulacionForm(forms.ModelForm):
    """Formulario para crear postulaciones"""
    class Meta:
        model = Postulacion
        fields = ['persona', 'vacante', 'modalidad', 'tipo_exoneracion', 'observacion']
        widgets = {
            'persona': forms.Select(attrs={'class': 'form-select'}),
            'vacante': forms.Select(attrs={'class': 'form-select'}),
            'modalidad': forms.Select(attrs={'class': 'form-select'}),
            'tipo_exoneracion': forms.Select(attrs={'class': 'form-select'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar vacantes disponibles
        self.fields['vacante'].queryset = Vacante.objects.filter(
            cantidad_vacantes__gt=0,
            convocatoria__estado='EN_PROCESO'
        ).select_related('convocatoria', 'programa')

    def clean(self):
        cleaned_data = super().clean()
        vacante = cleaned_data.get('vacante')
        persona = cleaned_data.get('persona')

        if vacante and persona:
            # Verificar que la persona no tenga otra postulación en la misma convocatoria
            postulaciones_existentes = Postulacion.objects.filter(
                persona=persona,
                vacante__convocatoria=vacante.convocatoria
            ).exclude(pk=self.instance.pk)

            if postulaciones_existentes.exists():
                self.add_error(
                    'vacante',
                    f"El postulante ya tiene una postulación en la convocatoria {vacante.convocatoria.nombre}"
                )

            # Verificar que aún haya vacantes disponibles
            if vacante.vacantes_disponibles <= 0:
                self.add_error('vacante', 'No hay vacantes disponibles para este programa')

        return cleaned_data


# ============================================================
# FORMULARIO DE DOCUMENTO - RF-AD12
# ============================================================

class DocumentoPostulanteForm(forms.ModelForm):
    """Formulario para subir documentos de postulación"""
    class Meta:
        model = DocumentoPostulante
        fields = ['tipo_documento', 'archivo', 'observacion']
        widgets = {
            'tipo_documento': forms.Select(attrs={'class': 'form-select'}),
            'archivo': forms.FileInput(attrs={'class': 'form-control'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean_archivo(self):
        archivo = self.cleaned_data.get('archivo')
        if archivo:
            # Validar tamaño (máximo 5MB)
            if archivo.size > 5 * 1024 * 1024:
                raise ValidationError("El archivo no debe superar los 5MB")
            
            # Validar extensión
            extension = archivo.name.split('.')[-1].lower()
            if extension not in ['pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx']:
                raise ValidationError("Formato de archivo no válido. Use PDF, JPG, PNG, DOC o DOCX")
        
        return archivo


class RevisionDocumentoForm(forms.ModelForm):
    """Formulario para revisar documentos"""
    class Meta:
        model = DocumentoPostulante
        fields = ['estado_revision', 'observacion']
        widgets = {
            'estado_revision': forms.Select(attrs={'class': 'form-select'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


# ============================================================
# FORMULARIO DE EVALUACIÓN - RF-AD16
# ============================================================

class EvaluacionForm(forms.ModelForm):
    """Formulario para registrar evaluaciones"""
    class Meta:
        model = Evaluacion
        fields = ['postulacion', 'tipo_evaluacion', 'fecha_evaluacion', 
                  'puntaje_obtenido', 'puntaje_maximo', 'observacion', 'estado']
        widgets = {
            'postulacion': forms.Select(attrs={'class': 'form-select'}),
            'tipo_evaluacion': forms.Select(attrs={'class': 'form-select'}),
            'fecha_evaluacion': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'puntaje_obtenido': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'puntaje_maximo': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        puntaje_obtenido = cleaned_data.get('puntaje_obtenido')
        puntaje_maximo = cleaned_data.get('puntaje_maximo')

        if puntaje_obtenido and puntaje_maximo:
            if puntaje_obtenido > puntaje_maximo:
                self.add_error('puntaje_obtenido', 'El puntaje obtenido no puede ser mayor al puntaje máximo')
            if puntaje_obtenido < 0:
                self.add_error('puntaje_obtenido', 'El puntaje obtenido no puede ser negativo')

        return cleaned_data


# ============================================================
# FORMULARIO DE COMUNICACIÓN - RF-AD08
# ============================================================

class ComunicacionForm(forms.ModelForm):
    """Formulario para registrar comunicaciones"""
    class Meta:
        model = Comunicacion
        fields = ['persona', 'tipo', 'asunto', 'descripcion', 'seguimiento_requerido', 'fecha_seguimiento']
        widgets = {
            'persona': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'asunto': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Asunto de la comunicación'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Detalle de la comunicación...'}),
            'seguimiento_requerido': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'fecha_seguimiento': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    def clean_asunto(self):
        asunto = self.cleaned_data.get('asunto', '').strip()
        if len(asunto) < 5:
            raise ValidationError("El asunto debe tener al menos 5 caracteres")
        if len(asunto) > 200:
            raise ValidationError("El asunto no puede tener más de 200 caracteres")
        return asunto

    def clean_descripcion(self):
        descripcion = self.cleaned_data.get('descripcion', '').strip()
        if len(descripcion) < 10:
            raise ValidationError("La descripción debe tener al menos 10 caracteres")
        return descripcion


# ============================================================
# FORMULARIO DE ACTIVIDAD - RF-AD14
# ============================================================

class ActividadForm(forms.ModelForm):
    """Formulario para programar actividades"""
    class Meta:
        model = Actividad
        fields = ['persona', 'tipo', 'descripcion', 'fecha_programada', 'lugar', 'observaciones']
        widgets = {
            'persona': forms.Select(attrs={'class': 'form-select'}),
            'tipo': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'fecha_programada': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M'
            ),
            'lugar': forms.TextInput(attrs={'class': 'form-control'}),
            'observaciones': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

    def clean_fecha_programada(self):
        fecha = self.cleaned_data.get('fecha_programada')
        if fecha:
            # ✅ CORREGIDO: Usar timezone.now() de Django en lugar de datetime.now()
            from django.utils import timezone
            if fecha < timezone.now():
                raise ValidationError("No se pueden programar actividades en fechas pasadas")
        return fecha


# ============================================================
# FORMULARIOS DE CONFIGURACIÓN - RF-AD01, RF-AD02
# ============================================================

class ProgramaEstudioForm(forms.ModelForm):
    """Formulario para programas de estudio"""
    class Meta:
        model = ProgramaEstudio
        fields = ['codigo', 'nombre', 'descripcion', 'duracion', 'modalidad', 
                  'vacantes_totales', 'costo_matricula', 'costo_pension', 'estado']
        widgets = {
            'codigo': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'duracion': forms.TextInput(attrs={'class': 'form-control'}),
            'modalidad': forms.Select(attrs={'class': 'form-select'}),
            'vacantes_totales': forms.NumberInput(attrs={'class': 'form-control'}),
            'costo_matricula': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'costo_pension': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_codigo(self):
        codigo = self.cleaned_data.get('codigo', '').upper().strip()
        if not codigo.isalnum():
            raise ValidationError("El código debe ser alfanumérico")
        return codigo

    def clean_costo_matricula(self):
        costo = self.cleaned_data.get('costo_matricula')
        if costo is not None and costo < 0:
            raise ValidationError("El costo no puede ser negativo")
        return costo


class ConvocatoriaForm(forms.ModelForm):
    """Formulario para convocatorias"""
    class Meta:
        model = Convocatoria
        fields = ['nombre', 'anio', 'periodo', 'fecha_inicio', 'fecha_fin', 
                  'fecha_examen', 'fecha_entrevista', 'estado', 'descripcion']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'anio': forms.NumberInput(attrs={'class': 'form-control'}),
            'periodo': forms.Select(attrs={'class': 'form-select'}),
            'fecha_inicio': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_examen': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_entrevista': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

    def clean(self):
        cleaned_data = super().clean()
        fecha_inicio = cleaned_data.get('fecha_inicio')
        fecha_fin = cleaned_data.get('fecha_fin')
        fecha_examen = cleaned_data.get('fecha_examen')

        if fecha_inicio and fecha_fin:
            if fecha_inicio > fecha_fin:
                self.add_error('fecha_fin', 'La fecha de fin debe ser posterior a la fecha de inicio')

        if fecha_examen and fecha_inicio and fecha_fin:
            if not (fecha_inicio <= fecha_examen <= fecha_fin):
                self.add_error('fecha_examen', 'La fecha del examen debe estar entre el inicio y fin de la convocatoria')

        return cleaned_data


class VacanteForm(forms.ModelForm):
    """Formulario para vacantes"""
    class Meta:
        model = Vacante
        fields = ['convocatoria', 'programa', 'cantidad_vacantes', 'observacion']
        widgets = {
            'convocatoria': forms.Select(attrs={'class': 'form-select'}),
            'programa': forms.Select(attrs={'class': 'form-select'}),
            'cantidad_vacantes': forms.NumberInput(attrs={'class': 'form-control'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

# ============================================================
# FORMULARIO DE RESULTADO - RF-AD16, RF-AD17
# ============================================================

class ResultadoForm(forms.ModelForm):
    """Formulario para publicar resultados de admisión"""
    class Meta:
        model = ResultadoAdmisionModel
        fields = ['postulacion', 'resultado', 'puntaje_final', 'puesto_ranking', 'observacion']
        widgets = {
            'postulacion': forms.Select(attrs={'class': 'form-select'}),
            'resultado': forms.Select(attrs={'class': 'form-select'}),
            'puntaje_final': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'puesto_ranking': forms.NumberInput(attrs={'class': 'form-control'}),
            'observacion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


# ============================================================
# FORMULARIO DE CAMPAÑA - RF-AD20
# ============================================================

class CampanaForm(forms.ModelForm):
    class Meta:
        model = Campana
        fields = ['nombre', 'descripcion', 'fecha_inicio', 'fecha_fin', 
                'presupuesto', 'canal_principal', 'objetivo', 'estado']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            # ✅ CORREGIDO: Agregado format='%Y-%m-%d' para que el input date muestre la fecha
            'fecha_inicio': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d'
            ),
            'fecha_fin': forms.DateInput(
                attrs={'class': 'form-control', 'type': 'date'},
                format='%Y-%m-%d'
            ),
            'presupuesto': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'canal_principal': forms.Select(attrs={'class': 'form-select'}),
            'objetivo': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'estado': forms.Select(attrs={'class': 'form-select'}),
        }

# ============================================================
# FORMULARIO DE FILTRO/BÚSQUEDA - RF-G08
# ============================================================

class PersonaFilterForm(forms.Form):
    """Formulario de filtros para búsqueda de personas"""
    estado = forms.ChoiceField(
        choices=[('', 'Todos')] + list(EstadoPersona.choices),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    canal = forms.ChoiceField(
        choices=[('', 'Todos'), ('WEB', 'Web'), ('REDES_SOCIALES', 'Redes Sociales'), 
                 ('FERIA', 'Feria'), ('VISITA', 'Visita')],
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    programa_interes = forms.ModelChoiceField(
        queryset=ProgramaEstudio.objects.filter(estado=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    fecha_desde = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    fecha_hasta = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    busqueda = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Buscar por nombre, documento...'})
    )


class PostulacionFilterForm(forms.Form):
    """Formulario de filtros para postulaciones"""
    estado = forms.ChoiceField(
        choices=[('', 'Todos')] + list(EstadoPostulacion.choices),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    convocatoria = forms.ModelChoiceField(
        queryset=Convocatoria.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )
    programa = forms.ModelChoiceField(
        queryset=ProgramaEstudio.objects.filter(estado=True),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'})
    )