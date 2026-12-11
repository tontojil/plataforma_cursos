-- Script SQL para Plataforma de Cursos Online (Evaluacion 4)
-- Crea ambas bases de datos (negocio + usuarios/sesiones/permisos) y el usuario dedicado.

CREATE DATABASE IF NOT EXISTS plataforma_cursos_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE DATABASE IF NOT EXISTS plataforma_usuarios_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'plataforma_user'@'localhost' IDENTIFIED BY 'plataforma123';
CREATE USER IF NOT EXISTS 'plataforma_user'@'127.0.0.1' IDENTIFIED BY 'plataforma123';

GRANT ALL PRIVILEGES ON plataforma_cursos_db.* TO 'plataforma_user'@'localhost';
GRANT ALL PRIVILEGES ON plataforma_cursos_db.* TO 'plataforma_user'@'127.0.0.1';
GRANT ALL PRIVILEGES ON plataforma_usuarios_db.* TO 'plataforma_user'@'localhost';
GRANT ALL PRIVILEGES ON plataforma_usuarios_db.* TO 'plataforma_user'@'127.0.0.1';

FLUSH PRIVILEGES;
