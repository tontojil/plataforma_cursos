from decimal import Decimal

from django.contrib.auth.models import Group, Permission, User
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Curso, Estudiante, Inscripcion, Instructor


class PlataformaCursosEva4Tests(TestCase):
    databases = {'default', 'usuarios'}

    def setUp(self):
        # Configurar grupos, usuarios y datos base con el comando del proyecto
        call_command('configurar_roles')
        self.admin = User.objects.get(username='admin')
        self.docente = User.objects.get(username='docente')
        self.lector = User.objects.get(username='lector')
        self.sin_permisos = User.objects.create_user(
            username='visitante',
            email='visitante@ejemplo.cl',
            password='Visitante2026!',
        )
        self.instructor = Instructor.objects.first()
        self.curso = Curso.objects.first()
        self.estudiante = Estudiante.objects.first()
        self.inscripcion = Inscripcion.objects.first()

    # --- 1. Autenticacion, login, logout y sesiones ---

    def test_bienvenida_publica_y_sesion(self):
        resp = self.client.get(reverse('bienvenida'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Plataforma de Cursos Online')
        self.assertEqual(self.client.session.get('visitas_inicio'), 1)

    def test_login_y_logout_funcionales(self):
        resp_login = self.client.post(
            reverse('login'),
            {'username': 'docente', 'password': 'Docente2026!'},
            follow=True,
        )
        self.assertEqual(resp_login.status_code, 200)
        self.assertTrue(resp_login.context['user'].is_authenticated)
        self.assertIn('mensaje_bienvenida', self.client.session)
        self.assertIn('ultimo_login', self.client.session)

        resp_sesion = self.client.get(reverse('web_mi_sesion'))
        self.assertEqual(resp_sesion.status_code, 200)
        self.assertContains(resp_sesion, 'docente')
        self.assertContains(resp_sesion, 'Docentes')

        resp_logout = self.client.post(reverse('logout'), follow=True)
        self.assertEqual(resp_logout.status_code, 200)
        self.assertFalse(resp_logout.context['user'].is_authenticated)
        self.assertRedirects(resp_logout, reverse('login'))

    # --- 2. Proteccion con LoginRequiredMixin ---

    def test_anonimo_redirige_a_login_en_vistas_protegidas(self):
        rutas_protegidas = [
            reverse('web_mi_sesion'),
            reverse('web_grupo_list'),
            reverse('web_instructor_list'),
            reverse('web_curso_list'),
            reverse('web_estudiante_list'),
            reverse('web_inscripcion_list'),
            reverse('web_curso_create'),
        ]
        for ruta in rutas_protegidas:
            resp = self.client.get(ruta)
            self.assertEqual(resp.status_code, 302, f'Debe redirigir en {ruta}')
            self.assertIn('/login/', resp['Location'])

    # --- 3. Autorizacion con PermissionRequiredMixin y 403 ---

    def test_usuario_sin_permisos_recibe_403(self):
        self.client.force_login(self.sin_permisos)
        resp = self.client.get(reverse('web_curso_list'))
        self.assertEqual(resp.status_code, 403)
        self.assertContains(resp, '403', status_code=403)

    def test_lector_puede_ver_pero_no_crear_ni_eliminar(self):
        self.client.force_login(self.lector)
        self.assertEqual(self.client.get(reverse('web_instructor_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('web_curso_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('web_curso_detail', args=[self.curso.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('web_estudiante_list')).status_code, 200)
        self.assertEqual(self.client.get(reverse('web_inscripcion_list')).status_code, 200)

        # Permisos insuficientes -> 403 Forbidden
        self.assertEqual(self.client.get(reverse('web_curso_create')).status_code, 403)
        self.assertEqual(self.client.get(reverse('web_curso_update', args=[self.curso.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('web_curso_delete', args=[self.curso.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('web_grupo_list')).status_code, 403)

    def test_docente_puede_crear_y_editar_curso_pero_no_eliminar_ni_administrar_grupos(self):
        self.client.force_login(self.docente)
        self.assertEqual(self.client.get(reverse('web_curso_create')).status_code, 200)
        self.assertEqual(self.client.get(reverse('web_curso_update', args=[self.curso.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('web_curso_delete', args=[self.curso.pk])).status_code, 403)
        self.assertEqual(self.client.get(reverse('web_instructor_create')).status_code, 403)
        self.assertEqual(self.client.get(reverse('web_grupo_list')).status_code, 403)

        # Borrado logico permitido porque tiene cursos.change_curso
        estado_inicial = self.curso.habilitado
        resp_estado = self.client.post(reverse('web_curso_estado', args=[self.curso.pk]))
        self.assertEqual(resp_estado.status_code, 302)
        self.curso.refresh_from_db()
        self.assertNotEqual(self.curso.habilitado, estado_inicial)

    # --- 4. Administracion de grupos y permisos ---

    def test_admin_puede_administrar_grupos_permisos_y_usuarios(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get(reverse('web_grupo_list')).status_code, 200)

        perm_view_curso = Permission.objects.get(
            content_type__app_label='cursos',
            codename='view_curso',
        )
        resp_create = self.client.post(
            reverse('web_grupo_create'),
            {
                'name': 'Auditores',
                'permissions': [perm_view_curso.pk],
                'usuarios': [self.sin_permisos.pk],
            },
            follow=True,
        )
        self.assertEqual(resp_create.status_code, 200)
        grupo = Group.objects.get(name='Auditores')
        self.assertIn(self.sin_permisos, grupo.user_set.all())
        self.assertIn(perm_view_curso, grupo.permissions.all())

        # El usuario recien asignado ahora puede ver cursos
        self.client.force_login(self.sin_permisos)
        self.assertEqual(self.client.get(reverse('web_curso_list')).status_code, 200)

    # --- 5. API REST y Documentacion OpenAPI (Swagger + ReDoc) ---

    def test_api_rest_permisos_y_crud(self):
        # Lectura publica operativa
        resp_get = self.client.get('/cursos/cursos/')
        self.assertEqual(resp_get.status_code, 200)

        # Escritura anonima rechazada (403)
        resp_post_anon = self.client.post('/cursos/instructores/', {
            'nombre': 'Sin Auth',
            'email': 'sinauth@ejemplo.cl',
            'especialidad': 'Seguridad',
        })
        self.assertEqual(resp_post_anon.status_code, 403)

        # Escritura con usuario lector (sin add_instructor) rechazada (403)
        self.client.force_login(self.lector)
        resp_post_lector = self.client.post('/cursos/instructores/', {
            'nombre': 'Lector Intento',
            'email': 'lector.intento@ejemplo.cl',
            'especialidad': 'Seguridad',
        })
        self.assertEqual(resp_post_lector.status_code, 403)

        # Escritura con usuario admin permitida (201)
        self.client.force_login(self.admin)
        resp_post_admin = self.client.post('/cursos/instructores/', {
            'nombre': 'Elena Soto',
            'email': 'elena.soto@ejemplo.cl',
            'especialidad': 'Arquitectura Backend',
            'habilitado': True,
        })
        self.assertEqual(resp_post_admin.status_code, 201)

    def test_swagger_redoc_y_esquema_openapi_operativos(self):
        resp_swagger = self.client.get('/swagger/')
        self.assertEqual(resp_swagger.status_code, 200)
        self.assertContains(resp_swagger, 'API Plataforma de Cursos Online')

        resp_redoc = self.client.get('/redoc/')
        self.assertEqual(resp_redoc.status_code, 200)
        self.assertContains(resp_redoc, 'API Plataforma de Cursos Online')

        resp_json = self.client.get('/swagger.json')
        self.assertEqual(resp_json.status_code, 200)
        datos = resp_json.json()
        self.assertEqual(datos['info']['title'], 'API Plataforma de Cursos Online')
        self.assertEqual(datos.get('basePath'), '/cursos')
        self.assertIn('/instructores/', datos['paths'])
        self.assertIn('/cursos/', datos['paths'])
        self.assertIn('/estudiantes/', datos['paths'])
        self.assertIn('/inscripciones/', datos['paths'])

        resp_yaml = self.client.get('/swagger.yaml')
        self.assertEqual(resp_yaml.status_code, 200)
