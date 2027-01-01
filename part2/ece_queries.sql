-- ======================================================================
-- CS306 Part 2 - Section 4.1 - Ece Gönüldaş - 10 complex queries
-- Topic area: medicines, stock, manufacturers
-- HAVING (Q2, Q8), subqueries (Q5, Q10), 3+ tables (Q7, Q9, Q10),
-- ORDER BY + LIMIT (Q4). Run one SELECT at a time in the application.
-- ======================================================================
USE pharmacy_db;

-- Q1. For every medicine, show its barcode, name and total boxes across all stock
--     records, including expired batches. Show zero if absent. Sort by barcode.
SELECT m.barcode, m.name AS medicine, COALESCE(SUM(s.box_count), 0) AS total_boxes
FROM Medicine m
LEFT JOIN Stock s ON s.barcode = m.barcode
GROUP BY m.barcode, m.name
ORDER BY m.barcode;

-- Q2. Which medicines have positive stock in at least two distinct pharmacies? Show
--     their barcodes, names and pharmacy counts. Ignore expiry dates.
SELECT m.barcode, m.name AS medicine, COUNT(DISTINCT s.license_no) AS pharmacy_count
FROM Medicine m
JOIN Stock s ON s.barcode = m.barcode
WHERE s.box_count > 0
GROUP BY m.barcode, m.name
HAVING COUNT(DISTINCT s.license_no) >= 2
ORDER BY m.barcode;

-- Q3. For each manufacturer country, how many distinct medicines are in the catalog and
--     what is their average list price rounded to two decimals?
SELECT mf.country, COUNT(DISTINCT m.barcode) AS medicine_count,
       ROUND(AVG(m.price), 2) AS average_price
FROM Manufacturer mf
JOIN Medicine m ON m.manufacturer_name = mf.name
GROUP BY mf.country
ORDER BY mf.country;

-- Q4. Which three medicines have the highest total inventory value across all stock
--     records? Return barcode, name and value as boxes times list price, including
--     expired stock. Break ties by ascending barcode.
SELECT m.barcode, m.name AS medicine, SUM(m.price * s.box_count) AS stock_value
FROM Medicine m
JOIN Stock s ON s.barcode = m.barcode
GROUP BY m.barcode, m.name
ORDER BY stock_value DESC, m.barcode
LIMIT 3;

-- Q5. For each manufacturer with a medicine priced above the overall catalog average,
--     show its name, the number of such medicines and their lowest price.
SELECT mf.name AS manufacturer, COUNT(*) AS medicine_count, MIN(m.price) AS lowest_price
FROM Manufacturer mf
JOIN Medicine m ON m.manufacturer_name = mf.name
WHERE m.price > (SELECT AVG(m2.price) FROM Medicine m2)
GROUP BY mf.name
ORDER BY mf.name;

-- Q6. For each dosage form with positive stock expiring before 1 January 2028, show the
--     form, total boxes in those batches and earliest expiry.
SELECT m.form, SUM(s.box_count) AS total_boxes, MIN(s.expiration_date) AS earliest_expiry
FROM Medicine m
JOIN Stock s ON s.barcode = m.barcode
WHERE s.box_count > 0 AND s.expiration_date < '2028-01-01'
GROUP BY m.form
ORDER BY m.form;

-- Q7. For each manufacturer, show its name and the number of distinct pharmacies
--     holding positive stock of its products on records expiring on or after 1 January
--     2027. Include manufacturers with zero pharmacies.
SELECT mf.name AS manufacturer, COUNT(DISTINCT s.license_no) AS pharmacy_count
FROM Manufacturer mf
LEFT JOIN Medicine m ON m.manufacturer_name = mf.name
LEFT JOIN Stock s    ON s.barcode = m.barcode
                    AND s.box_count > 0 AND s.expiration_date >= '2027-01-01'
GROUP BY mf.name
ORDER BY mf.name;

-- Q8. Which medicines have positive stock with more than one distinct expiry date? Show
--     barcode, name and the earliest and latest dates for those positive batches.
SELECT m.barcode, m.name AS medicine,
       MIN(s.expiration_date) AS earliest_expiry,
       MAX(s.expiration_date) AS latest_expiry
FROM Medicine m
JOIN Stock s ON s.barcode = m.barcode
WHERE s.box_count > 0
GROUP BY m.barcode, m.name
HAVING COUNT(DISTINCT s.expiration_date) > 1
ORDER BY m.barcode;

-- Q9. For each manufacturer country with positive stock, show the average price per box
--     weighted by box count, rounded to two decimals. Include expired stock.
SELECT mf.country,
       ROUND(SUM(m.price * s.box_count) / SUM(s.box_count), 2) AS weighted_price
FROM Manufacturer mf
JOIN Medicine m ON m.manufacturer_name = mf.name
JOIN Stock s    ON s.barcode = m.barcode
WHERE s.box_count > 0
GROUP BY mf.country
ORDER BY mf.country;

-- Q10. For every manufacturer, show its name and how many catalog medicines have no
--     positive stock anywhere, including medicines with no stock records. Ignore expiry
--     dates.
SELECT mf.name AS manufacturer, COUNT(m.barcode) AS unavailable_medicines
FROM Manufacturer mf
LEFT JOIN Medicine m ON m.manufacturer_name = mf.name
                    AND NOT EXISTS (
                        SELECT 1 FROM Stock s2
                        WHERE s2.barcode = m.barcode AND s2.box_count > 0
                    )
GROUP BY mf.name
ORDER BY mf.name;
