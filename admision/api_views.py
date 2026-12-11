"""
Vistas de la API REST (RF-G15)
"""
from rest_framework import viewsets, permissions
from .models import Persona, Postulacion
from .serializers import PersonaSerializer, PostulacionSerializer


class PersonaViewSet(viewsets.ModelViewSet):
    """
    API endpoint para gestionar personas/interesados.
    Permite operaciones CRUD completas.
    """
    queryset = Persona.objects.all().select_related('programa_interes', 'responsable')
    serializer_class = PersonaSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['nombres', 'apellido_paterno', 'numero_documento', 'correo']
    filterset_fields = ['estado', 'canal', 'programa_interes']


class PostulacionViewSet(viewsets.ModelViewSet):
    """
    API endpoint para gestionar postulaciones.
    Permite operaciones CRUD completas.
    """
    queryset = Postulacion.objects.all().select_related(
        'persona', 'vacante__programa', 'vacante__convocatoria', 'modalidad'
    )
    serializer_class = PostulacionSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ['codigo_postulacion', 'persona__nombres', 'persona__apellido_paterno']
    filterset_fields = ['estado', 'vacante__convocatoria', 'vacante__programa']