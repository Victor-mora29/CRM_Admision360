"""
Modelos del CRM Admisión 360
IES Público Chancay - Desarrollo de Sistemas de Información
Cumple con las 16 tablas del documento tablas_entidad_relacion.docx
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator, FileExtensionValidator
from django.core.exceptions import ValidationError
from django.utils import timezone
from datetime import date
import uuid


# ============================================================
# ENUMERADOS (TextChoices)
# ============================================================

class TipoDocumentoIdentidad(models.TextChoices):
    DNI = 'DNI', 'DNI'
    PASAPORTE = 'PASAPORTE', 'Pasaporte'
    CARNET_EXTRANJERIA = 'CARNET_EXTRANJERIA', 'Carnet de Extranjería'
    PARTIDA_NACIMIENTO = 'PARTIDA_NACIMIENTO', 'Partida de Nacimiento'


class Sexo(models.TextChoices):
    MASCULINO = 'MASCULINO', 'Masculino'
    FEMENINO = 'FEMENINO', 'Femenino'
    OTRO = 'OTRO', 'Otro'


class Canal(models.TextChoices):
    WEB = 'WEB', 'Página Web'
    REDES_SOCIALES = 'REDES_SOCIALES', 'Redes Sociales'
    FERIA = 'FERIA', 'Feria Educativa'
    VISITA = 'VISITA', 'Visita al Instituto'
    REFERIDO = 'REFERIDO', 'Referido'
    OTRO = 'OTRO', 'Otro'


class EstadoPersona(models.TextChoices):
    INTERESADO = 'INTERESADO', 'Interesado'
    CONTACTADO = 'CONTACTADO', 'Contactado'
    CALIFICADO = 'CALIFICADO', 'Calificado'
    POSTULANTE = 'POSTULANTE', 'Postulante'
    INGRESANTE = 'INGRESANTE', 'Ingresante'
    MATRICULADO = 'MATRICULADO', 'Matriculado'
    ABANDONO = 'ABANDONO', 'Abandono'


class EstadoConvocatoria(models.TextChoices):
    BORRADOR = 'BORRADOR', 'Borrador'
    PUBLICADA = 'PUBLICADA', 'Publicada'
    EN_PROCESO = 'EN_PROCESO', 'En Proceso'
    FINALIZADA = 'FINALIZADA', 'Finalizada'
    CANCELADA = 'CANCELADA', 'Cancelada'


class EstadoPostulacion(models.TextChoices):
    INSCRITO = 'INSCRITO', 'Inscrito'
    DOCUMENTOS_EN_REVISION = 'DOCUMENTOS_EN_REVISION', 'Documentos en Revisión'
    DOCUMENTOS_APROBADOS = 'DOCUMENTOS_APROBADOS', 'Documentos Aprobados'
    DOCUMENTOS_OBSERVADOS = 'DOCUMENTOS_OBSERVADOS', 'Documentos Observados'
    EXAMEN_PROGRAMADO = 'EXAMEN_PROGRAMADO', 'Examen Programado'
    EXAMEN_TOMADO = 'EXAMEN_TOMADO', 'Examen Tomado'
    ENTREVISTA_PROGRAMADA = 'ENTREVISTA_PROGRAMADA', 'Entrevista Programada'
    ENTREVISTA_REALIZADA = 'ENTREVISTA_REALIZADA', 'Entrevista Realizada'
    APROBADO = 'APROBADO', 'Aprobado'
    DESAPROBADO = 'DESAPROBADO', 'Desaprobado'
    MATRICULADO = 'MATRICULADO', 'Matriculado'
    DESISTIDO = 'DESISTIDO', 'Desistido'


class TipoDocumentoPostulante(models.TextChoices):
    DNI_COPIA = 'DNI_COPIA', 'Copia de DNI'
    CERTIFICADO_ESTUDIOS = 'CERTIFICADO_ESTUDIOS', 'Certificado de Estudios'
    PARTIDA_NACIMIENTO = 'PARTIDA_NACIMIENTO', 'Partida de Nacimiento'
    FOTOS = 'FOTOS', 'Fotografías'
    RECIBO_PAGO = 'RECIBO_PAGO', 'Recibo de Pago'
    CERTIFICADO_MEDICO = 'CERTIFICADO_MEDICO', 'Certificado Médico'
    ANTECEDENTES = 'ANTECEDENTES', 'Antecedentes Penales'
    OTRO = 'OTRO', 'Otro Documento'


class EstadoRevisionDocumento(models.TextChoices):
    PENDIENTE = 'PENDIENTE', 'Pendiente'
    EN_REVISION = 'EN_REVISION', 'En Revisión'
    APROBADO = 'APROBADO', 'Aprobado'
    OBSERVADO = 'OBSERVADO', 'Observado'
    RECHAZADO = 'RECHAZADO', 'Rechazado'


class TipoEvaluacion(models.TextChoices):
    EXAMEN_ADMISION = 'EXAMEN_ADMISION', 'Examen de Admisión'
    ENTREVISTA_PERSONAL = 'ENTREVISTA_PERSONAL', 'Entrevista Personal'
    EVALUACION_PSICOLOGICA = 'EVALUACION_PSICOLOGICA', 'Evaluación Psicológica'
    EXAMEN_MEDICO = 'EXAMEN_MEDICO', 'Examen Médico'
    PRUEBA_ESPECIFICA = 'PRUEBA_ESPECIFICA', 'Prueba Específica'


class ResultadoAdmision(models.TextChoices):
    APROBADO = 'APROBADO', 'Aprobado'
    DESAPROBADO = 'DESAPROBADO', 'Desaprobado'
    EN_ESPERA = 'EN_ESPERA', 'En Lista de Espera'
    PENDIENTE = 'PENDIENTE', 'Pendiente'


class TipoComunicacion(models.TextChoices):
    LLAMADA = 'LLAMADA', 'Llamada Telefónica'
    CORREO = 'CORREO', 'Correo Electrónico'
    SMS = 'SMS', 'Mensaje de Texto'
    WHATSAPP = 'WHATSAPP', 'WhatsApp'
    REUNION = 'REUNION', 'Reunión Presencial'
    REUNION_VIRTUAL = 'REUNION_VIRTUAL', 'Reunión Virtual'
    CARTA = 'CARTA', 'Carta Formal'


class TipoActividad(models.TextChoices):
    CHARLA_INFORMATIVA = 'CHARLA_INFORMATIVA', 'Charla Informativa'
    VISITA_GUIADA = 'VISITA_GUIADA', 'Visita Guiada'
    FERIA_EDUCATIVA = 'FERIA_EDUCATIVA', 'Feria Educativa'
    TALLER = 'TALLER', 'Taller'
    ORIENTACION = 'ORIENTACION', 'Orientación Vocacional'
    SEGUIMIENTO = 'SEGUIMIENTO', 'Seguimiento'
    OTRO = 'OTRO', 'Otro'


class TipoNotificacion(models.TextChoices):
    SISTEMA = 'SISTEMA', 'Notificación del Sistema'
    EMAIL = 'EMAIL', 'Correo Electrónico'
    SMS = 'SMS', 'Mensaje de Texto'
    PUSH = 'PUSH', 'Notificación Push'


class EstadoNotificacion(models.TextChoices):
    NO_LEIDA = 'NO_LEIDA', 'No Leída'
    LEIDA = 'LEIDA', 'Leída'
    ARCHIVADA = 'ARCHIVADA', 'Archivada'


class TipoAuditoria(models.TextChoices):
    CREACION = 'CREACION', 'Creación'
    MODIFICACION = 'MODIFICACION', 'Modificación'
    ELIMINACION = 'ELIMINACION', 'Eliminación'
    CONSULTA = 'CONSULTA', 'Consulta'
    LOGIN = 'LOGIN', 'Inicio de Sesión'
    LOGOUT = 'LOGOUT', 'Cierre de Sesión'
    CAMBIO_ESTADO = 'CAMBIO_ESTADO', 'Cambio de Estado'
    EXPORTACION = 'EXPORTACION', 'Exportación'


# ============================================================
# MODELOS PRINCIPALES (16 TABLAS)
# ============================================================

# TABLA 2: Rol
class Rol(models.Model):
    nombre = models.CharField(max_length=60, unique=True)
    descripcion = models.TextField(blank=True, null=True)
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.nombre


# TABLA 3: Perfil (Extensión del Usuario)
class Perfil(models.Model):
    usuario = models.OneToOneField(
        User, 
        on_delete=models.CASCADE, 
        related_name='perfil'
    )
    rol = models.ForeignKey(
        Rol, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='perfiles'
    )
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    telefono_corporativo = models.CharField(max_length=20, blank=True, null=True)
    cargo = models.CharField(max_length=100, blank=True, null=True)
    area = models.CharField(max_length=100, blank=True, null=True)
    foto = models.ImageField(upload_to='perfiles/fotos/', blank=True, null=True)
    fecha_ingreso = models.DateField(blank=True, null=True)
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['apellidos', 'nombres']
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfiles'

    def __str__(self):
        return f"{self.nombres} {self.apellidos} - {self.cargo or 'Sin cargo'}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"


# TABLA 5: ProgramaEstudio
class ProgramaEstudio(models.Model):
    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=120)
    descripcion = models.TextField(blank=True, null=True)
    duracion = models.CharField(max_length=50, help_text="Ej: 3 años, 6 semestres")
    modalidad = models.CharField(
        max_length=50,
        choices=[
            ('PRESENCIAL', 'Presencial'),
            ('VIRTUAL', 'Virtual'),
            ('HIBRIDO', 'Híbrido'),
        ],
        default='PRESENCIAL'
    )
    vacantes_totales = models.PositiveIntegerField(default=0)
    costo_matricula = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    costo_pension = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Programa de Estudio'
        verbose_name_plural = 'Programas de Estudio'

    def __str__(self):
        return f"{self.codigo} - {self.nombre}"


# TABLA 6: Convocatoria
class Convocatoria(models.Model):
    nombre = models.CharField(max_length=100)
    anio = models.PositiveIntegerField()
    periodo = models.CharField(
        max_length=20,
        choices=[
            ('I', 'Primer Semestre'),
            ('II', 'Segundo Semestre'),
            ('VERANO', 'Verano'),
            ('EXTRAORDINARIO', 'Extraordinario'),
        ]
    )
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    fecha_examen = models.DateField(blank=True, null=True)
    fecha_entrevista = models.DateField(blank=True, null=True)
    estado = models.CharField(
        max_length=30,
        choices=EstadoConvocatoria.choices,
        default=EstadoConvocatoria.BORRADOR
    )
    descripcion = models.TextField(blank=True, null=True)
    creado_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='convocatorias_creadas'
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-anio', 'periodo']
        verbose_name = 'Convocatoria'
        verbose_name_plural = 'Convocatorias'
        unique_together = ['anio', 'periodo']

    def __str__(self):
        return f"{self.nombre} - {self.anio} ({self.get_periodo_display()})"

    @property
    def dias_restantes(self):
        if self.fecha_fin and self.estado == EstadoConvocatoria.EN_PROCESO:
            delta = self.fecha_fin - date.today()
            return max(0, delta.days)
        return 0

    @property
    def total_vacantes(self):
        return sum(v.cantidad_vacantes for v in self.vacantes.all())

    @property
    def total_postulantes(self):
        return sum(v.postulaciones.count() for v in self.vacantes.all())

    @property
    def color_estado(self):
        colores = {
            'BORRADOR': 'secondary', 'PUBLICADA': 'info', 'EN_PROCESO': 'primary',
            'FINALIZADA': 'success', 'CANCELADA': 'danger',
        }
        return colores.get(self.estado, 'secondary')


# TABLA 7: Vacante
class Vacante(models.Model):
    convocatoria = models.ForeignKey(
        Convocatoria,
        on_delete=models.CASCADE,
        related_name='vacantes'
    )
    programa = models.ForeignKey(
        ProgramaEstudio,
        on_delete=models.CASCADE,
        related_name='vacantes'
    )
    cantidad_vacantes = models.PositiveIntegerField(default=0)
    vacantes_ocupadas = models.PositiveIntegerField(default=0)
    observacion = models.TextField(blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['convocatoria', 'programa']
        verbose_name = 'Vacante'
        verbose_name_plural = 'Vacantes'
        unique_together = ['convocatoria', 'programa']

    def __str__(self):
        return f"{self.programa.nombre} - {self.convocatoria.nombre} ({self.cantidad_vacantes} vacantes)"

    @property
    def vacantes_disponibles(self):
        return self.cantidad_vacantes - self.vacantes_ocupadas

    @property
    def porcentaje_ocupacion(self):
        if self.cantidad_vacantes > 0:
            return (self.vacantes_ocupadas / self.cantidad_vacantes) * 100
        return 0


# TABLA 8: ModalidadAdmision
class ModalidadAdmision(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    porcentaje_examen = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=70.00,
        help_text="Porcentaje del examen en la nota final"
    )
    porcentaje_entrevista = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=30.00,
        help_text="Porcentaje de la entrevista en la nota final"
    )
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Modalidad de Admisión'
        verbose_name_plural = 'Modalidades de Admisión'

    def __str__(self):
        return self.nombre


# TABLA 9: TipoExoneracion
class TipoExoneracion(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    porcentaje_exoneracion = models.DecimalField(
        max_digits=5, decimal_places=2,
        default=100.00,
        help_text="Porcentaje de exoneración del pago"
    )
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Tipo de Exoneración'
        verbose_name_plural = 'Tipos de Exoneración'

    def __str__(self):
        return self.nombre


# TABLA 4: Persona (Interesados/Postulantes)
class Persona(models.Model):
    tipo_documento = models.CharField(
        max_length=20,
        choices=TipoDocumentoIdentidad.choices,
        default=TipoDocumentoIdentidad.DNI
    )
    numero_documento = models.CharField(max_length=20, unique=True)
    nombres = models.CharField(max_length=100)
    apellido_paterno = models.CharField(max_length=60)
    apellido_materno = models.CharField(max_length=60)
    fecha_nacimiento = models.DateField()
    sexo = models.CharField(max_length=20, choices=Sexo.choices)
    telefono = models.CharField(max_length=20)
    correo = models.EmailField(max_length=120)
    direccion = models.CharField(max_length=200, blank=True, null=True)
    canal = models.CharField(
        max_length=20,
        choices=Canal.choices,
        default=Canal.WEB
    )
    responsable = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='personas_asignadas',
        help_text="Responsable de atención asignado"
    )
    estado = models.CharField(
        max_length=20,
        choices=EstadoPersona.choices,
        default=EstadoPersona.INTERESADO
    )
    programa_interes = models.ForeignKey(
        ProgramaEstudio,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='interesados'
    )
    observaciones = models.TextField(blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['apellido_paterno', 'nombres']
        verbose_name = 'Persona (Interesado/Postulante)'
        verbose_name_plural = 'Personas (Interesados/Postulantes)'

    def __str__(self):
        return f"{self.apellido_paterno} {self.apellido_materno}, {self.nombres}"

    @property
    def nombre_completo(self):
        return f"{self.nombres} {self.apellido_paterno} {self.apellido_materno}"

    @property
    def edad(self):
        if self.fecha_nacimiento:
            today = date.today()
            return today.year - self.fecha_nacimiento.year - (
                (today.month, today.day) < (self.fecha_nacimiento.month, self.fecha_nacimiento.day)
            )
        return None

    @property
    def total_postulaciones(self):
        return self.postulaciones.count()

    @property
    def ultima_postulacion(self):
        return self.postulaciones.order_by('-fecha_postulacion').first()

    @property
    def color_estado(self):
        colores = {
            'INTERESADO': 'info', 'CONTACTADO': 'primary', 'CALIFICADO': 'warning',
            'POSTULANTE': 'secondary', 'INGRESANTE': 'success', 'MATRICULADO': 'primary', 'ABANDONO': 'dark',
        }
        return colores.get(self.estado, 'secondary')


# TABLA 10: Postulacion
class Postulacion(models.Model):
    persona = models.ForeignKey(
        Persona,
        on_delete=models.CASCADE,
        related_name='postulaciones'
    )
    vacante = models.ForeignKey(
        Vacante,
        on_delete=models.CASCADE,
        related_name='postulaciones'
    )
    modalidad = models.ForeignKey(
        ModalidadAdmision,
        on_delete=models.CASCADE,
        related_name='postulaciones'
    )
    tipo_exoneracion = models.ForeignKey(
        TipoExoneracion,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='postulaciones'
    )
    codigo_postulacion = models.CharField(
        max_length=30,
        unique=True,
        editable=False,
        help_text="Código único generado automáticamente"
    )
    fecha_postulacion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=30,
        choices=EstadoPostulacion.choices,
        default=EstadoPostulacion.INSCRITO
    )
    puntaje_final = models.DecimalField(
        max_digits=6, decimal_places=2,
        null=True, blank=True
    )
    observacion = models.TextField(blank=True, null=True)
    creado_por = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='postulaciones_creadas'
    )
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_postulacion']
        verbose_name = 'Postulación'
        verbose_name_plural = 'Postulaciones'

    def __str__(self):
        return f"{self.codigo_postulacion} - {self.persona.nombre_completo}"

    def save(self, *args, **kwargs):
        if not self.codigo_postulacion:
            anio = timezone.now().year
            consecutivo = Postulacion.objects.filter(
                fecha_postulacion__year=anio
            ).count() + 1
            self.codigo_postulacion = f"ADM-{anio}-{consecutivo:05d}"
        super().save(*args, **kwargs)

    @property
    def convocatoria(self):
        return self.vacante.convocatoria if self.vacante else None

    @property
    def programa(self):
        return self.vacante.programa if self.vacante else None

    @property
    def documentos_pendientes(self):
        return self.documentos.filter(
            estado_revision=EstadoRevisionDocumento.PENDIENTE
        ).count()

    @property
    def documentos_aprobados(self):
        return self.documentos.filter(
            estado_revision=EstadoRevisionDocumento.APROBADO
        ).count()

    @property
    def color_estado(self):
        colores = {
            'INSCRITO': 'info', 'DOCUMENTOS_EN_REVISION': 'warning', 'DOCUMENTOS_APROBADOS': 'success',
            'DOCUMENTOS_OBSERVADOS': 'danger', 'EXAMEN_PROGRAMADO': 'primary', 'EXAMEN_TOMADO': 'secondary',
            'ENTREVISTA_PROGRAMADA': 'primary', 'ENTREVISTA_REALIZADA': 'secondary',
            'APROBADO': 'success', 'DESAPROBADO': 'danger', 'MATRICULADO': 'primary', 'DESISTIDO': 'secondary',
        }
        return colores.get(self.estado, 'secondary')

    @property
    def puntaje_calculado(self):
        """Calcula el puntaje final basado en las evaluaciones registradas"""
        evaluaciones = self.evaluaciones.filter(estado='REALIZADA')
        if not evaluaciones.exists():
            return None
        
        # Si hay una modalidad con porcentajes definidos
        if self.modalidad:
            puntaje_total = 0
            for eval in evaluaciones:
                if eval.tipo_evaluacion == 'EXAMEN_ADMISION':
                    puntaje_total += (eval.puntaje_obtenido * self.modalidad.porcentaje_examen / 100)
                elif eval.tipo_evaluacion == 'ENTREVISTA_PERSONAL':
                    puntaje_total += (eval.puntaje_obtenido * self.modalidad.porcentaje_entrevista / 100)
                else:
                    # Para otras evaluaciones, promediar
                    puntaje_total += eval.puntaje_obtenido
            
            return round(puntaje_total, 2)
        else:
            # Si no hay modalidad, promediar todas las evaluaciones
            total = sum(e.puntaje_obtenido for e in evaluaciones)
            return round(total / evaluaciones.count(), 2)
    
    @property
    def tiene_puntaje(self):
        """Verifica si ya tiene un puntaje calculado o registrado"""
        return self.puntaje_final is not None or self.puntaje_calculado is not None
    
    @property
    def puntaje_mostrar(self):
        """Retorna el puntaje a mostrar (el registrado o el calculado)"""
        if self.puntaje_final:
            return self.puntaje_final
        return self.puntaje_calculado

# TABLA 11: TipoDocumento
class TipoDocumento(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    obligatorio = models.BooleanField(default=True)
    estado = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nombre']
        verbose_name = 'Tipo de Documento'
        verbose_name_plural = 'Tipos de Documento'

    def __str__(self):
        return f"{self.nombre} {'(Obligatorio)' if self.obligatorio else '(Opcional)'}"


# TABLA 12: DocumentoPostulante
class DocumentoPostulante(models.Model):
    postulacion = models.ForeignKey(
        Postulacion,
        on_delete=models.CASCADE,
        related_name='documentos'
    )
    tipo_documento = models.ForeignKey(
        TipoDocumento,
        on_delete=models.CASCADE,
        related_name='documentos_postulantes'
    )
    usuario_revisor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='documentos_revisados'
    )
    archivo = models.FileField(
        upload_to='documentos/postulantes/',
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx']
            )
        ]
    )
    fecha_entrega = models.DateTimeField(auto_now_add=True)
    estado_revision = models.CharField(
        max_length=30,
        choices=EstadoRevisionDocumento.choices,
        default=EstadoRevisionDocumento.PENDIENTE
    )
    observacion = models.TextField(blank=True, null=True)
    fecha_revision = models.DateTimeField(null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_entrega']
        verbose_name = 'Documento de Postulante'
        verbose_name_plural = 'Documentos de Postulantes'

    def __str__(self):
        return f"{self.tipo_documento.nombre} - {self.postulacion.codigo_postulacion}"


# TABLA 13: Evaluacion
class Evaluacion(models.Model):
    postulacion = models.ForeignKey(
        Postulacion,
        on_delete=models.CASCADE,
        related_name='evaluaciones'
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='evaluaciones_realizadas'
    )
    tipo_evaluacion = models.CharField(
        max_length=100,
        choices=TipoEvaluacion.choices
    )
    fecha_evaluacion = models.DateTimeField()
    puntaje_obtenido = models.DecimalField(
        max_digits=6, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    puntaje_maximo = models.DecimalField(
        max_digits=6, decimal_places=2,
        default=100.00
    )
    observacion = models.TextField(blank=True, null=True)
    estado = models.CharField(
        max_length=30,
        choices=[
            ('PROGRAMADA', 'Programada'),
            ('REALIZADA', 'Realizada'),
            ('CANCELADA', 'Cancelada'),
        ],
        default='PROGRAMADA'
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_evaluacion']
        verbose_name = 'Evaluación'
        verbose_name_plural = 'Evaluaciones'

    def __str__(self):
        return f"{self.get_tipo_evaluacion_display()} - {self.postulacion.codigo_postulacion} ({self.puntaje_obtenido}/{self.puntaje_maximo})"

    @property
    def porcentaje_logro(self):
        if self.puntaje_maximo > 0:
            return (self.puntaje_obtenido / self.puntaje_maximo) * 100
        return 0


# TABLA 14: ResultadoAdmision
class ResultadoAdmisionModel(models.Model):
    postulacion = models.OneToOneField(
        Postulacion,
        on_delete=models.CASCADE,
        related_name='resultado'
    )
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='resultados_publicados'
    )
    resultado = models.CharField(
        max_length=30,
        choices=ResultadoAdmision.choices
    )
    puntaje_final = models.DecimalField(
        max_digits=6, decimal_places=2
    )
    puesto_ranking = models.PositiveIntegerField(
        null=True, blank=True,
        help_text="Puesto en el ranking de la vacante"
    )
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    observacion = models.TextField(blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-puntaje_final']
        verbose_name = 'Resultado de Admisión'
        verbose_name_plural = 'Resultados de Admisión'

    def __str__(self):
        return f"{self.resultado} - {self.postulacion.codigo_postulacion} ({self.puntaje_final})"

    @property
    def color_estado(self):
        colores = {
            'APROBADO': 'success',
            'DESAPROBADO': 'danger',
            'EN_ESPERA': 'warning',
            'PENDIENTE': 'secondary',
        }
        return colores.get(self.resultado, 'secondary')


# TABLA 15: Comunicacion (RF-AD08)
class Comunicacion(models.Model):
    persona = models.ForeignKey(
        Persona,
        on_delete=models.CASCADE,
        related_name='comunicaciones'
    )
    tipo = models.CharField(
        max_length=20,
        choices=TipoComunicacion.choices
    )
    asunto = models.CharField(max_length=200)
    descripcion = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='comunicaciones_realizadas'
    )
    seguimiento_requerido = models.BooleanField(default=False)
    fecha_seguimiento = models.DateTimeField(null=True, blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'Comunicación'
        verbose_name_plural = 'Comunicaciones'

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.asunto} ({self.persona.nombre_completo})"


# TABLA 16: Actividad (RF-AD14)
class Actividad(models.Model):
    persona = models.ForeignKey(
        Persona,
        on_delete=models.CASCADE,
        related_name='actividades'
    )
    tipo = models.CharField(
        max_length=20,
        choices=TipoActividad.choices
    )
    descripcion = models.TextField()
    fecha_programada = models.DateTimeField()
    fecha_realizacion = models.DateTimeField(null=True, blank=True)
    completada = models.BooleanField(default=False)
    lugar = models.CharField(max_length=200, blank=True, null=True)
    responsable = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='actividades_responsables'
    )
    observaciones = models.TextField(blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_programada']
        verbose_name = 'Actividad'
        verbose_name_plural = 'Actividades'

    def __str__(self):
        estado = "✓" if self.completada else "○"
        return f"{estado} {self.get_tipo_display()} - {self.persona.nombre_completo} ({self.fecha_programada.strftime('%d/%m/%Y')})"


# ============================================================
# MODELOS DE SOPORTE (Notificaciones, Auditoría, Campañas)
# ============================================================

class Notificacion(models.Model):
    """Sistema de Notificaciones - RF-G10"""
    usuario = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notificaciones'
    )
    tipo = models.CharField(
        max_length=20,
        choices=TipoNotificacion.choices,
        default=TipoNotificacion.SISTEMA
    )
    titulo = models.CharField(max_length=200)
    mensaje = models.TextField()
    leida = models.BooleanField(default=False)
    enlace = models.CharField(max_length=500, blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado_en']
        verbose_name = 'Notificación'
        verbose_name_plural = 'Notificaciones'

    def __str__(self):
        return f"{self.titulo} - {self.usuario.username}"


class Auditoria(models.Model):
    """Sistema de Auditoría - RF-G13, RF-G14"""
    usuario = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='auditorias'
    )
    tipo = models.CharField(
        max_length=20,
        choices=TipoAuditoria.choices
    )
    modelo = models.CharField(max_length=100)
    objeto_id = models.PositiveIntegerField()
    descripcion = models.TextField()
    cambios = models.JSONField(default=dict, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-creado_en']
        verbose_name = 'Registro de Auditoría'
        verbose_name_plural = 'Registros de Auditoría'

    def __str__(self):
        return f"{self.get_tipo_display()} - {self.modelo} #{self.objeto_id} ({self.usuario})"


class Campana(models.Model):
    """Campañas de Captación - RF-AD20"""
    nombre = models.CharField(max_length=150)
    descripcion = models.TextField(blank=True, null=True)
    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()
    presupuesto = models.DecimalField(
        max_digits=12, decimal_places=2,
        default=0
    )
    canal_principal = models.CharField(
        max_length=20,
        choices=Canal.choices
    )
    objetivo = models.TextField(blank=True, null=True)
    estado = models.CharField(
        max_length=20,
        choices=[
            ('PLANIFICADA', 'Planificada'),
            ('ACTIVA', 'Activa'),
            ('PAUSADA', 'Pausada'),
            ('FINALIZADA', 'Finalizada'),
        ],
        default='PLANIFICADA'
    )
    responsable = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='campanas_responsables'
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-fecha_inicio']
        verbose_name = 'Campaña'
        verbose_name_plural = 'Campañas'

    def __str__(self):
        return f"{self.nombre} ({self.get_estado_display()})"

    @property
    def total_interesados(self):
        return Persona.objects.filter(
            canal=self.canal_principal,
            fecha_registro__range=[self.fecha_inicio, self.fecha_fin]
        ).count()

    @property
    def tasa_conversion(self):
        interesados = self.total_interesados
        if interesados > 0:
            matriculados = Persona.objects.filter(
                canal=self.canal_principal,
                estado=EstadoPersona.MATRICULADO,
                fecha_registro__range=[self.fecha_inicio, self.fecha_fin]
            ).count()
            return (matriculados / interesados) * 100
        return 0