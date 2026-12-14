-- Sample data for pharmacy_db (run after schema.sql; init_db.py does both).
-- Each section belongs to one member. Add more rows in YOUR section only.
-- Order matters because of foreign keys: do not move sections.
-- All people and ID numbers below are fictional.

USE pharmacy_db;

-- =========================================================
-- ALTYN: Pharmacist, Pharmacy, Duty_Day
-- =========================================================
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

-- =========================================================
-- ECE: Manufacturer, Medicine, Stock
-- =========================================================
INSERT INTO Manufacturer (name, country) VALUES
('Atlas İlaç',      'Turkey'),
('Boğaziçi Pharma', 'Turkey'),
('Nordic Health',   'Sweden'),
('Alpine Labs',     'Switzerland');

INSERT INTO Medicine (barcode, name, active_ingredient, form, price, manufacturer_name) VALUES
('8690000000011', 'Ağrıkes 500 mg',     'Paracetamol',  'Tablet',  45.90, 'Atlas İlaç'),
('8690000000028', 'Ateşdur Şurup',      'Ibuprofen',    'Syrup',   62.50, 'Atlas İlaç'),
('8690000000035', 'Amoksil 1000 mg',    'Amoxicillin',  'Tablet', 118.75, 'Boğaziçi Pharma'),
('8690000000042', 'Gastroprot 20 mg',   'Omeprazole',   'Capsule', 89.00, 'Boğaziçi Pharma'),
('8690000000059', 'Allerstop 10 mg',    'Cetirizine',   'Tablet',  54.20, 'Nordic Health'),
('8690000000066', 'Nefesaç İnhaler',    'Salbutamol',   'Inhaler',134.40, 'Nordic Health'),
('8690000000073', 'Dermakrem %1',       'Hydrocortisone','Cream',  71.30, 'Alpine Labs'),
('8690000000080', 'Kalbim 5 mg',        'Amlodipine',   'Tablet',  97.60, 'Alpine Labs');

INSERT INTO Stock (license_no, barcode, expiration_date, box_count) VALUES
('LIC-34-001', '8690000000011', '2027-06-30', 40),
('LIC-34-001', '8690000000011', '2028-01-31', 25),
('LIC-34-001', '8690000000035', '2027-09-30', 12),
('LIC-34-002', '8690000000028', '2027-03-31', 18),
('LIC-34-002', '8690000000059', '2028-05-31', 30),
('LIC-06-001', '8690000000042', '2027-11-30', 22),
('LIC-06-001', '8690000000080', '2028-02-29', 15),
('LIC-35-001', '8690000000066', '2027-08-31',  8),
('LIC-35-001', '8690000000073', '2027-04-30', 10),
('LIC-34-003', '8690000000011', '2027-12-31', 50);

-- =========================================================
-- EGEMEN: Hospital, Doctor, Patient, Prescription, Prescription_Medicine
-- =========================================================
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
('ERX-0001', '8690000000011', '2x1 after meals', 2),
('ERX-0001', '8690000000042', '1x1 before breakfast', 1),
('ERX-0002', '8690000000028', '3x5 ml',          1),
('ERX-0003', '8690000000080', '1x1 morning',     3),
('ERX-0004', '8690000000073', 'Apply 2x daily',  1),
('ERX-0005', '8690000000066', '2 puffs as needed', 1),
('ERX-0005', '8690000000059', '1x1 evening',     1),
('ERX-0006', '8690000000035', '2x1',             2);
