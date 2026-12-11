from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth.models import User
from admision.models import Persona, Postulacion


class Command(BaseCommand):
    help = 'Limpia el entorno y prepara la base de datos para pruebas'

    def handle(self, *args, **options):
        self.stdout.write(self.style.WARNING('🧹 Limpiando datos del CRM Admisión...'))
        
        # Eliminar en orden (hijos primero por FK)
        Postulacion.objects.all().delete()
        Persona.objects.all().delete()
        self.stdout.write(self.style.SUCCESS('   ✓ Datos transaccionales eliminados'))
        
        # Verificar superusuario
        if not User.objects.filter(is_superuser=True).exists():
            self.stdout.write(self.style.WARNING('   ⚠ No hay superusuario. Ejecuta: python manage.py createsuperuser'))
        
        # Reconfigurar roles
        call_command('setup_roles')
        
        # Repoblar
        call_command('seed_data', total=50)
        
        # Verificar
        call_command('verify_backend')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Entorno 100% listo para demo'))