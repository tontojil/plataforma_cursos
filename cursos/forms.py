from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import Group, Permission, User

from .models import Curso, Estudiante, Inscripcion, Instructor


# Formulario de inicio de sesion con estilos propios del sitio
class FormularioLogin(AuthenticationForm):
    username = forms.CharField(
        label='Nombre de usuario',
        widget=forms.TextInput(attrs={
            'class': 'campo',
            'placeholder': 'Ingresa tu usuario',
            'autofocus': True,
        }),
    )
    password = forms.CharField(
        label='Contrasena',
        widget=forms.PasswordInput(attrs={
            'class': 'campo',
            'placeholder': 'Ingresa tu contrasena',
        }),
    )


# Formulario de registro de nuevas cuentas de usuario
class FormularioRegistro(UserCreationForm):
    email = forms.EmailField(
        required=True,
        label='Correo electronico',
        widget=forms.EmailInput(attrs={
            'class': 'campo',
            'placeholder': 'correo@ejemplo.cl',
        }),
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            'username': 'Nombre de usuario',
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'email': 'correo@ejemplo.cl',
            'password1': 'Contrasena segura',
            'password2': 'Repite la contrasena',
        }
        for nombre, campo in self.fields.items():
            campo.widget.attrs['class'] = 'campo'
            if nombre in placeholders:
                campo.widget.attrs['placeholder'] = placeholders[nombre]


# Formulario para administrar grupos, permisos y usuarios asignados
class FormularioGrupo(forms.ModelForm):
    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.select_related('content_type').filter(
            content_type__app_label__in=['cursos', 'auth']
        ).order_by('content_type__app_label', 'content_type__model', 'codename'),
        required=False,
        label='Permisos asignados al grupo',
        widget=forms.CheckboxSelectMultiple,
    )
    usuarios = forms.ModelMultipleChoiceField(
        queryset=User.objects.all().order_by('username'),
        required=False,
        label='Usuarios pertenecientes al grupo',
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Group
        fields = ['name', 'permissions']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'campo',
                'placeholder': 'Nombre del grupo (ej: Docentes, Lectores)',
                'maxlength': '150',
            }),
        }
        labels = {
            'name': 'Nombre del grupo',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['permissions'].queryset = (
            Permission.objects.select_related('content_type')
            .filter(content_type__app_label__in=['cursos', 'auth'])
            .order_by('content_type__app_label', 'content_type__model', 'codename')
        )
        self.fields['usuarios'].queryset = User.objects.all().order_by('username')
        if self.instance.pk:
            self.fields['usuarios'].initial = self.instance.user_set.all()

    def save(self, commit=True):
        grupo = super().save(commit=commit)
        if commit:
            grupo.user_set.set(self.cleaned_data['usuarios'])
        return grupo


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
