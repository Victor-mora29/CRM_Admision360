"""
Comando para generar datos sintéticos de prueba
CRM Admisión 360 - IES Público Chancay
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from faker import Faker
import random
from datetime import date, timedelta
from admision.models import (
    ProgramaEstudio, Convocatoria, Vacante, Persona, Postulacion,
    ModalidadAdmision, TipoExoneracion, TipoDocumento,
    EstadoPersona, EstadoPostulacion, EstadoConvocatoria, Canal
)


class Command(BaseCommand):
    help = 'Genera datos sintéticos realistas para el CRM Admisión 360'

    def add_arguments(self, parser):
        parser.add_argument('--total', type=int, default=50, help='Cantidad de interesados a generar')

    def handle(self, *args, **options):
        total = options['total']
        # ✅ CORREGIDO: es_ES en lugar de es_PE
        fake = Faker('es_ES')
        
        self.stdout.write(self.style.WARNING('🌱 Iniciando siembra de datos...'))

        # 1. Programas
        programas_data = [
            ('DSI', 'Desarrollo de Sistemas de Información', '3 años'),
            ('ADM', 'Administración de Empresas', '3 años'),
            ('CON', 'Contabilidad', '3 años'),
            ('MKD', 'Marketing Digital', '2 años'),
            ('DES', 'Diseño Gráfico', '2 años'),
        ]
        
        programas = []
        for codigo, nombre, duracion in programas_data:
            prog, _ = ProgramaEstudio.objects.get_or_create(
                codigo=codigo,
                defaults={
                    'nombre': nombre,
                    'duracion': duracion,
                    'modalidad': random.choice(['PRESENCIAL', 'VIRTUAL', 'HIBRIDO']),
                    'vacantes_totales': random.randint(30, 100),
                    'costo_matricula': random.randint(200, 500),
                    'costo_pension': random.randint(150, 400),
                }
            )
            programas.append(prog)

        # 2. Convocatoria y Vacantes
        conv, _ = Convocatoria.objects.get_or_create(
            anio=2026, periodo='I',
            defaults={
                'nombre': 'Admisión 2026-I',
                'fecha_inicio': date.today(),
                'fecha_fin': date.today() + timedelta(days=60),
                'fecha_examen': date.today() + timedelta(days=30),
                'estado': EstadoConvocatoria.EN_PROCESO
            }
        )
        
        for prog in programas:
            Vacante.objects.get_or_create(
                convocatoria=conv,
                programa=prog,
                defaults={'cantidad_vacantes': 30}
            )

        # 3. Modalidad y Exoneración
        mod, _ = ModalidadAdmision.objects.get_or_create(nombre='Ordinario')
        exo, _ = TipoExoneracion.objects.get_or_create(nombre='Ninguna')

        # 4. Tipo Documento
        tipos_doc = ['Copia de DNI', 'Certificado de Estudios', 'Partida de Nacimiento', 
                     'Fotografías', 'Recibo de Pago']
        for td in tipos_doc:
            TipoDocumento.objects.get_or_create(nombre=td)

        # 5. Personas y Postulaciones
        self.stdout.write(f'Generando {total} interesados y sus postulaciones...')
        for i in range(total):
            persona = Persona.objects.create(
                tipo_documento='DNI',
                numero_documento=fake.unique.random_number(digits=8, fix_len=True),
                nombres=fake.first_name(),
                apellido_paterno=fake.last_name(),
                apellido_materno=fake.last_name(),
                fecha_nacimiento=fake.date_of_birth(minimum_age=16, maximum_age=45),
                sexo=random.choice(['MASCULINO', 'FEMENINO']),
                telefono=fake.phone_number(),
                correo=fake.unique.email(),
                direccion=fake.address().replace('\n', ', '),
                canal=random.choice(Canal.values),
                estado=random.choice(EstadoPersona.values),
                programa_interes=random.choice(programas)
            )
            
            Postulacion.objects.create(
                persona=persona,
                vacante=Vacante.objects.filter(convocatoria=conv).first(),
                modalidad=mod,
                tipo_exoneracion=exo,
                estado=random.choice(EstadoPostulacion.values)
            )

        self.stdout.write(self.style.SUCCESS(f'✅ ¡Se crearon {total} registros exitosamente!'))