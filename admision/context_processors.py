"""
Context processors para variables globales en templates
"""
from .models import Notificacion


def dashboard_context(request):
    """Agrega variables globales al contexto de todas las plantillas"""
    context = {}
    
    if request.user.is_authenticated:
        # Notificaciones no leídas
        context['notificaciones_no_leidas'] = Notificacion.objects.filter(
            usuario=request.user,
            leida=False
        ).count()
        
        # Perfil del usuario
        if hasattr(request.user, 'perfil'):
            context['user_perfil'] = request.user.perfil
    
    return context