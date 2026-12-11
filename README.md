# Plataforma de Cursos Online - Evaluacion 4

Proyecto acumulativo de Programacion Backend con Python, Django y Django REST Framework.
Integra el proyecto base (Eva 1), el modelo de datos y API REST en MySQL (Eva 2), el CRUD web con vistas basadas en clases (Eva 3) y la capa completa de **Seguridad, Autenticacion, Sesiones, Permisos, Grupos y Documentacion OpenAPI con drf-yasg** (Eva 4).

## Funcionalidades implementadas

### Acumulativas (Eva 1, Eva 2 y Eva 3)
- Proyecto `motor_django` + aplicacion `cursos` totalmente operativos.
- Modelo relacional de 4 entidades con borrado logico (`habilitado`):
  - `Instructor` (nombre, email, especialidad, habilitado)
  - `Curso` (titulo, descripcion, duracion_horas, precio, instructor FK, fecha_creacion, habilitado)
  - `Estudiante` (nombre, email, fecha_registro, habilitado)
  - `Inscripcion` (estudiante FK, curso FK, fecha_inscripcion, estado, nota_final, habilitado; `unique_together` estudiante + curso)
- API REST completa con DRF (`ModelViewSet` + `DefaultRouter`) montada bajo `/cursos/`.
- CRUD web completo con 24 CBV (`ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView` y borrado logico `EstadoView`) bajo `/panel/` y formularios centralizados en `cursos/forms.py`.
- Paginas personalizadas de error `404.html` y `403.html`.

### Nuevas en Evaluacion 4
- **Autenticacion y sesiones de Django**:
  - Rutas `/login/`, `/logout/`, `/registro/` y `/accounts/` (`django.contrib.auth.urls`).
  - Cierre de sesion seguro por `POST` con token CSRF y limpieza de sesion.
  - Configuracion completa de sesiones en base de datos (`SESSION_ENGINE`, `SESSION_COOKIE_AGE = 3600`, `SESSION_EXPIRE_AT_BROWSER_CLOSE = True`, `SESSION_COOKIE_HTTPONLY = True`) y vista protegida `/panel/sesion/` (`@login_required`) que lee y actualiza variables en `request.session`.
- **Autorizacion basada en permisos**:
  - Todas las vistas CBV del panel web utilizan `LoginRequiredMixin` y `PermissionRequiredMixin` (en ese orden) con permisos CRUD especificos (`cursos.view_*`, `cursos.add_*`, `cursos.change_*`, `cursos.delete_*`).
  - Los usuarios no autenticados son redirigidos a `/login/?next=...` (`302`).
  - Los usuarios autenticados sin permiso suficiente reciben HTTP `403 Forbidden` con la pagina personalizada `403.html`.
  - Las plantillas muestran u ocultan botones segun `perms.cursos.*` y `perms.auth.*` como mejora visual adicional al control obligatorio en backend.
  - La API REST usa `SessionAuthentication`, `BasicAuthentication` y `DjangoModelPermissionsOrAnonReadOnly`.
- **Administracion de grupos y usuarios**:
  - Modulo web en `/panel/grupos/` (`GrupoListView`, `GrupoDetailView`, `GrupoCreateView`, `GrupoUpdateView`, `GrupoDeleteView`) protegido por `auth.*_group` con `FormularioGrupo` para asignar permisos y usuarios en un solo formulario.
  - Panel administrativo nativo de Django en `/admin/`.
  - Comando idempotente `python manage.py configurar_roles` que crea 3 perfiles diferenciados:
    - `Administradores`: CRUD completo en las 4 entidades + administracion de grupos.
    - `Docentes`: lectura en las 4 entidades + crear/editar `Curso` e `Inscripcion` (sin eliminar ni administrar grupos).
    - `Lectores`: solo lectura (`view_*`) en las 4 entidades.
- **Arquitectura de bases de datos separadas (`motor_django/routers.py`)**:
  - `default` (`plataforma_cursos_db`): entidades de negocio de la app `cursos`.
  - `usuarios` (`plataforma_usuarios_db`): `auth`, `sessions`, `contenttypes` y `admin`.
- **Seguridad y variables de entorno**:
  - `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` y credenciales MySQL completamente desacopladas mediante `python-decouple` en `.env`.
  - `.env` excluido del repositorio mediante `.gitignore`; se entrega `.env.example` como plantilla segura.
- **Documentacion OpenAPI con `drf-yasg`**:
  - Swagger UI interactivo en `/swagger/` (integrado con sesiones de Django).
  - ReDoc navegable en `/redoc/`.
  - Esquema OpenAPI en `/swagger.json` y `/swagger.yaml`.
  - Metadatos `openapi.Info`, etiquetas por recurso y descripciones por operacion mediante `@swagger_auto_schema`.
  - WhiteNoise configurado para servir estaticos de Swagger, ReDoc y Admin incluso con `DEBUG=False`.

## Requisitos

- Python 3.12 o superior
- MySQL 8.0 en ejecucion local (puerto 3306)
- Git

## Configuracion y ejecucion paso a paso

1. **Crear las bases de datos y el usuario en MySQL** ejecutando el script SQL como `root`:

```sql
SOURCE scripts/01_crear_base_datos.sql;
```

O desde terminal:

```bash
mysql -u root -p < scripts/01_crear_base_datos.sql
```

2. **Crear y activar el ambiente virtual**:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate
```

3. **Instalar dependencias**:

```powershell
pip install -r requirements.txt
```

4. **Configurar variables de entorno**:

Copia `.env.example` a `.env` y asigna una `SECRET_KEY` aleatoria y las credenciales de tu MySQL local:

```powershell
Copy-Item .env.example .env
```

5. **Aplicar migraciones en ambas bases de datos**:

```powershell
python manage.py migrate --database=default
python manage.py migrate --database=usuarios
```

6. **Recolectar archivos estaticos** (para Swagger, ReDoc y Admin con `DEBUG=False`):

```powershell
python manage.py collectstatic --noinput
```

7. **Crear grupos, permisos, usuarios de prueba y datos base**:

```powershell
python manage.py configurar_roles
```

8. **Iniciar el servidor**:

```powershell
python manage.py runserver
```

## Usuarios de prueba (creados por `configurar_roles`)

| Usuario | Contrasena | Grupo | Acceso |
| :--- | :--- | :--- | :--- |
| `admin` | `Admin2026!` | `Administradores` (Superusuario) | Acceso total: CRUD completo, grupos, permisos, Admin y API |
| `docente` | `Docente2026!` | `Docentes` | Lectura general + crear/editar cursos e inscripciones (`403` al eliminar o ver grupos) |
| `lector` | `Lector2026!` | `Lectores` | Solo lectura en el panel (`403` al crear, editar, eliminar o ver grupos) |

## Rutas principales

- Inicio: `http://127.0.0.1:8000/`
- Login: `http://127.0.0.1:8000/login/`
- Logout (POST): `http://127.0.0.1:8000/logout/`
- Registro: `http://127.0.0.1:8000/registro/`
- Mi sesion (protegida): `http://127.0.0.1:8000/panel/sesion/`
- Administracion de grupos y permisos: `http://127.0.0.1:8000/panel/grupos/`
- CRUD Web protegido:
  - `/panel/instructores/`
  - `/panel/cursos/`
  - `/panel/estudiantes/`
  - `/panel/inscripciones/`
- API REST:
  - `/cursos/instructores/`
  - `/cursos/cursos/`
  - `/cursos/estudiantes/`
  - `/cursos/inscripciones/`
- Documentacion OpenAPI:
  - Swagger UI: `http://127.0.0.1:8000/swagger/`
  - ReDoc: `http://127.0.0.1:8000/redoc/`
  - JSON / YAML: `http://127.0.0.1:8000/swagger.json` y `http://127.0.0.1:8000/swagger.yaml`
- Django Admin: `http://127.0.0.1:8000/admin/`

## Estructura del proyecto

```text
plataforma_cursos/
  manage.py
  requirements.txt
  README.md
  .env.example
  .gitignore
  sql.sql
  scripts/
    01_crear_base_datos.sql
  motor_django/
    __init__.py
    routers.py
    settings.py
    urls.py
  cursos/
    admin.py
    forms.py
    models.py
    serializer.py
    tests.py
    urls.py
    urls_web.py
    views.py
    management/commands/configurar_roles.py
    migrations/
    templates/
      base.html
      bienvenida.html
      403.html
      404.html
      sesion_info.html
      registration/login.html
      registration/registro.html
      grupo_*.html
      instructor_*.html
      curso_*.html
      estudiante_*.html
      inscripcion_*.html
```

## Evidencias (PDF)

El PDF de evidencias de la Evaluacion 4 incluye capturas con URL visible, pantalla completa y terminal del servidor con las peticiones HTTP y codigos de respuesta para:
1. Inicio de sesion exitoso (`/login/` -> `POST 302` -> `/`).
2. Cierre de sesion exitoso (`/logout/` -> `POST 302` -> `/login/`).
3. Acceso autorizado a recursos protegidos (`/panel/cursos/`, `/panel/sesion/` -> `GET 200`).
4. Acceso denegado por permisos insuficientes (usuario `lector` o `docente` intentando crear/eliminar/grupos -> `GET 403`).
5. Administracion de grupos (`/panel/grupos/` y `/admin/auth/group/`).
6. Administracion de permisos y asignacion de usuarios en grupos (`/panel/grupos/<pk>/editar/`).
7. Swagger operativo (`/swagger/` -> `GET 200` + ejecucion de endpoints).
8. ReDoc operativo (`/redoc/` -> `GET 200`).
