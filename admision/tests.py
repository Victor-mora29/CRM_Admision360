from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Persona, Postulacion, ProgramaEstudio, Convocatoria, Vacante, ModalidadAdmision


class ModeloPersonaTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('admin_test', password='Test123!')
        self.programa = ProgramaEstudio.objects.create(codigo='PR1', nombre='Prueba', duracion='3 años')
        self.persona = Persona.objects.create(
            numero_documento='70000001', nombres='Juan', apellido_paterno='Perez',
            apellido_materno='Lopez', fecha_nacimiento='2000-01-01', sexo='MASCULINO',
            telefono='999999999', correo='juan@test.com', programa_interes=self.programa
        )

    def test_nombre_completo(self):
        self.assertEqual(self.persona.nombre_completo, 'Juan Perez Lopez')

    def test_edad(self):
        self.assertIsNotNone(self.persona.edad)

    def test_str(self):
        self.assertIn('Perez', str(self.persona))


class VistaSeguridadTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_redireccion_login(self):
        response = self.client.get(reverse('admision:dashboard'))
        self.assertEqual(response.status_code, 302)

    def test_dashboard_con_login(self):
        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('admision:dashboard'))
        self.assertEqual(response.status_code, 200)