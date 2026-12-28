-- Creates the read-only MySQL account used by the application.
-- Run once in MySQL Workbench as an administrator (root), AFTER database.sql.
-- Replace the password before running, and put the same password in main.py (DB_PASSWORD).
CREATE USER IF NOT EXISTS 'pharmacy_reader'@'localhost' IDENTIFIED BY 'REPLACE_WITH_YOUR_PASSWORD';
GRANT SELECT ON pharmacy_db.* TO 'pharmacy_reader'@'localhost';
FLUSH PRIVILEGES;
-- Check: only SELECT is granted
SHOW GRANTS FOR 'pharmacy_reader'@'localhost';
