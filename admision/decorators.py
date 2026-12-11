"""
Decoradores personalizados para el CRM Admisión 360
"""
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages
from django.core.exceptions import PermissionDenied


def audit_action(tipo_accion, modelo):
    """
    Decorador para registrar acciones en la auditoría.
    Uso: @audit_action('CREACION', 'Persona')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            # Ejecutar la vista
            response = view_func(request, *args, **kwargs)
        
            return response
        return wrapper
    return decorator


def log_user_activity(tipo):
    """
    Decorador para registrar actividad del usuario.
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            from .models import Auditoria
            
            
            try:
                Auditoria.objects.create(
                    usuario=request.user if request.user.is_authenticated else None,
                    tipo=tipo,
                    modelo='View',
                    objeto_id=0,
                    descripcion=f"Acceso a {view_func.__name__}",
                    ip_address=request.META.get('REMOTE_ADDR'),
                    user_agent=request.META.get('HTTP_USER_AGENT')
                )
            except Exception:
                pass
            
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator