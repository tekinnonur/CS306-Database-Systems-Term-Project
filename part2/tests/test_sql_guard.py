"""Unit tests for the read-only check.  Run:  python -m unittest discover -s tests -v"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from sql_guard import check_select  # noqa: E402

ALLOWED = [
    "SELECT * FROM Doctor;",
    "select name from Patient",
    "  SELECT d.name, COUNT(*) AS n FROM Doctor d JOIN Prescription p ON p.doctor_diploma_no = d.diploma_no GROUP BY d.name ORDER BY n DESC LIMIT 3;",
    "WITH t AS (SELECT hospital_id, COUNT(*) c FROM Doctor GROUP BY hospital_id) SELECT * FROM t;",
    "(SELECT 1) UNION (SELECT 2);",
    "SELECT 'delete; drop table x' AS text_value;",          # keywords inside a string are fine
    "SELECT `name` FROM Doctor -- update later\n;",          # comment is ignored
    "SELECT REPLACE(name, 'Dr. ', '') AS short_name FROM Doctor;",
    "SELECT * FROM Patient WHERE name LIKE '%Ahmet%' /* note */;",
]

REJECTED = [
    "SELECT 1 /*! + 41 */;",
    "SELECT * FROM Patient /*!50000 INTO OUTFILE '/tmp/x' */;",
    "",
    "   ",
    "DELETE FROM Patient;",
    "delete from Patient where birth_date < '1950-01-01'",
    "UPDATE Medicine SET price = 0;",
    "INSERT INTO Hospital VALUES (9, 'X', 'Y');",
    "DROP TABLE Doctor;",
    "ALTER TABLE Doctor ADD COLUMN x INT;",
    "CREATE TABLE t (id INT);",
    "TRUNCATE Stock;",
    "REPLACE INTO Hospital VALUES (1, 'a', 'b');",
    "SELECT 1; DELETE FROM Patient;",
    "SELECT 1; SELECT 2;",
    "WITH x AS (SELECT 1) DELETE FROM Patient;",
    "SELECT * FROM Patient FOR UPDATE;",
    "SELECT * FROM Patient LOCK IN SHARE MODE;",
    "SELECT * INTO OUTFILE '/tmp/x' FROM Patient;",
    "SELECT name INTO @v FROM Patient LIMIT 1;",
    "SET @a = 1;",
    "SHOW TABLES;",
    "CALL some_procedure();",
    "GRANT ALL ON *.* TO 'x'@'%';",
    "SELECT SLEEP(100);",
    "-- just a comment",
    "SELECT 'unclosed FROM Patient;",
    "SELECT 1 /* unfinished",
    "EXPLAIN SELECT * FROM Patient;",
]


class TestGuard(unittest.TestCase):
    def test_allowed(self):
        for sql in ALLOWED:
            with self.subTest(sql=sql):
                ok, msg = check_select(sql)
                self.assertTrue(ok, msg)

    def test_rejected(self):
        for sql in REJECTED:
            with self.subTest(sql=sql):
                ok, _ = check_select(sql)
                self.assertFalse(ok)

    def test_markdown_fence_is_removed(self):
        ok, _ = check_select("```sql\nSELECT * FROM Doctor;\n```")
        self.assertTrue(ok)


if __name__ == "__main__":
    unittest.main()
