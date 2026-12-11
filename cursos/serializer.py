from rest_framework import serializers
from .models import Curso, Estudiante, Inscripcion, Instructor


# Convierte instructores a JSON y viceversa
class InstructorSerializer(serializers.ModelSerializer):
    """Serializador completo para la entidad Instructor."""

    class Meta:
        model = Instructor
        fields = '__all__'


# Convierte cursos a JSON y viceversa
class CursoSerializer(serializers.ModelSerializer):
    """Serializador completo para la entidad Curso."""

    class Meta:
        model = Curso
        fields = '__all__'


# Convierte estudiantes a JSON y viceversa
class EstudianteSerializer(serializers.ModelSerializer):
    """Serializador completo para la entidad Estudiante."""

    class Meta:
        model = Estudiante
        fields = '__all__'


# Convierte inscripciones a JSON y viceversa
class InscripcionSerializer(serializers.ModelSerializer):
    """Serializador completo para la entidad Inscripcion."""

    class Meta:
        model = Inscripcion
        fields = '__all__'
