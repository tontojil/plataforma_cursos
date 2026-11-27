from django import forms
from .models import Instructor, Curso, Estudiante, Inscripcion


# Formulario web para crear y editar instructores
class InstructorForm(forms.ModelForm):
    class Meta:
        model = Instructor
        # Campos expuestos al usuario, no se expone el id
        fields = ['nombre', 'email', 'especialidad']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'campo',
                'placeholder': 'Nombre completo',
                'maxlength': '100',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'campo',
                'placeholder': 'correo@ejemplo.cl',
            }),
            'especialidad': forms.TextInput(attrs={
                'class': 'campo',
                'placeholder': 'Especialidad del instructor',
                'maxlength': '100',
            }),
        }
        labels = {
            'nombre': 'Nombre del instructor',
            'email': 'Correo electronico',
            'especialidad': 'Especialidad',
        }


# Formulario web para crear y editar cursos
class CursoForm(forms.ModelForm):
    # Texto guia en el selector de instructor, como en clases
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['instructor'].empty_label = '-- Selecciona un instructor --'

    class Meta:
        model = Curso
        # fecha_creacion es automatica, no se pide al usuario
        fields = ['titulo', 'descripcion', 'duracion_horas', 'precio', 'instructor']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'campo',
                'placeholder': 'Titulo del curso',
                'maxlength': '150',
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'campo campo-texto',
                'placeholder': 'Contenido y objetivos del curso',
                'rows': 4,
            }),
            'duracion_horas': forms.NumberInput(attrs={
                'class': 'campo',
                'placeholder': 'Cantidad de horas',
                'min': '1',
                'max': '1000',
            }),
            'precio': forms.NumberInput(attrs={
                'class': 'campo',
                'placeholder': 'Precio en pesos',
                'min': '0',
                'step': '0.01',
            }),
            'instructor': forms.Select(attrs={
                'class': 'campo',
            }),
        }
        labels = {
            'titulo': 'Titulo del curso',
            'descripcion': 'Descripcion',
            'duracion_horas': 'Duracion (horas)',
            'precio': 'Precio',
            'instructor': 'Instructor',
        }


# Formulario web para crear y editar estudiantes
class EstudianteForm(forms.ModelForm):
    class Meta:
        model = Estudiante
        # fecha_registro es automatica, no se pide al usuario
        fields = ['nombre', 'email']
        widgets = {
            'nombre': forms.TextInput(attrs={
                'class': 'campo',
                'placeholder': 'Nombre completo',
                'maxlength': '100',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'campo',
                'placeholder': 'correo@ejemplo.cl',
            }),
        }
        labels = {
            'nombre': 'Nombre del estudiante',
            'email': 'Correo electronico',
        }


# Formulario web para crear y editar inscripciones
class InscripcionForm(forms.ModelForm):
    # Texto guia en los selectores, como en clases
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['estudiante'].empty_label = '-- Selecciona un estudiante --'
        self.fields['curso'].empty_label = '-- Selecciona un curso --'

    class Meta:
        model = Inscripcion
        # fecha_inscripcion es automatica, no se pide al usuario
        fields = ['estudiante', 'curso', 'estado', 'nota_final']
        widgets = {
            'estudiante': forms.Select(attrs={
                'class': 'campo',
            }),
            'curso': forms.Select(attrs={
                'class': 'campo',
            }),
            'estado': forms.Select(attrs={
                'class': 'campo',
            }),
            'nota_final': forms.NumberInput(attrs={
                'class': 'campo',
                'placeholder': 'Nota de 1.0 a 7.0',
                'min': '1.0',
                'max': '7.0',
                'step': '0.1',
            }),
        }
        labels = {
            'estudiante': 'Estudiante',
            'curso': 'Curso',
            'estado': 'Estado',
            'nota_final': 'Nota final (opcional)',
        }


# Borrado logico: solo cambia el campo habilitado, como en clases
class InstructorEstadoForm(forms.ModelForm):
    class Meta:
        model = Instructor
        fields = ['habilitado']


# Borrado logico de cursos
class CursoEstadoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = ['habilitado']


# Borrado logico de estudiantes
class EstudianteEstadoForm(forms.ModelForm):
    class Meta:
        model = Estudiante
        fields = ['habilitado']


# Borrado logico de inscripciones
class InscripcionEstadoForm(forms.ModelForm):
    class Meta:
        model = Inscripcion
        fields = ['habilitado']
