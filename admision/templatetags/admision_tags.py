"""
Template tags personalizados para el CRM
"""
from django import template
from django.utils import timezone

register = template.Library()


@register.filter
def estado_color(estado):
    """Retorna color Bootstrap según estado"""
    colores = {
        'INSCRITO': 'info',
        'DOCUMENTOS_EN_REVISION': 'warning',
        'DOCUMENTOS_APROBADOS': 'success',
        'DOCUMENTOS_OBSERVADOS': 'danger',
        'EXAMEN_PROGRAMADO': 'primary',
        'EXAMEN_TOMADO': 'secondary',
        'ENTREVISTA_PROGRAMADA': 'primary',
        'ENTREVISTA_REALIZADA': 'secondary',
        'APROBADO': 'success',
        'DESAPROBADO': 'danger',
        'MATRICULADO': 'primary',
        'DESISTIDO': 'secondary',
        'INTERESADO': 'info',
        'CONTACTADO': 'primary',
        'CALIFICADO': 'warning',
        'POSTULANTE': 'secondary',
        'INGRESANTE': 'success',
        'ABANDONO': 'dark',
    }
    return colores.get(estado, 'secondary')


@register.filter
def dias_restantes(fecha):
    """Calcula días restantes hasta una fecha"""
    if fecha:
        delta = fecha - timezone.now().date()
        return max(0, delta.days)
    return 0


@register.filter
def multiply(value, arg):
    """Multiplica dos valores"""
    try:
        return float(value) * float(arg)
    except (ValueError, TypeError):
        return 0


@register.simple_tag
def current_year():
    """Retorna el año actual"""
    return timezone.now().year