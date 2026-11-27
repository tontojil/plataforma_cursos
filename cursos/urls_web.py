from django.urls import path
from . import views

# URLs del CRUD web con CBV, separadas de la API REST.
# Se montan bajo /panel/ desde motor_django/urls.py
urlpatterns = [
    # Instructores
    path('instructores/', views.InstructorListView.as_view(), name='web_instructor_list'),
    path('instructores/<int:pk>/', views.InstructorDetailView.as_view(), name='web_instructor_detail'),
    path('instructores/crear/', views.InstructorCreateView.as_view(), name='web_instructor_create'),
    path('instructores/<int:pk>/editar/', views.InstructorUpdateView.as_view(), name='web_instructor_update'),
    path('instructores/<int:pk>/eliminar/', views.InstructorDeleteView.as_view(), name='web_instructor_delete'),
    path('instructores/<int:pk>/estado/', views.InstructorEstadoView.as_view(), name='web_instructor_estado'),

    # Cursos
    path('cursos/', views.CursoListView.as_view(), name='web_curso_list'),
    path('cursos/<int:pk>/', views.CursoDetailView.as_view(), name='web_curso_detail'),
    path('cursos/crear/', views.CursoCreateView.as_view(), name='web_curso_create'),
    path('cursos/<int:pk>/editar/', views.CursoUpdateView.as_view(), name='web_curso_update'),
    path('cursos/<int:pk>/eliminar/', views.CursoDeleteView.as_view(), name='web_curso_delete'),
    path('cursos/<int:pk>/estado/', views.CursoEstadoView.as_view(), name='web_curso_estado'),

    # Estudiantes
    path('estudiantes/', views.EstudianteListView.as_view(), name='web_estudiante_list'),
    path('estudiantes/<int:pk>/', views.EstudianteDetailView.as_view(), name='web_estudiante_detail'),
    path('estudiantes/crear/', views.EstudianteCreateView.as_view(), name='web_estudiante_create'),
    path('estudiantes/<int:pk>/editar/', views.EstudianteUpdateView.as_view(), name='web_estudiante_update'),
    path('estudiantes/<int:pk>/eliminar/', views.EstudianteDeleteView.as_view(), name='web_estudiante_delete'),
    path('estudiantes/<int:pk>/estado/', views.EstudianteEstadoView.as_view(), name='web_estudiante_estado'),

    # Inscripciones
    path('inscripciones/', views.InscripcionListView.as_view(), name='web_inscripcion_list'),
    path('inscripciones/<int:pk>/', views.InscripcionDetailView.as_view(), name='web_inscripcion_detail'),
    path('inscripciones/crear/', views.InscripcionCreateView.as_view(), name='web_inscripcion_create'),
    path('inscripciones/<int:pk>/editar/', views.InscripcionUpdateView.as_view(), name='web_inscripcion_update'),
    path('inscripciones/<int:pk>/eliminar/', views.InscripcionDeleteView.as_view(), name='web_inscripcion_delete'),
    path('inscripciones/<int:pk>/estado/', views.InscripcionEstadoView.as_view(), name='web_inscripcion_estado'),
]
