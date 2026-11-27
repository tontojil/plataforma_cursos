# Plataforma de Cursos Online - Eva 3

Proyecto de la Evaluacion 3 de Backend con Python, Django y Django REST Framework.
Continuacion de la Eva 2 con el mismo tema, hecho como en clases.

## Descripcion

Sobre la base de la Eva 2 (proyecto `motor_django` + app `cursos`
con modelo de datos, API REST, MySQL con `.env` y pagina de bienvenida)
se agrega el CRUD web completo con vistas basadas en clases (CBV) nativas de Django.

### Modelo de datos (Eva 2 + ajuste Eva 3)

- `Instructor`: nombre, email, especialidad, habilitado. Un instructor dicta varios cursos.
- `Curso`: titulo, descripcion, duracion_horas, precio, instructor (FK), fecha_creacion, habilitado.
- `Estudiante`: nombre, email, fecha_registro, habilitado.
- `Inscripcion`: estudiante (FK), curso (FK), fecha_inscripcion, estado, nota_final, habilitado.
  Un estudiante no se repite en el mismo curso (`unique_together`).
- El campo `habilitado` es el borrado logico del paso 20 del profe: permite
  deshabilitar sin borrar de MySQL. Migracion `0002_..._habilitado...`.
  El borrado fisico con `DeleteView` se mantiene porque lo exige la rubrica.

### CRUD web con CBV (Eva 3, nuevo)

Las 4 entidades tienen las 5 vistas obligatorias, sin omisiones:

- `ListView`, `DetailView`, `CreateView`, `UpdateView`, `DeleteView`
- Formularios centralizados en `cursos/forms.py` con `ModelForm`
- Campos explicitos, widgets personalizados y atributos HTML
- URLs registradas en `cursos/urls_web.py`, montadas bajo `/panel/`
- Navegacion con menu superior y botones entre pantallas
- Eliminacion fisica siempre con pagina de confirmacion previa
- Borrado logico extra con `...EstadoView` y boton Habilitar/Deshabilitar en cada lista
- Estilo full CSS propio (sin Bootstrap), misma linea de la Eva 2
- Templates planos (`instructor_list.html`, etc.) para lectura directa;
  no se usa subcarpeta por entidad para no romper las rutas de la Eva 2

No se omite ninguna vista, por lo que no se requiere justificacion tecnica adicional.

### Formularios y widgets

- `InstructorForm`: TextInput (nombre, especialidad), EmailInput (email).
- `CursoForm`: TextInput (titulo), Textarea con rows (descripcion),
  NumberInput (duracion_horas, precio), Select (instructor).
- `EstudianteForm`: TextInput (nombre), EmailInput (email).
- `InscripcionForm`: Select (estudiante, curso, estado), NumberInput (nota_final).

Todos usan `class="campo"`, `placeholder` y atributos como `rows`, `min`, `max`, `step`.
Los formularios de estado (`...EstadoForm`) solo exponen `habilitado`,
que Django renderiza como `CheckboxInput`.
Los campos automaticos (`fecha_creacion`, `fecha_registro`, `fecha_inscripcion`)
no se exponen al usuario porque los genera Django con `auto_now_add`.
Por eso no se usan DateInput ni PasswordInput o CheckboxInput: el modelo
no tiene contrasenas, fechas editables ni booleanos. La separacion es estricta:
modelos en `models.py`, formularios en `forms.py`, vistas en `views.py`.

## Requisitos

- Python 3.12 o superior
- MySQL 8.0 corriendo en local (puerto 3306)
- Git

Nota: en clases el profe usa `Django==6.1` y `mysqlclient`. Aqui se usa
`Django==5.2.8` porque es compatible con MySQL 8.0, y `PyMySQL` en vez de
`mysqlclient` para no compilar en Windows. El codigo es el mismo de clases.

## Como ejecutar el proyecto

1. Crear la base de datos y el usuario con el script:

```sql
-- En MySQL Workbench como root:
SOURCE scripts/01_crear_base_datos.sql;
```

O por consola:

```
mysql -u root -p < scripts/01_crear_base_datos.sql
```

2. Crear el ambiente virtual:

```
python -m venv .venv
```

3. Activar el ambiente virtual:

```
.venv\Scripts\Activate
```

4. Instalar las dependencias:

```
pip install -r requirements.txt
```

5. Crear el archivo `.env` con los valores del archivo `.env.pdf`
   (el `.env` no se sube al repo porque tiene datos sensibles).

6. Crear y aplicar migraciones:

```
python manage.py makemigrations
python manage.py migrate
```

7. Ejecutar el servidor:

```
python manage.py runserver
```

8. Abrir en el navegador:

- Bienvenida (vista publica): http://127.0.0.1:8000/
- Panel web Eva 3: http://127.0.0.1:8000/panel/instructores/
- API Eva 2: http://127.0.0.1:8000/cursos/
- Admin: http://127.0.0.1:8000/admin/

Para probar el 404 personalizado, entrar a una ruta que no existe, por ejemplo
http://127.0.0.1:8000/ruta-que-no-existe/ (con `DEBUG=False` en el `.env`).

## URLs del CRUD web (Eva 3)

Todas bajo `/panel/`:

- Instructores: `/panel/instructores/`, `/panel/instructores/<pk>/`,
  `/panel/instructores/crear/`, `/panel/instructores/<pk>/editar/`,
  `/panel/instructores/<pk>/eliminar/`, `/panel/instructores/<pk>/estado/`
- Cursos: `/panel/cursos/`, `/panel/cursos/<pk>/`,
  `/panel/cursos/crear/`, `/panel/cursos/<pk>/editar/`,
  `/panel/cursos/<pk>/eliminar/`, `/panel/cursos/<pk>/estado/`
- Estudiantes: `/panel/estudiantes/`, `/panel/estudiantes/<pk>/`,
  `/panel/estudiantes/crear/`, `/panel/estudiantes/<pk>/editar/`,
  `/panel/estudiantes/<pk>/eliminar/`, `/panel/estudiantes/<pk>/estado/`
- Inscripciones: `/panel/inscripciones/`, `/panel/inscripciones/<pk>/`,
  `/panel/inscripciones/crear/`, `/panel/inscripciones/<pk>/editar/`,
  `/panel/inscripciones/<pk>/eliminar/`, `/panel/inscripciones/<pk>/estado/`

Las rutas `/estado/` son POST con CSRF e invierten `habilitado`
(borrado logico del paso 20). Las de `/eliminar/` son el borrado fisico
con confirmacion que exige la rubrica.

## Endpoints de la API (Eva 2, se mantienen)

Todos con CRUD completo: GET (listar y detalle), POST (crear), PUT (reemplazo
completo), PATCH (cambio parcial) y DELETE (borrar).

- http://127.0.0.1:8000/cursos/instructores/
- http://127.0.0.1:8000/cursos/cursos/
- http://127.0.0.1:8000/cursos/estudiantes/
- http://127.0.0.1:8000/cursos/inscripciones/

## Evidencias (PDF)

El PDF de evidencias debe incluir, cada captura con URL visible en el navegador
y captura del terminal con la peticion HTTP, ruta y codigo de respuesta:

- ListView, DetailView, CreateView, UpdateView y DeleteView
- Navegacion entre pantallas, vista publica de bienvenida
- URLs visibles y registros del servidor

El archivo final (`evidencias_eva3.pdf`) se deja en el repositorio junto a este README.

## Estructura minima pedida

```
plataforma_cursos/
  manage.py
  requirements.txt
  README.md
  .env
  .env.example
  scripts/01_crear_base_datos.sql
  motor_django/settings.py
  motor_django/urls.py
  cursos/models.py
  cursos/serializer.py
  cursos/views.py
  cursos/urls.py
  cursos/urls_web.py
  cursos/forms.py
  cursos/migrations/
  cursos/templates/base.html
  cursos/templates/bienvenida.html
  cursos/templates/404.html
  cursos/templates/instructor_list.html
  cursos/templates/instructor_detail.html
  cursos/templates/instructor_form.html
  cursos/templates/instructor_confirm_delete.html
  cursos/templates/curso_list.html
  cursos/templates/curso_detail.html
  cursos/templates/curso_form.html
  cursos/templates/curso_confirm_delete.html
  cursos/templates/estudiante_list.html
  cursos/templates/estudiante_detail.html
  cursos/templates/estudiante_form.html
  cursos/templates/estudiante_confirm_delete.html
  cursos/templates/inscripcion_list.html
  cursos/templates/inscripcion_detail.html
  cursos/templates/inscripcion_form.html
  cursos/templates/inscripcion_confirm_delete.html
```
