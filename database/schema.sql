-- =============================================================
-- Smart Parking Management System - Database Schema
-- Database: smart_parking_db
-- Normalized to 3NF
-- =============================================================

CREATE DATABASE IF NOT EXISTS smart_parking_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE smart_parking_db;

-- -----------------------------------------------------------
-- TABLE: Users (Authentication)
-- Stores admin and operator login credentials.
-- Separate from Owner to avoid mixing operational roles
-- with customer records (3NF compliance).
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Users (
    user_id       INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(100) NOT NULL,
    role          ENUM('admin', 'operator') NOT NULL DEFAULT 'operator',
    is_active     TINYINT(1)   NOT NULL DEFAULT 1,
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- TABLE: Owner
-- Stores vehicle owner / customer information.
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Owner (
    owner_id     INT AUTO_INCREMENT PRIMARY KEY,
    owner_name   VARCHAR(100) NOT NULL,
    phone_number VARCHAR(15)  NOT NULL UNIQUE,
    email        VARCHAR(100) NOT NULL UNIQUE,
    address      TEXT,
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- TABLE: Vehicle
-- Each vehicle belongs to one owner (FK owner_id).
-- registration_number is globally unique.
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Vehicle (
    vehicle_id          INT AUTO_INCREMENT PRIMARY KEY,
    owner_id            INT          NOT NULL,
    registration_number VARCHAR(20)  NOT NULL UNIQUE,
    vehicle_type        ENUM('Two Wheeler','Four Wheeler','Heavy Vehicle') NOT NULL,
    vehicle_model       VARCHAR(100),
    vehicle_color       VARCHAR(50),
    created_at          DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_vehicle_owner
        FOREIGN KEY (owner_id) REFERENCES Owner(owner_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE INDEX idx_vehicle_owner ON Vehicle(owner_id);
CREATE INDEX idx_vehicle_type  ON Vehicle(vehicle_type);

-- -----------------------------------------------------------
-- TABLE: Parking_Lot
-- Represents a physical parking facility.
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Parking_Lot (
    lot_id         INT AUTO_INCREMENT PRIMARY KEY,
    lot_name       VARCHAR(100) NOT NULL,
    location       VARCHAR(255) NOT NULL,
    total_capacity INT          NOT NULL CHECK (total_capacity > 0),
    opening_time   TIME         NOT NULL DEFAULT '00:00:00',
    closing_time   TIME         NOT NULL DEFAULT '23:59:59',
    status         ENUM('Active','Inactive','Maintenance') NOT NULL DEFAULT 'Active'
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- TABLE: Parking_Slot
-- Each slot belongs to one lot. slot_number is unique within
-- a lot (composite unique constraint).
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Parking_Slot (
    slot_id      INT AUTO_INCREMENT PRIMARY KEY,
    lot_id       INT         NOT NULL,
    slot_number  VARCHAR(10) NOT NULL,
    slot_type    ENUM('Two Wheeler','Four Wheeler','Heavy Vehicle') NOT NULL,
    slot_status  ENUM('Available','Occupied','Maintenance') NOT NULL DEFAULT 'Available',
    floor_number INT         NOT NULL DEFAULT 1,
    CONSTRAINT uq_slot_per_lot UNIQUE (lot_id, slot_number),
    CONSTRAINT fk_slot_lot
        FOREIGN KEY (lot_id) REFERENCES Parking_Lot(lot_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE INDEX idx_slot_lot    ON Parking_Slot(lot_id);
CREATE INDEX idx_slot_status ON Parking_Slot(slot_status);
CREATE INDEX idx_slot_type   ON Parking_Slot(slot_type);

-- -----------------------------------------------------------
-- TABLE: Pricing_Rules
-- Configurable per-vehicle-type hourly rate.
-- Keeps billing logic out of application code (3NF: pricing
-- attributes depend only on vehicle_type, not on any parking
-- session attribute).
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Pricing_Rules (
    rule_id          INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_type     ENUM('Two Wheeler','Four Wheeler','Heavy Vehicle') NOT NULL UNIQUE,
    base_charge      DECIMAL(10,2) NOT NULL DEFAULT 0.00 COMMENT 'Flat charge for first hour',
    hourly_rate      DECIMAL(10,2) NOT NULL COMMENT 'Rate per additional hour',
    daily_max_charge DECIMAL(10,2) DEFAULT NULL COMMENT 'Maximum charge per 24-hour period (NULL = no cap)',
    effective_from   DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    is_active        TINYINT(1)    NOT NULL DEFAULT 1
) ENGINE=InnoDB;

-- -----------------------------------------------------------
-- TABLE: Parking_Record
-- One record per parking session.
-- A vehicle cannot have two simultaneous Active sessions
-- (enforced at application level + trigger).
-- A slot cannot be in two simultaneous Active sessions
-- (enforced at application level + trigger).
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Parking_Record (
    parking_id       INT AUTO_INCREMENT PRIMARY KEY,
    vehicle_id       INT             NOT NULL,
    slot_id          INT             NOT NULL,
    entry_time       DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    exit_time        DATETIME        DEFAULT NULL,
    parking_duration DECIMAL(10,4)   DEFAULT NULL COMMENT 'Duration in hours',
    total_amount     DECIMAL(10,2)   DEFAULT NULL,
    parking_status   ENUM('Active','Completed') NOT NULL DEFAULT 'Active',
    CONSTRAINT fk_pr_vehicle
        FOREIGN KEY (vehicle_id) REFERENCES Vehicle(vehicle_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CONSTRAINT fk_pr_slot
        FOREIGN KEY (slot_id) REFERENCES Parking_Slot(slot_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE INDEX idx_pr_vehicle ON Parking_Record(vehicle_id);
CREATE INDEX idx_pr_slot    ON Parking_Record(slot_id);
CREATE INDEX idx_pr_status  ON Parking_Record(parking_status);
CREATE INDEX idx_pr_entry   ON Parking_Record(entry_time);

-- -----------------------------------------------------------
-- TABLE: Payment
-- One or more payment attempts per parking session.
-- payment_id is PK; parking_id is FK.
-- -----------------------------------------------------------
CREATE TABLE IF NOT EXISTS Payment (
    payment_id            INT AUTO_INCREMENT PRIMARY KEY,
    parking_id            INT             NOT NULL,
    payment_date          DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP,
    amount                DECIMAL(10,2)   NOT NULL,
    payment_method        ENUM('Cash','UPI','Card') NOT NULL,
    payment_status        ENUM('Pending','Completed','Failed') NOT NULL DEFAULT 'Pending',
    transaction_reference VARCHAR(100)    DEFAULT NULL,
    CONSTRAINT fk_payment_record
        FOREIGN KEY (parking_id) REFERENCES Parking_Record(parking_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE INDEX idx_pay_parking ON Payment(parking_id);
CREATE INDEX idx_pay_status  ON Payment(payment_status);
CREATE INDEX idx_pay_date    ON Payment(payment_date);
