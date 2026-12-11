from decimal import Decimal

from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand

from cursos.models import Curso, Estudiante, Inscripcion, Instructor


class Command(BaseCommand):
    help = (
        'Crea grupos (Administradores, Docentes, Lectores), asigna sus permisos '
        'y crea usuarios de prueba y datos base de forma idempotente.'
    )

    def handle(self, *args, **options):
        # 1. Definir grupos y codenames de permisos
        definicion_grupos = {
            'Administradores': {
                'cursos': [
                    'view_instructor', 'add_instructor', 'change_instructor', 'delete_instructor',
                    'view_curso', 'add_curso', 'change_curso', 'delete_curso',
                    'view_estudiante', 'add_estudiante', 'change_estudiante', 'delete_estudiante',
                    'view_inscripcion', 'add_inscripcion', 'change_inscripcion', 'delete_inscripcion',
                ],
                'auth': [
                    'view_group', 'add_group', 'change_group', 'delete_group',
                    'view_user',
                ],
            },
            'Docentes': {
                'cursos': [
                    'view_instructor',
                    'view_curso', 'add_curso', 'change_curso',
                    'view_estudiante',
                    'view_inscripcion', 'add_inscripcion', 'change_inscripcion',
                ],
            },
            'Lectores': {
                'cursos': [
                    'view_instructor',
                    'view_curso',
                    'view_estudiante',
                    'view_inscripcion',
                ],
            },
        }

        grupos_creados = {}
        for nombre_grupo, apps_permisos in definicion_grupos.items():
            grupo, _ = Group.objects.get_or_create(name=nombre_grupo)
            permisos = []
            for app_label, codenames in apps_permisos.items():
                encontrados = Permission.objects.filter(
                    content_type__app_label=app_label,
                    codename__in=codenames,
                )
                permisos.extend(list(encontrados))
            grupo.permissions.set(permisos)
            grupos_creados[nombre_grupo] = grupo
            self.stdout.write(
                self.style.SUCCESS(
                    f'Grupo "{nombre_grupo}" configurado con {len(permisos)} permisos.'
                )
            )

        # 2. Crear usuarios de prueba y asignarlos a sus grupos
        usuarios_demo = [
            {
                'username': 'admin',
                'email': 'admin@plataforma-cursos.cl',
                'password': 'Admin2026!',
                'first_name': 'Pablo',
                'last_name': 'Aros',
                'is_staff': True,
                'is_superuser': True,
                'grupo': 'Administradores',
            },
            {
                'username': 'docente',
                'email': 'docente@plataforma-cursos.cl',
                'password': 'Docente2026!',
                'first_name': 'Ana',
                'last_name': 'Rojas',
                'is_staff': False,
                'is_superuser': False,
                'grupo': 'Docentes',
            },
            {
                'username': 'lector',
                'email': 'lector@plataforma-cursos.cl',
                'password': 'Lector2026!',
                'first_name': 'Carlos',
                'last_name': 'Perez',
                'is_staff': False,
                'is_superuser': False,
                'grupo': 'Lectores',
            },
        ]

        for datos in usuarios_demo:
            usuario, creado = User.objects.get_or_create(
                username=datos['username'],
                defaults={
                    'email': datos['email'],
                    'first_name': datos['first_name'],
                    'last_name': datos['last_name'],
                    'is_staff': datos['is_staff'],
                    'is_superuser': datos['is_superuser'],
                },
            )
            usuario.email = datos['email']
            usuario.first_name = datos['first_name']
            usuario.last_name = datos['last_name']
            usuario.is_staff = datos['is_staff']
            usuario.is_superuser = datos['is_superuser']
            usuario.set_password(datos['password'])
            usuario.save()
            usuario.groups.set([grupos_creados[datos['grupo']]])
            estado = 'creado' if creado else 'actualizado'
            self.stdout.write(
                self.style.SUCCESS(
                    f'Usuario "{usuario.username}" {estado} en grupo "{datos["grupo"]}".'
                )
            )

        # 3. Asegurar datos base del negocio para demostrar CRUD y API
        instructor, _ = Instructor.objects.get_or_create(
            email='ana.rojas@plataforma-cursos.cl',
            defaults={
                'nombre': 'Ana Rojas',
                'especialidad': 'Desarrollo Backend con Django',
                'habilitado': True,
            },
        )
        curso, _ = Curso.objects.get_or_create(
            titulo='Django y APIs REST desde cero',
            defaults={
                'descripcion': 'Curso practico de Django, CBV, permisos, sesiones y OpenAPI.',
                'duracion_horas': 40,
                'precio': Decimal('49990.00'),
                'instructor': instructor,
                'habilitado': True,
            },
        )
        estudiante, _ = Estudiante.objects.get_or_create(
            email='pablo.aros@plataforma-cursos.cl',
            defaults={
                'nombre': 'Pablo Aros',
                'habilitado': True,
            },
        )
        Inscripcion.objects.get_or_create(
            estudiante=estudiante,
            curso=curso,
            defaults={
                'estado': 'en_curso',
                'nota_final': Decimal('6.5'),
                'habilitado': True,
            },
        )
        self.stdout.write(
            self.style.SUCCESS('Datos base de negocio verificados correctamente.')
        )
