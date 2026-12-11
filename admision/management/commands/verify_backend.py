"""
Comando para verificar la integridad del backend
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User, Group
from admision.models import (
    Rol, Perfil, Persona, Postulacion, ProgramaEstudio, 
    Convocatoria, Vacante, Notificacion, Auditoria
)


class Command(BaseCommand):
    help = 'Audita la integridad del backend del CRM Admisión 360'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('=== INICIANDO AUDITORÍA DEL BACKEND ===\n'))
        
        # 1. Comprobar Roles
        self.stdout.write('1. ROLES DEL SISTEMA:')
        roles = Rol.objects.all()
        if roles.count() >= 6:
            self.stdout.write(self.style.SUCCESS(f'   ✓ Roles configurados: {roles.count()}'))
        else:
            self.stdout.write(self.style.ERROR(f'   ✗ Faltan roles. Actuales: {roles.count()}'))
        
        # 2. Comprobar Grupos
        self.stdout.write('\n2. GRUPOS DE DJANGO:')
        grupos = Group.objects.all()
        self.stdout.write(f'   Grupos creados: {grupos.count()}')
        
        # 3. Comprobar Usuarios y Perfiles
        self.stdout.write('\n3. USUARIOS Y PERFILES:')
        total_usuarios = User.objects.count()
        total_perfiles = Perfil.objects.count()
        self.stdout.write(f'   Usuarios registrados: {total_usuarios}')
        self.stdout.write(f'   Perfiles sincronizados: {total_perfiles}')
        
        if total_usuarios == total_perfiles:
            self.stdout.write(self.style.SUCCESS('   ✓ Integridad User-Perfil: 100% Sincronizados'))
        else:
            self.stdout.write(self.style.ERROR('   ✗ Desincronización detectada entre User y Perfil'))
        
        # 4. Comprobar Datos del CRM
        self.stdout.write('\n4. DATOS DEL CRM:')
        self.stdout.write(f'   Programas de Estudio: {ProgramaEstudio.objects.count()}')
        self.stdout.write(f'   Convocatorias: {Convocatoria.objects.count()}')
        self.stdout.write(f'   Vacantes: {Vacante.objects.count()}')
        self.stdout.write(f'   Personas/Interesados: {Persona.objects.count()}')
        self.stdout.write(f'   Postulaciones: {Postulacion.objects.count()}')
        
        # 5. Comprobar Sistema de Notificaciones y Auditoría
        self.stdout.write('\n5. SISTEMAS DE SOPORTE:')
        self.stdout.write(f'   Notificaciones: {Notificacion.objects.count()}')
        self.stdout.write(f'   Registros de Auditoría: {Auditoria.objects.count()}')
        
        self.stdout.write(self.style.SUCCESS('\n=== AUDITORÍA FINALIZADA EXITOSAMENTE ==='))