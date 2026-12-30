-- ======================================================================
-- Pharmacy Management System (Turkey) - Group 28 - CS306 Project Part 2
--
-- Recreates and fills the whole pharmacy_db database from scratch.
-- Run this single file as an administrator (root) in MySQL Workbench:
--   File > Open SQL Script > database.sql > lightning button (execute all)
--
-- WARNING: an existing pharmacy_db database is dropped first.
-- All people, ID numbers, manufacturers and prices are fictional.
-- ======================================================================

SET NAMES utf8mb4;

DROP DATABASE IF EXISTS pharmacy_db;
CREATE DATABASE pharmacy_db CHARACTER SET utf8mb4;
USE pharmacy_db;

-- ======================================================================
-- PART A: TABLES (parent tables first, because of the foreign keys)
-- ======================================================================

-- 1. Pharmacist (entity)
CREATE TABLE Pharmacist (
    diploma_no      VARCHAR(20)  NOT NULL,
    name            VARCHAR(100) NOT NULL,
    graduation_year YEAR         NOT NULL,
    PRIMARY KEY (diploma_no)
);

-- 2. Pharmacy (entity) + Owns
CREATE TABLE Pharmacy (
    license_no       VARCHAR(20)  NOT NULL,
    name             VARCHAR(100) NOT NULL,
    city             VARCHAR(50)  NOT NULL,
    district         VARCHAR(50)  NOT NULL,
    phone            VARCHAR(20),
    owner_diploma_no VARCHAR(20)  NOT NULL,
    PRIMARY KEY (license_no),
    UNIQUE (owner_diploma_no),
    FOREIGN KEY (owner_diploma_no) REFERENCES Pharmacist(diploma_no)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- 3. Manufacturer (entity)
CREATE TABLE Manufacturer (
    name    VARCHAR(100) NOT NULL,
    country VARCHAR(50)  NOT NULL,
    PRIMARY KEY (name)
);

-- 4. Medicine (entity) + Makes
CREATE TABLE Medicine (
    barcode           VARCHAR(20)   NOT NULL,
    name              VARCHAR(100)  NOT NULL,
    active_ingredient VARCHAR(100)  NOT NULL,
    form              VARCHAR(30)   NOT NULL,
    price             DECIMAL(10,2) NOT NULL,
    manufacturer_name VARCHAR(100)  NOT NULL,
    PRIMARY KEY (barcode),
    FOREIGN KEY (manufacturer_name) REFERENCES Manufacturer(name)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- 5. Stock (weak entity)
CREATE TABLE Stock (
    license_no      VARCHAR(20) NOT NULL,
    barcode         VARCHAR(20) NOT NULL,
    expiration_date DATE        NOT NULL,
    box_count       INT         NOT NULL,
    PRIMARY KEY (license_no, barcode, expiration_date),
    FOREIGN KEY (license_no) REFERENCES Pharmacy(license_no)
        ON DELETE CASCADE  ON UPDATE CASCADE,
    FOREIGN KEY (barcode)    REFERENCES Medicine(barcode)
        ON DELETE CASCADE  ON UPDATE CASCADE
);

-- 6. Hospital (entity)
CREATE TABLE Hospital (
    hospital_id INT          NOT NULL,
    name        VARCHAR(100) NOT NULL,
    city        VARCHAR(50)  NOT NULL,
    PRIMARY KEY (hospital_id)
);

-- 7. Doctor (entity) + Works_At
CREATE TABLE Doctor (
    diploma_no  VARCHAR(20)  NOT NULL,
    name        VARCHAR(100) NOT NULL,
    specialty   VARCHAR(50)  NOT NULL,
    hospital_id INT          NOT NULL,
    PRIMARY KEY (diploma_no),
    FOREIGN KEY (hospital_id) REFERENCES Hospital(hospital_id)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- 8. Patient (entity)
CREATE TABLE Patient (
    tc_no          CHAR(11)     NOT NULL,
    name           VARCHAR(100) NOT NULL,
    birth_date     DATE         NOT NULL,
    insurance_type ENUM('SGK', 'Private') NOT NULL,
    PRIMARY KEY (tc_no)
);

-- 9. Prescription (entity) + Writes, Issued_For, Dispenses
CREATE TABLE Prescription (
    e_code              VARCHAR(20) NOT NULL,
    issue_date          DATE        NOT NULL,
    color               ENUM('White', 'Red', 'Green', 'Orange', 'Purple') NOT NULL,
    doctor_diploma_no   VARCHAR(20) NOT NULL,
    patient_tc_no       CHAR(11)    NOT NULL,
    pharmacy_license_no VARCHAR(20),
    PRIMARY KEY (e_code),
    FOREIGN KEY (doctor_diploma_no)   REFERENCES Doctor(diploma_no)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (patient_tc_no)       REFERENCES Patient(tc_no)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (pharmacy_license_no) REFERENCES Pharmacy(license_no)
        ON DELETE SET NULL ON UPDATE CASCADE
);

-- 10. Prescription_Medicine (relationship: Contains)
CREATE TABLE Prescription_Medicine (
    e_code    VARCHAR(20) NOT NULL,
    barcode   VARCHAR(20) NOT NULL,
    dosage    VARCHAR(50) NOT NULL,
    box_count INT         NOT NULL,
    PRIMARY KEY (e_code, barcode),
    FOREIGN KEY (e_code)  REFERENCES Prescription(e_code)
        ON DELETE CASCADE  ON UPDATE CASCADE,
    FOREIGN KEY (barcode) REFERENCES Medicine(barcode)
        ON DELETE RESTRICT ON UPDATE CASCADE
);

-- 11. Duty_Day (weak entity)
CREATE TABLE Duty_Day (
    license_no VARCHAR(20) NOT NULL,
    duty_date  DATE        NOT NULL,
    PRIMARY KEY (license_no, duty_date),
    FOREIGN KEY (license_no) REFERENCES Pharmacy(license_no)
        ON DELETE CASCADE  ON UPDATE CASCADE
);

-- ======================================================================
-- PART B: DATA (same order rule: parent rows before child rows)
-- ======================================================================

-- Pharmacist, Pharmacy, Duty_Day
INSERT INTO Pharmacist (diploma_no, name, graduation_year) VALUES
('ECZ-1001', 'Ayşe Yılmaz',   2005),
('ECZ-1002', 'Mehmet Demir',  2010),
('ECZ-1003', 'Zeynep Kaya',   2014),
('ECZ-1004', 'Ali Çelik',     1998),
('ECZ-1005', 'Elif Şahin',    2018),
('ECZ-1006', 'Burak Aydın',   2021);   -- does not own a pharmacy yet

INSERT INTO Pharmacy (license_no, name, city, district, phone, owner_diploma_no) VALUES
('LIC-34-001', 'Hayat Eczanesi',   'Istanbul', 'Kadıköy',   '0216 555 10 01', 'ECZ-1001'),
('LIC-34-002', 'Şifa Eczanesi',    'Istanbul', 'Tuzla',     '0216 555 10 02', 'ECZ-1002'),
('LIC-06-001', 'Merkez Eczanesi',  'Ankara',   'Çankaya',   '0312 555 20 01', 'ECZ-1003'),
('LIC-35-001', 'Deniz Eczanesi',   'Izmir',    'Karşıyaka', '0232 555 30 01', 'ECZ-1004'),
('LIC-34-003', 'Güneş Eczanesi',   'Istanbul', 'Pendik',    NULL,             'ECZ-1005');

INSERT INTO Duty_Day (license_no, duty_date) VALUES
('LIC-34-001', '2026-12-14'),
('LIC-34-002', '2026-12-15'),
('LIC-34-003', '2026-12-15'),
('LIC-06-001', '2026-12-14'),
('LIC-06-001', '2026-12-16'),
('LIC-35-001', '2026-12-16'),
('LIC-34-001', '2026-12-17'),
('LIC-35-001', '2026-12-18');

-- Manufacturer, Medicine, Stock
-- Fictional manufacturers, catalog entries and prices for demonstration only.
INSERT INTO Manufacturer (name, country) VALUES
('Demo Pharma A', 'Turkey'),
('Demo Pharma B', 'Germany'),
('Demo Pharma C', 'France'),
('Demo Pharma D', 'Turkey');

INSERT INTO Medicine (barcode, name, active_ingredient, form, price, manufacturer_name) VALUES
('2800000000001', 'Demo Paracetamol 500 mg',     'Paracetamol',   'Tablet',               45.00, 'Demo Pharma A'),
('2800000000002', 'Demo Ibuprofen 200 mg',       'Ibuprofen',     'Tablet',               68.50, 'Demo Pharma B'),
('2800000000003', 'Demo Cetirizine 10 mg',       'Cetirizine',    'Tablet',               92.00, 'Demo Pharma C'),
('2800000000004', 'Demo Omeprazole 20 mg',       'Omeprazole',    'Capsule',             115.75, 'Demo Pharma A'),
('2800000000005', 'Demo Metformin 500 mg',       'Metformin',     'Tablet',               79.90, 'Demo Pharma D'),
('2800000000006', 'Demo Loratadine 10 mg',       'Loratadine',    'Tablet',               85.00, 'Demo Pharma C'),
('2800000000007', 'Demo Amoxicillin Suspension', 'Amoxicillin',   'Suspension',          125.00, 'Demo Pharma B'),
('2800000000008', 'Demo Vitamin C 500 mg',       'Ascorbic acid', 'Effervescent tablet', 105.00, 'Demo Pharma D');

-- Box count 0 and the 2025 expiration date are intentional
-- (out-of-stock and expired examples).
INSERT INTO Stock (license_no, barcode, expiration_date, box_count) VALUES
('LIC-06-001', '2800000000001', '2028-06-30', 32),
('LIC-06-001', '2800000000001', '2029-01-31', 12),
('LIC-06-001', '2800000000002', '2028-09-30', 18),
('LIC-06-001', '2800000000003', '2028-12-31',  0),
('LIC-06-001', '2800000000004', '2028-08-31', 24),
('LIC-06-001', '2800000000005', '2028-11-30', 11),
('LIC-06-001', '2800000000006', '2027-12-31',  8),
('LIC-06-001', '2800000000007', '2025-01-31',  3),
('LIC-34-001', '2800000000001', '2028-06-30', 16),
('LIC-34-001', '2800000000008', '2028-10-31', 20);

-- Hospital, Doctor, Patient, Prescription, Prescription_Medicine
INSERT INTO Hospital (hospital_id, name, city) VALUES
(1, 'Kadıköy Devlet Hastanesi',  'Istanbul'),
(2, 'Çankaya Şehir Hastanesi',   'Ankara'),
(3, 'Karşıyaka Eğitim Hastanesi','Izmir');

INSERT INTO Doctor (diploma_no, name, specialty, hospital_id) VALUES
('DR-2001', 'Dr. Can Öztürk',   'Internal Medicine', 1),
('DR-2002', 'Dr. Selin Arslan', 'Pediatrics',        1),
('DR-2003', 'Dr. Emre Koç',     'Cardiology',        2),
('DR-2004', 'Dr. Deniz Kurt',   'Dermatology',       3),
('DR-2005', 'Dr. Gizem Polat',  'Pulmonology',       2);

INSERT INTO Patient (tc_no, name, birth_date, insurance_type) VALUES
('10000000001', 'Hasan Yıldız',  '1975-03-12', 'SGK'),
('10000000002', 'Merve Aksoy',   '1992-07-25', 'Private'),
('10000000003', 'Kerem Doğan',   '2015-11-02', 'SGK'),
('10000000004', 'Fatma Erdem',   '1958-01-30', 'SGK'),
('10000000005', 'Oğuz Tan',      '1988-09-14', 'Private'),
('10000000006', 'Derya Uçar',    '2001-05-06', 'SGK');

INSERT INTO Prescription (e_code, issue_date, color, doctor_diploma_no, patient_tc_no, pharmacy_license_no) VALUES
('ERX-0001', '2026-12-01', 'White',  'DR-2001', '10000000001', 'LIC-34-001'),
('ERX-0002', '2026-12-03', 'White',  'DR-2002', '10000000003', 'LIC-34-002'),
('ERX-0003', '2026-12-05', 'Red',    'DR-2003', '10000000004', 'LIC-06-001'),
('ERX-0004', '2026-12-08', 'White',  'DR-2004', '10000000002', 'LIC-35-001'),
('ERX-0005', '2026-12-10', 'Green',  'DR-2005', '10000000005', NULL),       -- not dispensed yet
('ERX-0006', '2026-12-12', 'White',  'DR-2001', '10000000006', NULL);       -- not dispensed yet

INSERT INTO Prescription_Medicine (e_code, barcode, dosage, box_count) VALUES
('ERX-0001', '2800000000001', '2x1 after meals',      2),
('ERX-0001', '2800000000004', '1x1 before breakfast', 1),
('ERX-0002', '2800000000007', '2x5 ml',               1),
('ERX-0003', '2800000000005', '2x1 with meals',       3),
('ERX-0004', '2800000000006', '1x1 evening',          1),
('ERX-0005', '2800000000003', '1x1 evening',          1),
('ERX-0005', '2800000000001', '3x1 if fever',         1),
('ERX-0006', '2800000000002', '2x1 after meals',      2);

-- ======================================================================
-- PART C: CHECK - number of rows in each table
-- ======================================================================
SELECT 'Pharmacist' AS table_name, COUNT(*) AS row_count, 6 AS expected FROM Pharmacist
UNION ALL SELECT 'Pharmacy' AS table_name, COUNT(*) AS row_count, 5 AS expected FROM Pharmacy
UNION ALL SELECT 'Manufacturer' AS table_name, COUNT(*) AS row_count, 4 AS expected FROM Manufacturer
UNION ALL SELECT 'Medicine' AS table_name, COUNT(*) AS row_count, 8 AS expected FROM Medicine
UNION ALL SELECT 'Stock' AS table_name, COUNT(*) AS row_count, 10 AS expected FROM Stock
UNION ALL SELECT 'Hospital' AS table_name, COUNT(*) AS row_count, 3 AS expected FROM Hospital
UNION ALL SELECT 'Doctor' AS table_name, COUNT(*) AS row_count, 5 AS expected FROM Doctor
UNION ALL SELECT 'Patient' AS table_name, COUNT(*) AS row_count, 6 AS expected FROM Patient
UNION ALL SELECT 'Prescription' AS table_name, COUNT(*) AS row_count, 6 AS expected FROM Prescription
UNION ALL SELECT 'Prescription_Medicine' AS table_name, COUNT(*) AS row_count, 8 AS expected FROM Prescription_Medicine
UNION ALL SELECT 'Duty_Day' AS table_name, COUNT(*) AS row_count, 8 AS expected FROM Duty_Day;
