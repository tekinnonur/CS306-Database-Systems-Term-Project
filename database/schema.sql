-- Pharmacy Management System (Turkey) - Phase 2

DROP DATABASE IF EXISTS pharmacy_db;
CREATE DATABASE pharmacy_db;
USE pharmacy_db;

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

-- Contains 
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

-- 10. Duty_Day (weak entity) 
CREATE TABLE Duty_Day (
    license_no VARCHAR(20) NOT NULL,
    duty_date  DATE        NOT NULL,
    PRIMARY KEY (license_no, duty_date),
    FOREIGN KEY (license_no) REFERENCES Pharmacy(license_no)
        ON DELETE CASCADE  ON UPDATE CASCADE
);
