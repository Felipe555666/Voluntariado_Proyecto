-- =====================================================
-- Script SQL para crear la base de datos
-- API de Voluntariados y Actividades Comunitarias
-- Para usar en WAMP MySQL (phpMyAdmin)
-- =====================================================

-- 1. CREAR LA BASE DE DATOS
-- =====================================================
CREATE DATABASE IF NOT EXISTS `voluntariados_db` 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- Seleccionar la base de datos
USE `voluntariados_db`;

-- 2. CREAR USUARIO Y PERMISOS (Opcional)
-- =====================================================
-- Descomenta las siguientes líneas si quieres crear un usuario específico
-- CREATE USER 'usuario_mysql'@'localhost' IDENTIFIED BY 'password_mysql';
-- GRANT ALL PRIVILEGES ON voluntariados_db.* TO 'usuario_mysql'@'localhost';
-- FLUSH PRIVILEGES;

-- =====================================================
-- NOTA IMPORTANTE:
-- =====================================================
-- Las tablas serán creadas automáticamente por Django
-- cuando ejecutes los comandos:
--   python manage.py makemigrations
--   python manage.py migrate
--
-- Este script solo crea la base de datos vacía.
-- Django se encargará de crear todas las tablas con
-- su estructura correcta.
-- =====================================================

-- 3. VERIFICAR QUE LA BASE DE DATOS SE CREÓ
-- =====================================================
SHOW DATABASES LIKE 'voluntariados_db';

-- Si quieres ver las tablas después de correr las migraciones:
-- SHOW TABLES;

-- Si quieres ver la estructura de una tabla específica:
-- DESCRIBE nombre_tabla;
