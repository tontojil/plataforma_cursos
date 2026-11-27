from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from rest_framework import viewsets
from .models import Instructor
from .models import Curso
from .models import Estudiante
from .models import Inscripcion
from .serializer import InstructorSerializer
from .serializer import CursoSerializer
from .serializer import EstudianteSerializer
from .serializer import InscripcionSerializer
from .forms import InstructorForm, CursoForm, EstudianteForm, InscripcionForm
from .forms import InstructorEstadoForm, CursoEstadoForm, EstudianteEstadoForm, InscripcionEstadoForm


# Renderizado de pagina de bienvenida
def bienvenida(request):
    contexto = {
        'nombre_proyecto': 'Plataforma de Cursos Online',
        'descripcion': 'Plataforma para publicar cursos en linea y llevar el registro de sus estudiantes.',
    }
    return render(request, 'bienvenida.html', contexto)


# Pagina personalizada para el error 404
def error_404(request, exception):
    return render(request, '404.html', status=404)


# CRUD completo de instructores con GET, POST, PUT, PATCH y DELETE
class InstructorViewSet(viewsets.ModelViewSet):
    queryset = Instructor.objects.all()
    serializer_class = InstructorSerializer


# CRUD completo de cursos con GET, POST, PUT, PATCH y DELETE
class CursoViewSet(viewsets.ModelViewSet):
    queryset = Curso.objects.all()
    serializer_class = CursoSerializer


# CRUD completo de estudiantes con GET, POST, PUT, PATCH y DELETE
class EstudianteViewSet(viewsets.ModelViewSet):
    queryset = Estudiante.objects.all()
    serializer_class = EstudianteSerializer


# CRUD completo de inscripciones con GET, POST, PUT, PATCH y DELETE
class InscripcionViewSet(viewsets.ModelViewSet):
    queryset = Inscripcion.objects.all()
    serializer_class = InscripcionSerializer


# ---------------- CRUD web con CBV: Instructores ----------------

# Lista todos los instructores
class InstructorListView(ListView):
    model = Instructor
    template_name = 'instructor_list.html'
    context_object_name = 'instructores'


# Muestra el detalle de un instructor
class InstructorDetailView(DetailView):
    model = Instructor
    template_name = 'instructor_detail.html'
    context_object_name = 'instructor'


# Crea un instructor con formulario web
class InstructorCreateView(CreateView):
    model = Instructor
    form_class = InstructorForm
    template_name = 'instructor_form.html'
    success_url = reverse_lazy('web_instructor_list')


# Edita un instructor existente
class InstructorUpdateView(UpdateView):
    model = Instructor
    form_class = InstructorForm
    template_name = 'instructor_form.html'
    success_url = reverse_lazy('web_instructor_list')


# Elimina un instructor con confirmacion previa
class InstructorDeleteView(DeleteView):
    model = Instructor
    template_name = 'instructor_confirm_delete.html'
    context_object_name = 'instructor'
    success_url = reverse_lazy('web_instructor_list')


# ---------------- CRUD web con CBV: Cursos ----------------

# Lista todos los cursos
class CursoListView(ListView):
    model = Curso
    template_name = 'curso_list.html'
    context_object_name = 'cursos'


# Muestra el detalle de un curso
class CursoDetailView(DetailView):
    model = Curso
    template_name = 'curso_detail.html'
    context_object_name = 'curso'


# Crea un curso con formulario web
class CursoCreateView(CreateView):
    model = Curso
    form_class = CursoForm
    template_name = 'curso_form.html'
    success_url = reverse_lazy('web_curso_list')


# Edita un curso existente
class CursoUpdateView(UpdateView):
    model = Curso
    form_class = CursoForm
    template_name = 'curso_form.html'
    success_url = reverse_lazy('web_curso_list')


# Elimina un curso con confirmacion previa
class CursoDeleteView(DeleteView):
    model = Curso
    template_name = 'curso_confirm_delete.html'
    context_object_name = 'curso'
    success_url = reverse_lazy('web_curso_list')


# ---------------- CRUD web con CBV: Estudiantes ----------------

# Lista todos los estudiantes
class EstudianteListView(ListView):
    model = Estudiante
    template_name = 'estudiante_list.html'
    context_object_name = 'estudiantes'


# Muestra el detalle de un estudiante
class EstudianteDetailView(DetailView):
    model = Estudiante
    template_name = 'estudiante_detail.html'
    context_object_name = 'estudiante'


# Crea un estudiante con formulario web
class EstudianteCreateView(CreateView):
    model = Estudiante
    form_class = EstudianteForm
    template_name = 'estudiante_form.html'
    success_url = reverse_lazy('web_estudiante_list')


# Edita un estudiante existente
class EstudianteUpdateView(UpdateView):
    model = Estudiante
    form_class = EstudianteForm
    template_name = 'estudiante_form.html'
    success_url = reverse_lazy('web_estudiante_list')


# Elimina un estudiante con confirmacion previa
class EstudianteDeleteView(DeleteView):
    model = Estudiante
    template_name = 'estudiante_confirm_delete.html'
    context_object_name = 'estudiante'
    success_url = reverse_lazy('web_estudiante_list')


# ---------------- CRUD web con CBV: Inscripciones ----------------

# Lista todas las inscripciones
class InscripcionListView(ListView):
    model = Inscripcion
    template_name = 'inscripcion_list.html'
    context_object_name = 'inscripciones'


# Muestra el detalle de una inscripcion
class InscripcionDetailView(DetailView):
    model = Inscripcion
    template_name = 'inscripcion_detail.html'
    context_object_name = 'inscripcion'


# Crea una inscripcion con formulario web
class InscripcionCreateView(CreateView):
    model = Inscripcion
    form_class = InscripcionForm
    template_name = 'inscripcion_form.html'
    success_url = reverse_lazy('web_inscripcion_list')


# Edita una inscripcion existente
class InscripcionUpdateView(UpdateView):
    model = Inscripcion
    form_class = InscripcionForm
    template_name = 'inscripcion_form.html'
    success_url = reverse_lazy('web_inscripcion_list')


# Elimina una inscripcion con confirmacion previa
class InscripcionDeleteView(DeleteView):
    model = Inscripcion
    template_name = 'inscripcion_confirm_delete.html'
    context_object_name = 'inscripcion'
    success_url = reverse_lazy('web_inscripcion_list')


# ---------------- Borrado logico como en clases ----------------

# Deshabilita o habilita un instructor sin borrarlo de la base
class InstructorEstadoView(UpdateView):
    model = Instructor
    form_class = InstructorEstadoForm

    # Cambio directo del booleano y vuelta a la lista
    def post(self, request, *args, **kwargs):
        instructor = self.get_object()
        instructor.habilitado = not instructor.habilitado
        instructor.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/instructores/'))


# Deshabilita o habilita un curso sin borrarlo
class CursoEstadoView(UpdateView):
    model = Curso
    form_class = CursoEstadoForm

    def post(self, request, *args, **kwargs):
        curso = self.get_object()
        curso.habilitado = not curso.habilitado
        curso.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/cursos/'))


# Deshabilita o habilita un estudiante sin borrarlo
class EstudianteEstadoView(UpdateView):
    model = Estudiante
    form_class = EstudianteEstadoForm

    def post(self, request, *args, **kwargs):
        estudiante = self.get_object()
        estudiante.habilitado = not estudiante.habilitado
        estudiante.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/estudiantes/'))


# Deshabilita o habilita una inscripcion sin borrarla
class InscripcionEstadoView(UpdateView):
    model = Inscripcion
    form_class = InscripcionEstadoForm

    def post(self, request, *args, **kwargs):
        inscripcion = self.get_object()
        inscripcion.habilitado = not inscripcion.habilitado
        inscripcion.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/inscripciones/'))
