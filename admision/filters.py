import django_filters
from .models import Persona, Postulacion, ProgramaEstudio, Convocatoria


class PersonaFilter(django_filters.FilterSet):
    busqueda = django_filters.CharFilter(field_name='nombres', lookup_expr='icontains', label='Buscar nombre')
    fecha_desde = django_filters.DateFilter(field_name='fecha_registro', lookup_expr='gte')
    fecha_hasta = django_filters.DateFilter(field_name='fecha_registro', lookup_expr='lte')

    class Meta:
        model = Persona
        fields = ['estado', 'canal', 'programa_interes', 'sexo']


class PostulacionFilter(django_filters.FilterSet):
    busqueda = django_filters.CharFilter(field_name='codigo_postulacion', lookup_expr='icontains')

    class Meta:
        model = Postulacion
        fields = ['estado', 'modalidad', 'vacante__convocatoria']