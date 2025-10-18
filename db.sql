
-- Crea la base de datos y la tabla para el mini-sistema de videojuegos
CREATE DATABASE IF NOT EXISTS juegos CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE juegos;

CREATE TABLE IF NOT EXISTS juegos (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  nombre VARCHAR(255) NOT NULL,
  descripcion VARCHAR(255) NOT NULL,
  precio DECIMAL(9,2) NOT NULL
);
