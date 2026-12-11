"""
Serializers para la API REST
"""
from rest_framework import serializers
from .models import Persona, Postulacion, ProgramaEstudio, Convocatoria, Vacante


class ProgramaEstudioSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProgramaEstudio
        fields = '__all__'


class ConvocatoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Convocatoria
        fields = '__all__'


class VacanteSerializer(serializers.ModelSerializer):
    programa = ProgramaEstudioSerializer(read_only=True)
    convocatoria = ConvocatoriaSerializer(read_only=True)
    
    class Meta:
        model = Vacante
        fields = '__all__'


class PersonaSerializer(serializers.ModelSerializer):
    nombre_completo = serializers.ReadOnlyField()
    edad = serializers.ReadOnlyField()
    programa_interes_nombre = serializers.CharField(source='programa_interes.nombre', read_only=True)
    
    class Meta:
        model = Persona
        fields = '__all__'


class PostulacionSerializer(serializers.ModelSerializer):
    persona_nombre = serializers.CharField(source='persona.nombre_completo', read_only=True)
    programa_nombre = serializers.CharField(source='vacante.programa.nombre', read_only=True)
    convocatoria_nombre = serializers.CharField(source='vacante.convocatoria.nombre', read_only=True)
    
    class Meta:
        model = Postulacion
        fields = '__all__'