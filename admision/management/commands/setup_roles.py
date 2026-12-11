"""
Comando para configurar roles y permisos del sistema
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from admision.models import Persona, Postulacion, ProgramaEstudio, Convocatoria, Vacante
from admision.models import Rol


class Command(BaseCommand):
    help = 'Configura los roles y permisos del CRM Admisión 360'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('🔐 Configurando roles y permisos...'))
        
        # Crear roles en la tabla Rol
        roles_data = [
            ('ADMINISTRADOR', 'Acceso total al sistema'),
            ('COORDINADOR_ADMISION', 'Gestión completa del proceso de admisión'),
            ('EVALUADOR', 'Registro de evaluaciones y resultados'),
            ('RESPONSABLE_ATENCION', 'Gestión de interesados y comunicaciones'),
            ('COMISION_ADMISION', 'Revisión de documentos y postulaciones'),
            ('POSTULANTE', 'Acceso solo a su propia información'),
        ]
        
        for nombre, descripcion in roles_data:
            rol, creado = Rol.objects.get_or_create(
                nombre=nombre,
                defaults={'descripcion': descripcion}
            )
            if creado:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Rol creado: {nombre}'))
            else:
                self.stdout.write(f'  - Rol existente: {nombre}')
        
        # Crear grupos de Django
        grupos = ['Administrador', 'Coordinador_Admision', 'Evaluador', 
                  'Responsable_Atencion', 'Comision_Admision', 'Postulante']
        
        for nombre_grupo in grupos:
            grupo, creado = Group.objects.get_or_create(name=nombre_grupo)
            if creado:
                self.stdout.write(self.style.SUCCESS(f'  ✓ Grupo creado: {nombre_grupo}'))
        
        self.stdout.write(self.style.SUCCESS('\n✅ Roles y grupos configurados correctamente'))