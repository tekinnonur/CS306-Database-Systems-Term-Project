-- ============================================================================
--  CS306 Part 2 - Section 4.1 - Egemen Kuş - 10 complex queries
--  Topic area: prescriptions (colors, contents, cost, dispensing)
--  Every query uses at least one JOIN and an aggregate with GROUP BY.
--  Across the set: HAVING (Q2, Q4, Q8), subqueries (Q4, Q5, Q7, Q9),
--  joins of 3+ tables (Q2, Q4, Q7, Q8, Q9, Q10), ORDER BY + LIMIT (Q3).
-- ============================================================================
USE pharmacy_db;

-- Q1. For each prescription color that was used at least once, how many
--     prescriptions are there and how many medicine boxes do they contain in total?
SELECT p.color,
       COUNT(DISTINCT p.e_code) AS prescription_count,
       SUM(pm.box_count)        AS total_boxes
FROM Prescription p
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
GROUP BY p.color
ORDER BY prescription_count DESC, p.color;

-- Q2. Which prescriptions contain more than one different medicine, how many
--     medicines do they contain, and what is their total cost (price x boxes)?
SELECT p.e_code,
       COUNT(*)                    AS medicine_count,
       SUM(m.price * pm.box_count) AS total_cost
FROM Prescription p
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
JOIN Medicine m               ON m.barcode = pm.barcode
GROUP BY p.e_code
HAVING COUNT(*) > 1
ORDER BY p.e_code;

-- Q3. Which 3 medicines were prescribed in the largest total number of boxes?
SELECT m.name AS medicine, SUM(pm.box_count) AS total_boxes
FROM Medicine m
JOIN Prescription_Medicine pm ON pm.barcode = m.barcode
GROUP BY m.barcode, m.name
ORDER BY total_boxes DESC, m.name
LIMIT 3;

-- Q4. Which prescriptions have a total cost (price x boxes) higher than the
--     average total cost of a prescription? Show the patient's name too.
SELECT p.e_code, pa.name AS patient,
       SUM(m.price * pm.box_count) AS total_cost
FROM Prescription p
JOIN Patient pa               ON pa.tc_no = p.patient_tc_no
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
JOIN Medicine m               ON m.barcode = pm.barcode
GROUP BY p.e_code, pa.name
HAVING SUM(m.price * pm.box_count) > (
    SELECT AVG(prescription_cost)
    FROM (SELECT pm2.e_code, SUM(m2.price * pm2.box_count) AS prescription_cost
          FROM Prescription_Medicine pm2
          JOIN Medicine m2 ON m2.barcode = pm2.barcode
          GROUP BY pm2.e_code) AS per_prescription
)
ORDER BY total_cost DESC;

-- Q5. How many prescriptions have been dispensed by a pharmacy and how many have
--     not, and what is the average number of medicine boxes per prescription in
--     each of these two groups?
SELECT per_prescription.status,
       COUNT(*)                         AS prescription_count,
       AVG(per_prescription.box_total)  AS average_boxes
FROM (SELECT p.e_code,
             CASE WHEN p.pharmacy_license_no IS NULL THEN 'Not dispensed'
                  ELSE 'Dispensed' END AS status,
             SUM(pm.box_count) AS box_total
      FROM Prescription p
      JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
      GROUP BY p.e_code, p.pharmacy_license_no) AS per_prescription
GROUP BY per_prescription.status
ORDER BY per_prescription.status;

-- Q6. For each prescription color that was used at least once, how many different
--     doctors wrote prescriptions of that color, and from how many different hospitals?
SELECT p.color,
       COUNT(DISTINCT d.diploma_no)  AS doctor_count,
       COUNT(DISTINCT d.hospital_id) AS hospital_count
FROM Prescription p
JOIN Doctor d ON d.diploma_no = p.doctor_diploma_no
GROUP BY p.color
ORDER BY doctor_count DESC, p.color;

-- Q7. For each insurance type, how many prescriptions are there and what is the
--     average total cost (price x boxes) of a prescription?
SELECT pa.insurance_type,
       COUNT(*)                         AS prescription_count,
       ROUND(AVG(c.prescription_cost), 2) AS average_cost
FROM Patient pa
JOIN Prescription p ON p.patient_tc_no = pa.tc_no
JOIN (SELECT pm.e_code, SUM(m.price * pm.box_count) AS prescription_cost
      FROM Prescription_Medicine pm
      JOIN Medicine m ON m.barcode = pm.barcode
      GROUP BY pm.e_code) AS c ON c.e_code = p.e_code
GROUP BY pa.insurance_type
ORDER BY pa.insurance_type;

-- Q8. Which medicines have been prescribed both to SGK patients and to privately
--     insured patients, and on how many prescriptions does each of them appear?
SELECT m.name AS medicine, COUNT(DISTINCT p.e_code) AS prescription_count
FROM Medicine m
JOIN Prescription_Medicine pm ON pm.barcode = m.barcode
JOIN Prescription p           ON p.e_code = pm.e_code
JOIN Patient pa               ON pa.tc_no = p.patient_tc_no
GROUP BY m.barcode, m.name
HAVING COUNT(DISTINCT pa.insurance_type) = 2
ORDER BY m.name;

-- Q9. Which dispensed prescriptions contain medicines that the dispensing pharmacy
--     has no stock record for, and how many such medicines are on each of them?
SELECT p.e_code, ph.name AS pharmacy,
       COUNT(*) AS medicines_without_stock
FROM Prescription p
JOIN Pharmacy ph              ON ph.license_no = p.pharmacy_license_no
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
WHERE NOT EXISTS (SELECT 1
                  FROM Stock s
                  WHERE s.license_no = p.pharmacy_license_no
                    AND s.barcode = pm.barcode)
GROUP BY p.e_code, ph.name
ORDER BY p.e_code;

-- Q10. For patients who are under 18 today and for adult patients, how many
--      prescriptions were written and how many medicine boxes do they contain in total?
SELECT CASE WHEN TIMESTAMPDIFF(YEAR, pa.birth_date, CURDATE()) < 18
            THEN 'Under 18' ELSE 'Adult' END AS age_group,
       COUNT(DISTINCT p.e_code) AS prescription_count,
       SUM(pm.box_count)        AS total_boxes
FROM Patient pa
JOIN Prescription p           ON p.patient_tc_no = pa.tc_no
JOIN Prescription_Medicine pm ON pm.e_code = p.e_code
GROUP BY age_group
ORDER BY age_group;
