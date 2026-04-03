-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema barbershop_db
-- -----------------------------------------------------

CREATE SCHEMA IF NOT EXISTS `barbershop_db` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci ;
USE `barbershop_db` ;

-- -----------------------------------------------------
-- Table `barbershop_db`.`usuarios`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `barbershop_db`.`usuarios` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(100) NOT NULL,
  `apellido` VARCHAR(100) NOT NULL,
  `email` VARCHAR(150) NOT NULL,
  `password` VARCHAR(255) NOT NULL,
  `rol` ENUM('admin', 'usuario') NULL DEFAULT 'usuario',
  `telefono` VARCHAR(20) NULL DEFAULT NULL,
  `fecha_registro` DATETIME NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  UNIQUE INDEX `email` (`email` ASC) VISIBLE)
ENGINE = InnoDB
AUTO_INCREMENT = 9
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `barbershop_db`.`peluqueros`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `barbershop_db`.`peluqueros` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `nombre` VARCHAR(100) NOT NULL,
  `apellido` VARCHAR(100) NOT NULL,
  `disponible` TINYINT NOT NULL DEFAULT '0',
  `especialidad` VARCHAR(100) NULL DEFAULT NULL,
  `telefono` VARCHAR(20) NULL DEFAULT NULL,
  `imagen` VARCHAR(255) NULL DEFAULT NULL,
  `servicios_realizados` INT NULL DEFAULT '0',
  `fecha_creacion` DATETIME NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`))
ENGINE = InnoDB
AUTO_INCREMENT = 2
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `barbershop_db`.`citas`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `barbershop_db`.`citas` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `usuario_id` INT NOT NULL,
  `peluquero_id` INT NOT NULL,
  `fecha` DATE NOT NULL,
  `hora` TIME NOT NULL,
  `estado` ENUM('pendiente', 'confirmada', 'cancelada', 'completada') NULL DEFAULT 'pendiente',
  `notas` TEXT NULL DEFAULT NULL,
  `duracion_minutos` INT NULL DEFAULT '30',
  `horario_id` INT NULL DEFAULT NULL,
  PRIMARY KEY (`id`),
  INDEX `usuario_id` (`usuario_id` ASC) VISIBLE,
  INDEX `peluquero_id` (`peluquero_id` ASC) VISIBLE,
  INDEX `horario_id` (`horario_id` ASC) VISIBLE,
  CONSTRAINT `citas_ibfk_1`
    FOREIGN KEY (`usuario_id`)
    REFERENCES `barbershop_db`.`usuarios` (`id`),
  CONSTRAINT `citas_ibfk_2`
    FOREIGN KEY (`peluquero_id`)
    REFERENCES `barbershop_db`.`peluqueros` (`id`),
  CONSTRAINT `citas_ibfk_3`
    FOREIGN KEY (`horario_id`)
    REFERENCES `barbershop_db`.`horarios_barbero` (`id`)
    ON DELETE SET NULL)
ENGINE = InnoDB
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- -----------------------------------------------------
-- Table `barbershop_db`.`horarios_barbero`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `barbershop_db`.`horarios_barbero` (
  `id` INT NOT NULL AUTO_INCREMENT,
  `barbero_id` INT NOT NULL,
  `dia` ENUM('lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado') NOT NULL,
  `reservado` TINYINT NOT NULL DEFAULT '0',
  `hora_inicio` TIME NOT NULL,
  `hora_fin` TIME NOT NULL,
  `descanso_inicio` TIME NULL DEFAULT NULL,
  `descanso_fin` TIME NULL DEFAULT NULL,
  `creado_en` TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`),
  INDEX `barbero_id` (`barbero_id` ASC) VISIBLE,
  CONSTRAINT `horarios_barbero_ibfk_1`
    FOREIGN KEY (`barbero_id`)
    REFERENCES `barbershop_db`.`peluqueros` (`id`)
    ON DELETE CASCADE)
ENGINE = InnoDB
AUTO_INCREMENT = 2
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_0900_ai_ci;


-- Migration: add horario_id to citas if it doesn't exist
SET @col_exists = (SELECT COUNT(*) FROM INFORMATION_SCHEMA.COLUMNS
    WHERE TABLE_SCHEMA = 'barbershop_db' AND TABLE_NAME = 'citas' AND COLUMN_NAME = 'horario_id');
SET @sql = IF(@col_exists = 0,
    'ALTER TABLE barbershop_db.citas ADD COLUMN horario_id INT NULL DEFAULT NULL, ADD INDEX horario_id (horario_id), ADD CONSTRAINT citas_ibfk_3 FOREIGN KEY (horario_id) REFERENCES barbershop_db.horarios_barbero(id) ON DELETE SET NULL',
    'SELECT 1');
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
