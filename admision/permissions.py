"""
Sistema de Permisos y Control de Acceso Basado en Roles (RBAC)
Cumple con RF-G03 (Roles) y RF-G04 (Permisos)
"""
from django.contrib.auth.mixins import UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


# ============================================================
# DEFINICIÓN DE ROLES Y PERMISOS
# ============================================================

ROLES_SISTEMA = {
    'ADMINISTRADOR': {
        'nombre': 'Administrador',
        'descripcion': 'Acceso total al sistema. Puede gestionar usuarios, roles, configuración y todos los módulos.',
        'permisos': 'all',
        'modulos': ['usuarios', 'roles', 'programas', 'convocatorias', 'personas', 
                    'postulaciones', 'documentos', 'evaluaciones', 'resultados',
                    'comunicaciones', 'actividades', 'reportes', 'auditoria', 'campanas']
    },
    'COORDINADOR_ADMISION': {
        'nombre': 'Coordinador de Admisión',
        'descripcion': 'Gestión completa del proceso de admisión. Puede crear/editar convocatorias, vacantes y supervisar postulaciones.',
        'permisos': ['admision.*'],
        'modulos': ['programas', 'convocatorias', 'personas', 'postulaciones', 
                    'documentos', 'evaluaciones', 'resultados', 'comunicaciones',
                    'actividades', 'reportes', 'campanas']
    },
    'EVALUADOR': {
        'nombre': 'Evaluador',
        'descripcion': 'Registro de evaluaciones y resultados. Puede ver postulantes y registrar notas.',
        'permisos': ['admision.view_*', 'admision.add_evaluacion', 'admision.change_evaluacion',
                     'admision.add_resultadoadmisionmodel', 'admision.change_resultadoadmisionmodel'],
        'modulos': ['personas', 'postulaciones', 'evaluaciones', 'resultados']
    },
    'RESPONSABLE_ATENCION': {
        'nombre': 'Responsable de Atención',
        'descripcion': 'Gestión de interesados y comunicaciones. Puede registrar interesados, comunicaciones y actividades.',
        'permisos': ['admision.view_*', 'admision.add_persona', 'admision.change_persona',
                     'admision.add_comunicacion', 'admision.change_comunicacion',
                     'admision.add_actividad', 'admision.change_actividad'],
        'modulos': ['personas', 'comunicaciones', 'actividades']
    },
    'COMISION_ADMISION': {
        'nombre': 'Comisión de Admisión',
        'descripcion': 'Revisión de documentos y postulaciones. Puede aprobar/observar documentos.',
        'permisos': ['admision.view_*', 'admision.change_documento*', 'admision.change_postulacion'],
        'modulos': ['personas', 'postulaciones', 'documentos']
    },
    'POSTULANTE': {
        'nombre': 'Postulante',
        'descripcion': 'Acceso solo a su propia información. Puede ver sus postulaciones y documentos.',
        'permisos': ['admision.view_own_*'],
        'modulos': ['perfil', 'mis_postulaciones', 'mis_documentos']
    },
}


# ============================================================
# DECORADOR PARA VISTAS BASADAS EN FUNCIONES
# ============================================================

def role_required(*roles):
    """
    Decorador para verificar roles en vistas basadas en funciones.
    Uso: @role_required('ADMINISTRADOR', 'COORDINADOR_ADMISION')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Debe iniciar sesión para acceder a esta página.')
                return redirect('login')
            
            # Superusuario tiene todos los permisos
            if request.user.is_superuser:
                return view_func(request, *args, **kwargs)
            
            # Verificar si el usuario tiene perfil y rol
            if hasattr(request.user, 'perfil') and request.user.perfil.rol:
                if request.user.perfil.rol.nombre in roles:
                    return view_func(request, *args, **kwargs)
            
            messages.error(request, 'No tienes permisos para acceder a esta página.')
            raise PermissionDenied("No tienes permisos para acceder a esta página")
        return wrapper
    return decorator


def permission_required_custom(permiso):
    """
    Decorador para verificar permisos específicos.
    Uso: @permission_required_custom('admision.add_persona')
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                messages.error(request, 'Debe iniciar sesión.')
                return redirect('login')
            
            if request.user.is_superuser or request.user.has_perm(permiso):
                return view_func(request, *args, **kwargs)
            
            messages.error(request, 'No tienes el permiso requerido.')
            raise PermissionDenied(f"Permiso requerido: {permiso}")
        return wrapper
    return decorator


# ============================================================
# MIXINS PARA VISTAS BASADAS EN CLASES (CBVs)
# ============================================================

class RoleRequiredMixin(UserPassesTestMixin):
    """
    Mixin para verificar roles en CBVs.
    Uso: roles_requeridos = ['ADMINISTRADOR', 'COORDINADOR_ADMISION']
    """
    roles_requeridos = []
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        # Superusuario tiene acceso total
        if self.request.user.is_superuser:
            return True
        
        # Verificar rol del usuario
        if hasattr(self.request.user, 'perfil') and self.request.user.perfil.rol:
            return self.request.user.perfil.rol.nombre in self.roles_requeridos
        
        return False
    
    def handle_no_permission(self):
        messages.error(self.request, 'No tienes permisos para acceder a esta página.')
        raise PermissionDenied("No tienes permisos para acceder a esta página")


class PermissionRequiredMixinCustom(UserPassesTestMixin):
    """
    Mixin para verificar permisos específicos en CBVs.
    Uso: permisos_requeridos = ['admision.add_persona', 'admision.change_persona']
    """
    permisos_requeridos = []
    
    def test_func(self):
        if not self.request.user.is_authenticated:
            return False
        
        if self.request.user.is_superuser:
            return True
        
        # Verificar todos los permisos requeridos
        for permiso in self.permisos_requeridos:
            if not self.request.user.has_perm(permiso):
                return False
        
        return True
    
    def handle_no_permission(self):
        messages.error(self.request, 'No tienes los permisos requeridos.')
        raise PermissionDenied("No tienes los permisos requeridos")


# ============================================================
# FUNCIONES AUXILIARES DE VERIFICACIÓN
# ============================================================

def usuario_tiene_rol(user, rol_nombre):
    """Verifica si un usuario tiene un rol específico"""
    if user.is_superuser:
        return True
    if hasattr(user, 'perfil') and user.perfil.rol:
        return user.perfil.rol.nombre == rol_nombre
    return False


def usuario_tiene_algun_rol(user, lista_roles):
    """Verifica si un usuario tiene alguno de los roles de la lista"""
    if user.is_superuser:
        return True
    if hasattr(user, 'perfil') and user.perfil.rol:
        return user.perfil.rol.nombre in lista_roles
    return False


def obtener_rol_usuario(user):
    """Obtiene el nombre del rol del usuario"""
    if user.is_superuser:
        return 'ADMINISTRADOR'
    if hasattr(user, 'perfil') and user.perfil.rol:
        return user.perfil.rol.nombre
    return None


def verificar_acceso_modulo(user, modulo):
    """Verifica si un usuario puede acceder a un módulo específico"""
    if user.is_superuser:
        return True
    
    rol = obtener_rol_usuario(user)
    if rol and rol in ROLES_SISTEMA:
        return modulo in ROLES_SISTEMA[rol]['modulos']
    
    return False