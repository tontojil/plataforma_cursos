from django.contrib import admin
from django.urls import include, path, re_path
from drf_yasg import openapi
from drf_yasg.views import get_schema_view
from rest_framework import permissions

from cursos import views

# Esquema OpenAPI generado automaticamente con drf-yasg para Swagger y ReDoc
vista_esquema = get_schema_view(
    openapi.Info(
        title='API Plataforma de Cursos Online',
        default_version='v1.0.0',
        description=(
            'Documentacion OpenAPI de la Plataforma de Cursos Online. '
            'Expone operaciones CRUD completas sobre instructores, cursos, '
            'estudiantes e inscripciones, integradas con autenticacion por '
            'sesiones de Django y control de permisos por modelo.'
        ),
        terms_of_service='https://www.google.com/policies/terms/',
        contact=openapi.Contact(
            name='Pablo Aros',
            email='pablo.aros@plataforma-cursos.cl',
        ),
        license=openapi.License(name='Uso Academico - Evaluacion 4 Backend'),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.bienvenida, name='bienvenida'),

    # Autenticacion mediante sesiones de Django
    path('accounts/', include('django.contrib.auth.urls')),
    path('login/', views.IniciarSesionView.as_view(), name='login'),
    path('logout/', views.CerrarSesionView.as_view(), name='logout'),
    path('registro/', views.registro, name='registro'),

    # API REST (Eva 2) con autenticacion por sesion y permisos DRF
    path('cursos/', include('cursos.urls')),

    # CRUD web con CBV (Eva 3) + permisos, sesiones y grupos (Eva 4)
    path('panel/', include('cursos.urls_web')),

    # Documentacion automatica OpenAPI (Swagger y ReDoc)
    re_path(
        r'^swagger(?P<format>\.json|\.yaml)$',
        vista_esquema.without_ui(cache_timeout=0),
        name='schema-json',
    ),
    path(
        'swagger/',
        vista_esquema.with_ui('swagger', cache_timeout=0),
        name='schema-swagger-ui',
    ),
    path(
        'redoc/',
        vista_esquema.with_ui('redoc', cache_timeout=0),
        name='schema-redoc',
    ),
]

# Paginas personalizadas de error
handler404 = 'cursos.views.error_404'
handler403 = 'cursos.views.error_403'
