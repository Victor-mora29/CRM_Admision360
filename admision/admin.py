from django.contrib import admin
from .models import (
    Rol, Perfil, ProgramaEstudio, Convocatoria, Vacante, ModalidadAdmision,
    TipoExoneracion, Persona, Postulacion, TipoDocumento, DocumentoPostulante,
    Evaluacion, ResultadoAdmisionModel, Comunicacion, Actividad, Notificacion,
    Auditoria, Campana
)

# --- INLINES ---
class VacanteInline(admin.TabularInline):
    model = Vacante
    extra = 1
    fields = ['programa', 'cantidad_vacantes', 'vacantes_ocupadas']

class DocumentoInline(admin.TabularInline):
    model = DocumentoPostulante
    extra = 1
    fields = ['tipo_documento', 'archivo', 'estado_revision', 'observacion']
    readonly_fields = ['fecha_entrega']

class EvaluacionInline(admin.TabularInline):
    model = Evaluacion
    extra = 1
    fields = ['tipo_evaluacion', 'puntaje_obtenido', 'puntaje_maximo', 'estado']

# --- REGISTROS ---
@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'estado', 'creado_en')
    list_filter = ('estado',)
    search_fields = ('nombre',)

@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'nombres', 'apellidos', 'cargo', 'rol')
    list_filter = ('rol', 'area')
    search_fields = ('nombres', 'apellidos', 'usuario__username')

@admin.register(ProgramaEstudio)
class ProgramaEstudioAdmin(admin.ModelAdmin):
    list_display = ('codigo', 'nombre', 'modalidad', 'vacantes_totales', 'estado')
    list_filter = ('modalidad', 'estado')
    search_fields = ('codigo', 'nombre')

@admin.register(Convocatoria)
class ConvocatoriaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'anio', 'periodo', 'fecha_inicio', 'fecha_fin', 'estado')
    list_filter = ('estado', 'anio', 'periodo')
    search_fields = ('nombre',)
    inlines = [VacanteInline]
    fieldsets = (
        ('Información General', {'fields': ('nombre', 'anio', 'periodo', 'estado', 'descripcion')}),
        ('Fechas Importantes', {'fields': ('fecha_inicio', 'fecha_fin', 'fecha_examen', 'fecha_entrevista')}),
    )

@admin.register(Persona)
class PersonaAdmin(admin.ModelAdmin):
    list_display = ('numero_documento', 'nombres', 'apellido_paterno', 'correo', 'estado', 'canal', 'fecha_registro')
    list_filter = ('estado', 'canal', 'sexo', 'programa_interes')
    search_fields = ('numero_documento', 'nombres', 'apellido_paterno', 'correo')
    readonly_fields = ('fecha_registro',)
    fieldsets = (
        ('Datos Personales', {'fields': ('tipo_documento', 'numero_documento', 'nombres', 'apellido_paterno', 'apellido_materno', 'fecha_nacimiento', 'sexo')}),
        ('Contacto y Procedencia', {'fields': ('telefono', 'correo', 'direccion', 'canal', 'responsable')}),
        ('Interés Académico', {'fields': ('programa_interes', 'estado', 'observaciones')}),
    )

@admin.register(Postulacion)
class PostulacionAdmin(admin.ModelAdmin):
    list_display = ('codigo_postulacion', 'persona', 'vacante', 'modalidad', 'estado', 'fecha_postulacion')
    list_filter = ('estado', 'modalidad', 'vacante__convocatoria')
    search_fields = ('codigo_postulacion', 'persona__nombres', 'persona__numero_documento')
    readonly_fields = ('codigo_postulacion', 'fecha_postulacion')
    inlines = [DocumentoInline, EvaluacionInline]

@admin.register(DocumentoPostulante)
class DocumentoPostulanteAdmin(admin.ModelAdmin):
    list_display = ('tipo_documento', 'postulacion', 'estado_revision', 'fecha_entrega')
    list_filter = ('estado_revision', 'tipo_documento')

@admin.register(Evaluacion)
class EvaluacionAdmin(admin.ModelAdmin):
    list_display = ('postulacion', 'tipo_evaluacion', 'puntaje_obtenido', 'estado', 'fecha_evaluacion')
    list_filter = ('tipo_evaluacion', 'estado')

@admin.register(Comunicacion)
class ComunicacionAdmin(admin.ModelAdmin):
    list_display = ('persona', 'tipo', 'asunto', 'fecha', 'seguimiento_requerido')
    list_filter = ('tipo', 'seguimiento_requerido')

@admin.register(Actividad)
class ActividadAdmin(admin.ModelAdmin):
    list_display = ('persona', 'tipo', 'fecha_programada', 'completada', 'responsable')
    list_filter = ('tipo', 'completada')

@admin.register(Auditoria)
class AuditoriaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'tipo', 'modelo', 'objeto_id', 'creado_en')
    list_filter = ('tipo', 'modelo')
    readonly_fields = ('usuario', 'tipo', 'modelo', 'objeto_id', 'descripcion', 'cambios', 'ip_address', 'user_agent', 'creado_en')

admin.site.register(Vacante)
admin.site.register(ModalidadAdmision)
admin.site.register(TipoExoneracion)
admin.site.register(TipoDocumento)
admin.site.register(ResultadoAdmisionModel)
admin.site.register(Notificacion)
admin.site.register(Campana)