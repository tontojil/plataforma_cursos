from django.contrib import admin
from django.urls import path, include
from cursos import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.bienvenida, name='bienvenida'),
    # API REST de la Eva 2, se mantiene intacta
    path('cursos/', include('cursos.urls')),
    # CRUD web con CBV de la Eva 3
    path('panel/', include('cursos.urls_web')),
]

# Pagina personalizada para el error 404
handler404 = 'cursos.views.error_404'
