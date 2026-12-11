from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.contrib.auth.models import Group
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView
from drf_yasg.utils import swagger_auto_schema
from rest_framework import viewsets

from .forms import (
    CursoEstadoForm,
    CursoForm,
    EstudianteEstadoForm,
    EstudianteForm,
    FormularioGrupo,
    FormularioLogin,
    FormularioRegistro,
    InscripcionEstadoForm,
    InscripcionForm,
    InstructorEstadoForm,
    InstructorForm,
)
from .models import Curso, Estudiante, Inscripcion, Instructor
from .serializer import (
    CursoSerializer,
    EstudianteSerializer,
    InscripcionSerializer,
    InstructorSerializer,
)


# ---------------- Vistas publicas y paginas de error ----------------

# Renderizado de pagina de bienvenida
def bienvenida(request):
    visitas_inicio = request.session.get('visitas_inicio', 0) + 1
    request.session['visitas_inicio'] = visitas_inicio

    grupos_usuario = []
    if request.user.is_authenticated:
        grupos_usuario = list(request.user.groups.values_list('name', flat=True))

    contexto = {
        'nombre_proyecto': 'Plataforma de Cursos Online',
        'descripcion': 'Plataforma para publicar cursos en linea y llevar el registro de sus estudiantes.',
        'visitas_inicio': visitas_inicio,
        'grupos_usuario': grupos_usuario,
        'mensaje_bienvenida': request.session.get('mensaje_bienvenida', ''),
    }
    return render(request, 'bienvenida.html', contexto)


# Pagina personalizada para el error 404
def error_404(request, exception):
    return render(request, '404.html', status=404)


# Pagina personalizada para el error 403 (acceso denegado por permisos insuficientes)
def error_403(request, exception=None):
    grupos_usuario = []
    if request.user.is_authenticated:
        grupos_usuario = list(request.user.groups.values_list('name', flat=True))
    return render(
        request,
        '403.html',
        {'grupos_usuario': grupos_usuario},
        status=403,
    )


# ---------------- Autenticacion y gestion de sesiones ----------------

# Inicio de sesion mediante sesiones de Django
class IniciarSesionView(auth_views.LoginView):
    template_name = 'registration/login.html'
    authentication_form = FormularioLogin
    redirect_authenticated_user = True

    def form_valid(self, form):
        respuesta = super().form_valid(form)
        self.request.session['mensaje_bienvenida'] = (
            f'Bienvenido, {self.request.user.username}. Sesion activa mediante Django.'
        )
        self.request.session['ultimo_login'] = timezone.now().strftime('%d-%m-%Y %H:%M:%S')
        self.request.session['visitas_sesion'] = 0
        messages.success(
            self.request,
            f'Inicio de sesion exitoso. Bienvenido, {self.request.user.username}.',
        )
        return respuesta


# Cierre de sesion seguro (POST con CSRF) y limpieza de sesion
class CerrarSesionView(auth_views.LogoutView):
    next_page = reverse_lazy('login')

    def dispatch(self, request, *args, **kwargs):
        nombre = request.user.username if request.user.is_authenticated else None
        respuesta = super().dispatch(request, *args, **kwargs)
        if nombre:
            messages.info(
                request,
                f'Has cerrado la sesion de "{nombre}" correctamente.',
            )
        return respuesta


# Registro de nuevos usuarios (sin permisos administrativos por defecto)
def registro(request):
    if request.user.is_authenticated:
        return redirect('bienvenida')

    if request.method == 'POST':
        form = FormularioRegistro(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            request.session['mensaje_bienvenida'] = (
                f'Cuenta creada para {usuario.username}. Sesion iniciada.'
            )
            request.session['ultimo_login'] = timezone.now().strftime('%d-%m-%Y %H:%M:%S')
            request.session['visitas_sesion'] = 0
            messages.success(request, 'Registro exitoso. Sesion iniciada correctamente.')
            return redirect('bienvenida')
        messages.error(request, 'Revisa los datos del formulario para completar el registro.')
    else:
        form = FormularioRegistro()

    return render(request, 'registration/registro.html', {'form': form})


# Vista protegida con @login_required para inspeccionar el estado de la sesion activa
@login_required
def mi_sesion(request):
    visitas = request.session.get('visitas_sesion', 0) + 1
    request.session['visitas_sesion'] = visitas

    clave_sesion = request.session.session_key or ''
    clave_enmascarada = (
        f'{clave_sesion[:6]}...{clave_sesion[-4:]}'
        if len(clave_sesion) > 10
        else clave_sesion
    )
    grupos = list(request.user.groups.all())
    permisos = sorted(request.user.get_all_permissions())

    contexto = {
        'visitas_sesion': visitas,
        'ultimo_login': request.session.get('ultimo_login', 'Sesion activa'),
        'mensaje_bienvenida': request.session.get('mensaje_bienvenida', 'Sesion verificada.'),
        'clave_enmascarada': clave_enmascarada,
        'duracion_sesion': settings.SESSION_COOKIE_AGE,
        'expira_al_cerrar': settings.SESSION_EXPIRE_AT_BROWSER_CLOSE,
        'grupos': grupos,
        'permisos': permisos,
    }
    return render(request, 'sesion_info.html', contexto)


# ---------------- API REST con documentacion OpenAPI (drf-yasg) ----------------

@method_decorator(
    name='list',
    decorator=swagger_auto_schema(
        tags=['Instructores'],
        operation_summary='Listar instructores',
        operation_description='Retorna el listado completo de instructores registrados en la plataforma.',
    ),
)
@method_decorator(
    name='retrieve',
    decorator=swagger_auto_schema(
        tags=['Instructores'],
        operation_summary='Obtener detalle de un instructor',
        operation_description='Retorna los datos de un instructor especifico segun su ID.',
    ),
)
@method_decorator(
    name='create',
    decorator=swagger_auto_schema(
        tags=['Instructores'],
        operation_summary='Crear instructor',
        operation_description='Registra un nuevo instructor. Requiere autenticacion y permiso cursos.add_instructor.',
    ),
)
@method_decorator(
    name='update',
    decorator=swagger_auto_schema(
        tags=['Instructores'],
        operation_summary='Actualizar instructor (completo)',
        operation_description='Reemplaza los datos de un instructor existente. Requiere permiso cursos.change_instructor.',
    ),
)
@method_decorator(
    name='partial_update',
    decorator=swagger_auto_schema(
        tags=['Instructores'],
        operation_summary='Actualizar instructor (parcial)',
        operation_description='Modifica parcialmente los campos de un instructor. Requiere permiso cursos.change_instructor.',
    ),
)
@method_decorator(
    name='destroy',
    decorator=swagger_auto_schema(
        tags=['Instructores'],
        operation_summary='Eliminar instructor',
        operation_description='Elimina un instructor por ID. Requiere permiso cursos.delete_instructor.',
    ),
)
class InstructorViewSet(viewsets.ModelViewSet):
    queryset = Instructor.objects.all()
    serializer_class = InstructorSerializer


@method_decorator(
    name='list',
    decorator=swagger_auto_schema(
        tags=['Cursos'],
        operation_summary='Listar cursos',
        operation_description='Retorna el catalogo completo de cursos publicados en la plataforma.',
    ),
)
@method_decorator(
    name='retrieve',
    decorator=swagger_auto_schema(
        tags=['Cursos'],
        operation_summary='Obtener detalle de un curso',
        operation_description='Retorna la informacion detallada de un curso segun su ID.',
    ),
)
@method_decorator(
    name='create',
    decorator=swagger_auto_schema(
        tags=['Cursos'],
        operation_summary='Crear curso',
        operation_description='Publica un nuevo curso asociado a un instructor. Requiere permiso cursos.add_curso.',
    ),
)
@method_decorator(
    name='update',
    decorator=swagger_auto_schema(
        tags=['Cursos'],
        operation_summary='Actualizar curso (completo)',
        operation_description='Actualiza todos los campos de un curso existente. Requiere permiso cursos.change_curso.',
    ),
)
@method_decorator(
    name='partial_update',
    decorator=swagger_auto_schema(
        tags=['Cursos'],
        operation_summary='Actualizar curso (parcial)',
        operation_description='Modifica parcialmente un curso existente. Requiere permiso cursos.change_curso.',
    ),
)
@method_decorator(
    name='destroy',
    decorator=swagger_auto_schema(
        tags=['Cursos'],
        operation_summary='Eliminar curso',
        operation_description='Elimina un curso segun su ID. Requiere permiso cursos.delete_curso.',
    ),
)
class CursoViewSet(viewsets.ModelViewSet):
    queryset = Curso.objects.all()
    serializer_class = CursoSerializer


@method_decorator(
    name='list',
    decorator=swagger_auto_schema(
        tags=['Estudiantes'],
        operation_summary='Listar estudiantes',
        operation_description='Retorna el listado completo de estudiantes registrados.',
    ),
)
@method_decorator(
    name='retrieve',
    decorator=swagger_auto_schema(
        tags=['Estudiantes'],
        operation_summary='Obtener detalle de un estudiante',
        operation_description='Retorna los datos de un estudiante especifico segun su ID.',
    ),
)
@method_decorator(
    name='create',
    decorator=swagger_auto_schema(
        tags=['Estudiantes'],
        operation_summary='Crear estudiante',
        operation_description='Registra un nuevo estudiante. Requiere permiso cursos.add_estudiante.',
    ),
)
@method_decorator(
    name='update',
    decorator=swagger_auto_schema(
        tags=['Estudiantes'],
        operation_summary='Actualizar estudiante (completo)',
        operation_description='Actualiza todos los datos de un estudiante. Requiere permiso cursos.change_estudiante.',
    ),
)
@method_decorator(
    name='partial_update',
    decorator=swagger_auto_schema(
        tags=['Estudiantes'],
        operation_summary='Actualizar estudiante (parcial)',
        operation_description='Modifica parcialmente los datos de un estudiante. Requiere permiso cursos.change_estudiante.',
    ),
)
@method_decorator(
    name='destroy',
    decorator=swagger_auto_schema(
        tags=['Estudiantes'],
        operation_summary='Eliminar estudiante',
        operation_description='Elimina un estudiante segun su ID. Requiere permiso cursos.delete_estudiante.',
    ),
)
class EstudianteViewSet(viewsets.ModelViewSet):
    queryset = Estudiante.objects.all()
    serializer_class = EstudianteSerializer


@method_decorator(
    name='list',
    decorator=swagger_auto_schema(
        tags=['Inscripciones'],
        operation_summary='Listar inscripciones',
        operation_description='Retorna todas las inscripciones de estudiantes en cursos.',
    ),
)
@method_decorator(
    name='retrieve',
    decorator=swagger_auto_schema(
        tags=['Inscripciones'],
        operation_summary='Obtener detalle de una inscripcion',
        operation_description='Retorna el detalle de una inscripcion segun su ID.',
    ),
)
@method_decorator(
    name='create',
    decorator=swagger_auto_schema(
        tags=['Inscripciones'],
        operation_summary='Crear inscripcion',
        operation_description='Inscribe a un estudiante en un curso. Requiere permiso cursos.add_inscripcion.',
    ),
)
@method_decorator(
    name='update',
    decorator=swagger_auto_schema(
        tags=['Inscripciones'],
        operation_summary='Actualizar inscripcion (completo)',
        operation_description='Actualiza una inscripcion existente. Requiere permiso cursos.change_inscripcion.',
    ),
)
@method_decorator(
    name='partial_update',
    decorator=swagger_auto_schema(
        tags=['Inscripciones'],
        operation_summary='Actualizar inscripcion (parcial)',
        operation_description='Modifica parcialmente el estado o nota de una inscripcion. Requiere permiso cursos.change_inscripcion.',
    ),
)
@method_decorator(
    name='destroy',
    decorator=swagger_auto_schema(
        tags=['Inscripciones'],
        operation_summary='Eliminar inscripcion',
        operation_description='Elimina una inscripcion por ID. Requiere permiso cursos.delete_inscripcion.',
    ),
)
class InscripcionViewSet(viewsets.ModelViewSet):
    queryset = Inscripcion.objects.all()
    serializer_class = InscripcionSerializer


# ---------------- Administracion web de Grupos y Permisos ----------------

# Mixin reutilizable para proteger el CRUD de grupos
class GrupoBaseMixin(LoginRequiredMixin, PermissionRequiredMixin):
    model = Group
    context_object_name = 'grupo'


# Lista los grupos con sus permisos y usuarios
class GrupoListView(GrupoBaseMixin, ListView):
    permission_required = 'auth.view_group'
    template_name = 'grupo_list.html'
    context_object_name = 'grupos'
    queryset = Group.objects.prefetch_related('permissions', 'user_set').order_by('name')


# Muestra el detalle de un grupo con usuarios y permisos asignados
class GrupoDetailView(GrupoBaseMixin, DetailView):
    permission_required = 'auth.view_group'
    template_name = 'grupo_detail.html'
    queryset = Group.objects.prefetch_related(
        'permissions__content_type',
        'user_set',
    )


# Crea un grupo asignando permisos y usuarios
class GrupoCreateView(GrupoBaseMixin, CreateView):
    permission_required = 'auth.add_group'
    form_class = FormularioGrupo
    template_name = 'grupo_form.html'
    success_url = reverse_lazy('web_grupo_list')


# Edita permisos y usuarios de un grupo existente
class GrupoUpdateView(GrupoBaseMixin, UpdateView):
    permission_required = 'auth.change_group'
    form_class = FormularioGrupo
    template_name = 'grupo_form.html'
    success_url = reverse_lazy('web_grupo_list')


# Elimina un grupo con confirmacion previa
class GrupoDeleteView(GrupoBaseMixin, DeleteView):
    permission_required = 'auth.delete_group'
    template_name = 'grupo_confirm_delete.html'
    success_url = reverse_lazy('web_grupo_list')


# ---------------- CRUD web con CBV protegido: Instructores ----------------

# Lista todos los instructores
class InstructorListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'cursos.view_instructor'
    model = Instructor
    template_name = 'instructor_list.html'
    context_object_name = 'instructores'


# Muestra el detalle de un instructor
class InstructorDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'cursos.view_instructor'
    model = Instructor
    template_name = 'instructor_detail.html'
    context_object_name = 'instructor'


# Crea un instructor con formulario web
class InstructorCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'cursos.add_instructor'
    model = Instructor
    form_class = InstructorForm
    template_name = 'instructor_form.html'
    success_url = reverse_lazy('web_instructor_list')


# Edita un instructor existente
class InstructorUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_instructor'
    model = Instructor
    form_class = InstructorForm
    template_name = 'instructor_form.html'
    success_url = reverse_lazy('web_instructor_list')


# Elimina un instructor con confirmacion previa
class InstructorDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'cursos.delete_instructor'
    model = Instructor
    template_name = 'instructor_confirm_delete.html'
    context_object_name = 'instructor'
    success_url = reverse_lazy('web_instructor_list')


# ---------------- CRUD web con CBV protegido: Cursos ----------------

# Lista todos los cursos
class CursoListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'cursos.view_curso'
    model = Curso
    template_name = 'curso_list.html'
    context_object_name = 'cursos'


# Muestra el detalle de un curso
class CursoDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'cursos.view_curso'
    model = Curso
    template_name = 'curso_detail.html'
    context_object_name = 'curso'


# Crea un curso con formulario web
class CursoCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'cursos.add_curso'
    model = Curso
    form_class = CursoForm
    template_name = 'curso_form.html'
    success_url = reverse_lazy('web_curso_list')


# Edita un curso existente
class CursoUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_curso'
    model = Curso
    form_class = CursoForm
    template_name = 'curso_form.html'
    success_url = reverse_lazy('web_curso_list')


# Elimina un curso con confirmacion previa
class CursoDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'cursos.delete_curso'
    model = Curso
    template_name = 'curso_confirm_delete.html'
    context_object_name = 'curso'
    success_url = reverse_lazy('web_curso_list')


# ---------------- CRUD web con CBV protegido: Estudiantes ----------------

# Lista todos los estudiantes
class EstudianteListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'cursos.view_estudiante'
    model = Estudiante
    template_name = 'estudiante_list.html'
    context_object_name = 'estudiantes'


# Muestra el detalle de un estudiante
class EstudianteDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'cursos.view_estudiante'
    model = Estudiante
    template_name = 'estudiante_detail.html'
    context_object_name = 'estudiante'


# Crea un estudiante con formulario web
class EstudianteCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'cursos.add_estudiante'
    model = Estudiante
    form_class = EstudianteForm
    template_name = 'estudiante_form.html'
    success_url = reverse_lazy('web_estudiante_list')


# Edita un estudiante existente
class EstudianteUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_estudiante'
    model = Estudiante
    form_class = EstudianteForm
    template_name = 'estudiante_form.html'
    success_url = reverse_lazy('web_estudiante_list')


# Elimina un estudiante con confirmacion previa
class EstudianteDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'cursos.delete_estudiante'
    model = Estudiante
    template_name = 'estudiante_confirm_delete.html'
    context_object_name = 'estudiante'
    success_url = reverse_lazy('web_estudiante_list')


# ---------------- CRUD web con CBV protegido: Inscripciones ----------------

# Lista todas las inscripciones
class InscripcionListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    permission_required = 'cursos.view_inscripcion'
    model = Inscripcion
    template_name = 'inscripcion_list.html'
    context_object_name = 'inscripciones'


# Muestra el detalle de una inscripcion
class InscripcionDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    permission_required = 'cursos.view_inscripcion'
    model = Inscripcion
    template_name = 'inscripcion_detail.html'
    context_object_name = 'inscripcion'


# Crea una inscripcion con formulario web
class InscripcionCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    permission_required = 'cursos.add_inscripcion'
    model = Inscripcion
    form_class = InscripcionForm
    template_name = 'inscripcion_form.html'
    success_url = reverse_lazy('web_inscripcion_list')


# Edita una inscripcion existente
class InscripcionUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_inscripcion'
    model = Inscripcion
    form_class = InscripcionForm
    template_name = 'inscripcion_form.html'
    success_url = reverse_lazy('web_inscripcion_list')


# Elimina una inscripcion con confirmacion previa
class InscripcionDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    permission_required = 'cursos.delete_inscripcion'
    model = Inscripcion
    template_name = 'inscripcion_confirm_delete.html'
    context_object_name = 'inscripcion'
    success_url = reverse_lazy('web_inscripcion_list')


# ---------------- Borrado logico protegido con permisos ----------------

# Deshabilita o habilita un instructor sin borrarlo de la base
class InstructorEstadoView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_instructor'
    model = Instructor
    form_class = InstructorEstadoForm

    def post(self, request, *args, **kwargs):
        instructor = self.get_object()
        instructor.habilitado = not instructor.habilitado
        instructor.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/instructores/'))


# Deshabilita o habilita un curso sin borrarlo
class CursoEstadoView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_curso'
    model = Curso
    form_class = CursoEstadoForm

    def post(self, request, *args, **kwargs):
        curso = self.get_object()
        curso.habilitado = not curso.habilitado
        curso.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/cursos/'))


# Deshabilita o habilita un estudiante sin borrarlo
class EstudianteEstadoView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_estudiante'
    model = Estudiante
    form_class = EstudianteEstadoForm

    def post(self, request, *args, **kwargs):
        estudiante = self.get_object()
        estudiante.habilitado = not estudiante.habilitado
        estudiante.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/estudiantes/'))


# Deshabilita o habilita una inscripcion sin borrarla
class InscripcionEstadoView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    permission_required = 'cursos.change_inscripcion'
    model = Inscripcion
    form_class = InscripcionEstadoForm

    def post(self, request, *args, **kwargs):
        inscripcion = self.get_object()
        inscripcion.habilitado = not inscripcion.habilitado
        inscripcion.save()
        return redirect(request.META.get('HTTP_REFERER', '/panel/inscripciones/'))
