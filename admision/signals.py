"""
Señales de Django para automatización
"""
from django.db.models.signals import post_save, pre_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Perfil, Postulacion, Auditoria, Notificacion, EstadoPostulacion
import logging

logger = logging.getLogger(__name__)


@receiver(post_save, sender=User)
def crear_perfil_usuario(sender, instance, created, **kwargs):
    """Crear perfil automáticamente cuando se crea un usuario"""
    if created:
        Perfil.objects.create(
            usuario=instance,
            nombres=instance.first_name or instance.username,
            apellidos=instance.last_name or ''
        )
        logger.info(f"Perfil creado automáticamente para usuario: {instance.username}")


@receiver(post_save, sender=Perfil)
def actualizar_usuario_desde_perfil(sender, instance, **kwargs):
    """Sincronizar datos del usuario con el perfil"""
    user = instance.usuario
    if user.first_name != instance.nombres or user.last_name != instance.apellidos:
        user.first_name = instance.nombres
        user.last_name = instance.apellidos
        user.save(update_fields=['first_name', 'last_name'])


@receiver(pre_save, sender=Postulacion)
def auditar_cambio_estado_postulacion(sender, instance, **kwargs):
    """Registrar en auditoría cuando cambia el estado de una postulación"""
    if instance.pk:
        try:
            old_instance = Postulacion.objects.get(pk=instance.pk)
            if old_instance.estado != instance.estado:
                # Crear registro de auditoría
                Auditoria.objects.create(
                    usuario=None,
                    tipo='CAMBIO_ESTADO',
                    modelo='Postulacion',
                    objeto_id=instance.pk,
                    descripcion=f"Estado cambiado de {old_instance.estado} a {instance.estado}",
                    cambios={
                        'campo': 'estado',
                        'anterior': old_instance.estado,
                        'nuevo': instance.estado
                    }
                )
                
                # Crear notificación para el responsable
                if instance.persona.responsable:
                    Notificacion.objects.create(
                        usuario=instance.persona.responsable,
                        tipo='SISTEMA',
                        titulo=f'Cambio de estado: {instance.codigo_postulacion}',
                        mensaje=f'La postulación {instance.codigo_postulacion} cambió de estado a {instance.get_estado_display()}',
                        enlace=f'/postulaciones/{instance.pk}/'
                    )
        except Postulacion.DoesNotExist:
            pass