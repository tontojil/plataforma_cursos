# Enrutador de bases de datos: separa usuarios/autenticacion del negocio.
# Las apps de cuentas, grupos, permisos y sesiones van a la base 'usuarios';
# la app 'cursos' va a la base 'default'.

APPS_USUARIOS = {'auth', 'sessions', 'contenttypes', 'admin'}


class RutaUsuarios:
    # Lectura: cuentas desde 'usuarios', negocio desde 'default'
    def db_for_read(self, model, **hints):
        if model._meta.app_label in APPS_USUARIOS:
            return 'usuarios'
        return 'default'

    # Escritura: igual que la lectura
    def db_for_write(self, model, **hints):
        if model._meta.app_label in APPS_USUARIOS:
            return 'usuarios'
        return 'default'

    # Relaciones: permite relaciones entre modelos dentro de la misma base
    def allow_relation(self, obj1, obj2, **hints):
        base1 = 'usuarios' if obj1._meta.app_label in APPS_USUARIOS else 'default'
        base2 = 'usuarios' if obj2._meta.app_label in APPS_USUARIOS else 'default'
        if base1 == base2:
            return True
        return None

    # Migraciones: cada app solo migra en su base correspondiente
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if app_label in APPS_USUARIOS:
            return db == 'usuarios'
        if app_label == 'cursos':
            return db == 'default'
        return None
