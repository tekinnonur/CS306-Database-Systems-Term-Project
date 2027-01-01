-- ======================================================================
-- CS306 Part 2 - Section 4.1 - Altyn Jytdanova - 10 complex queries
-- Topic area: pharmacies, pharmacists, duty days
-- ======================================================================
USE pharmacy_db;

-- Q1. For each city, how many pharmacies and how many duty days are there?
SELECT p.city,
       COUNT(DISTINCT p.license_no) AS pharmacy_count,
       COUNT(d.duty_date)            AS duty_days
FROM Pharmacy p
LEFT JOIN Duty_Day d ON d.license_no = p.license_no
GROUP BY p.city;

-- Q2. Which cities have more than 2 duty days in total?
SELECT p.city, COUNT(*) AS duty_days
FROM Pharmacy p
JOIN Duty_Day d ON d.license_no = p.license_no
GROUP BY p.city
HAVING COUNT(*) > 2;

-- Q3. Which pharmacist's pharmacy has the highest total stock value (price x boxes)?
SELECT ph.name AS pharmacist, p.name AS pharmacy,
       SUM(m.price * s.box_count) AS stock_value
FROM Pharmacist ph
JOIN Pharmacy p ON p.owner_diploma_no = ph.diploma_no
JOIN Stock s    ON s.license_no = p.license_no
JOIN Medicine m ON m.barcode = s.barcode
GROUP BY ph.diploma_no, ph.name, p.license_no, p.name
ORDER BY stock_value DESC
LIMIT 1;

-- Q4. For each pharmacist, how many prescriptions did their pharmacy dispense? Include those with none.
SELECT ph.name, COUNT(r.e_code) AS prescription_count
FROM Pharmacist ph
LEFT JOIN Pharmacy p     ON p.owner_diploma_no = ph.diploma_no
LEFT JOIN Prescription r ON r.pharmacy_license_no = p.license_no
GROUP BY ph.diploma_no, ph.name;

-- Q5. Which pharmacies have more duty days than the average pharmacy?
SELECT p.name, COUNT(*) AS duty_days
FROM Pharmacy p
JOIN Duty_Day d ON d.license_no = p.license_no
GROUP BY p.license_no, p.name
HAVING COUNT(*) > (SELECT COUNT(*) * 1.0 / (SELECT COUNT(*) FROM Pharmacy)
                   FROM Duty_Day);

-- Q6. For each duty date, how many pharmacies are on duty and in how many cities?
SELECT d.duty_date,
       COUNT(DISTINCT d.license_no) AS pharmacy_count,
       COUNT(DISTINCT p.city)        AS city_count
FROM Duty_Day d
JOIN Pharmacy p ON p.license_no = d.license_no
GROUP BY d.duty_date
ORDER BY d.duty_date;

-- Q7. For each city, what are the average and earliest graduation years of pharmacy owners?
SELECT p.city,
       AVG(ph.graduation_year) AS avg_grad_year,
       MIN(ph.graduation_year) AS earliest_grad_year
FROM Pharmacy p
JOIN Pharmacist ph ON ph.diploma_no = p.owner_diploma_no
GROUP BY p.city;

-- Q8. What is the total value of medicines on the prescriptions each pharmacy dispensed?
SELECT p.name, SUM(m.price * i.box_count) AS total_value
FROM Pharmacy p
JOIN Prescription r      ON r.pharmacy_license_no = p.license_no
JOIN Prescription_Medicine i ON i.e_code = r.e_code
JOIN Medicine m          ON m.barcode = i.barcode
GROUP BY p.license_no, p.name;

-- Q9. How many duty days do pharmacies have whose owner graduated before the average graduation year of all pharmacists?
SELECT SUM(t.duty_days) AS total_duty_days
FROM (
    SELECT p.name, COUNT(d.duty_date) AS duty_days
    FROM Pharmacy p
    JOIN Pharmacist ph ON ph.diploma_no = p.owner_diploma_no
    LEFT JOIN Duty_Day d ON d.license_no = p.license_no
    WHERE ph.graduation_year < (SELECT AVG(graduation_year) FROM Pharmacist)
    GROUP BY p.license_no, p.name
) AS t;

-- Q10. Which pharmacies dispensed prescriptions but have no stock records, and how many prescriptions?
SELECT p.name, COUNT(r.e_code) AS prescription_count
FROM Pharmacy p
JOIN Prescription r ON r.pharmacy_license_no = p.license_no
WHERE NOT EXISTS (SELECT 1 FROM Stock s WHERE s.license_no = p.license_no)
GROUP BY p.license_no, p.name;
