-- ============================================================================
--  CS306 Part 2 - Section 4.1 - Onur Tekin - 10 complex queries
--  Topic area: doctors, hospitals, patients (joined with prescriptions/medicines)
--  Every query uses at least one JOIN and an aggregate with GROUP BY.
--  Across the set: HAVING (Q2, Q6, Q7), subqueries (Q6, Q7, Q10),
--  joins of 3+ tables (Q1, Q3, Q4, Q5, Q7, Q8, Q9, Q10), ORDER BY + LIMIT (Q3).
-- ============================================================================
USE pharmacy_db;

-- Q1. For each hospital, how many prescriptions did its doctors write and how
--     many different patients did they treat? Include hospitals with none.
SELECT h.name AS hospital, h.city,
       COUNT(p.e_code)                AS prescription_count,
       COUNT(DISTINCT p.patient_tc_no) AS patient_count
FROM Hospital h
LEFT JOIN Doctor d       ON d.hospital_id = h.hospital_id
LEFT JOIN Prescription p ON p.doctor_diploma_no = d.diploma_no
GROUP BY h.hospital_id, h.name, h.city
ORDER BY prescription_count DESC, h.name;

-- Q2. Which doctors have written more than one prescription, and how many?
SELECT d.name AS doctor, d.specialty, COUNT(*) AS prescription_count
FROM Doctor d
JOIN Prescription p ON p.doctor_diploma_no = d.diploma_no
GROUP BY d.diploma_no, d.name, d.specialty
HAVING COUNT(*) > 1;

-- Q3. Which 3 patients received the most expensive medicines in total
--     (price x number of boxes over all their prescriptions)?
SELECT pa.name AS patient, pa.insurance_type,
       SUM(m.price * pm.box_count) AS total_medicine_cost
FROM Patient pa
JOIN Prescription p           ON p.patient_tc_no = pa.tc_no
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
JOIN Medicine m               ON m.barcode = pm.barcode
GROUP BY pa.tc_no, pa.name, pa.insurance_type
ORDER BY total_medicine_cost DESC
LIMIT 3;

-- Q4. For each doctor specialty, what is the average age (in years, today) of
--     the patients who received a prescription from that specialty?
SELECT d.specialty,
       COUNT(DISTINCT pa.tc_no) AS patient_count,
       ROUND(AVG(TIMESTAMPDIFF(YEAR, pa.birth_date, CURDATE())), 1) AS average_patient_age
FROM Doctor d
JOIN Prescription p ON p.doctor_diploma_no = d.diploma_no
JOIN Patient pa     ON pa.tc_no = p.patient_tc_no
GROUP BY d.specialty
ORDER BY average_patient_age DESC;

-- Q5. For each hospital, how many prescriptions were written for SGK patients
--     and how many for privately insured patients?
SELECT h.name AS hospital, pa.insurance_type, COUNT(*) AS prescription_count
FROM Hospital h
JOIN Doctor d       ON d.hospital_id = h.hospital_id
JOIN Prescription p ON p.doctor_diploma_no = d.diploma_no
JOIN Patient pa     ON pa.tc_no = p.patient_tc_no
GROUP BY h.hospital_id, h.name, pa.insurance_type
ORDER BY h.name, pa.insurance_type;

-- Q6. Which doctors prescribed more medicine boxes in total than the average
--     doctor (average over doctors who prescribed anything)?
SELECT d.name AS doctor, SUM(pm.box_count) AS total_boxes
FROM Doctor d
JOIN Prescription p           ON p.doctor_diploma_no = d.diploma_no
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
GROUP BY d.diploma_no, d.name
HAVING SUM(pm.box_count) > (
    SELECT AVG(doctor_boxes)
    FROM (SELECT p2.doctor_diploma_no, SUM(pm2.box_count) AS doctor_boxes
          FROM Prescription p2
          JOIN Prescription_Medicine pm2 ON pm2.e_code = p2.e_code
          GROUP BY p2.doctor_diploma_no) AS per_doctor
)
ORDER BY total_boxes DESC;

-- Q7. Which hospital's doctors prescribed the largest number of different
--     medicines? (Show every hospital that is tied for first place.)
SELECT h.name AS hospital, COUNT(DISTINCT pm.barcode) AS different_medicines
FROM Hospital h
JOIN Doctor d                 ON d.hospital_id = h.hospital_id
JOIN Prescription p           ON p.doctor_diploma_no = d.diploma_no
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
GROUP BY h.hospital_id, h.name
HAVING COUNT(DISTINCT pm.barcode) = (
    SELECT MAX(med_count)
    FROM (SELECT d2.hospital_id, COUNT(DISTINCT pm2.barcode) AS med_count
          FROM Doctor d2
          JOIN Prescription p2           ON p2.doctor_diploma_no = d2.diploma_no
          JOIN Prescription_Medicine pm2 ON pm2.e_code = p2.e_code
          GROUP BY d2.hospital_id) AS per_hospital
);

-- Q8. Which patients have prescriptions that have not been dispensed by any
--     pharmacy yet, how many, and which doctors wrote them?
SELECT pa.name AS patient,
       COUNT(*) AS undispensed_prescriptions,
       GROUP_CONCAT(DISTINCT d.name ORDER BY d.name SEPARATOR ', ') AS doctors
FROM Patient pa
JOIN Prescription p ON p.patient_tc_no = pa.tc_no
JOIN Doctor d       ON d.diploma_no = p.doctor_diploma_no
WHERE p.pharmacy_license_no IS NULL
GROUP BY pa.tc_no, pa.name
ORDER BY undispensed_prescriptions DESC, pa.name;

-- Q9. For each doctor working in an Istanbul hospital, when did they write
--     their first and their latest prescription, and how many different
--     patients have they seen?
SELECT d.name AS doctor, h.name AS hospital,
       MIN(p.issue_date) AS first_prescription,
       MAX(p.issue_date) AS latest_prescription,
       COUNT(DISTINCT p.patient_tc_no) AS patient_count
FROM Doctor d
JOIN Hospital h     ON h.hospital_id = d.hospital_id
JOIN Prescription p ON p.doctor_diploma_no = d.diploma_no
WHERE h.city = 'Istanbul'
GROUP BY d.diploma_no, d.name, h.name
ORDER BY latest_prescription DESC;

-- Q10. For patients who are older than the average age of all patients, how
--      many medicine boxes have they received in total?
SELECT pa.name AS patient,
       TIMESTAMPDIFF(YEAR, pa.birth_date, CURDATE()) AS age,
       SUM(pm.box_count) AS total_boxes
FROM Patient pa
JOIN Prescription p           ON p.patient_tc_no = pa.tc_no
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
WHERE TIMESTAMPDIFF(YEAR, pa.birth_date, CURDATE()) >
      (SELECT AVG(TIMESTAMPDIFF(YEAR, birth_date, CURDATE())) FROM Patient)
GROUP BY pa.tc_no, pa.name, pa.birth_date
ORDER BY age DESC;
