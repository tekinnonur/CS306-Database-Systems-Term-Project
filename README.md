# Pharmacy Management System (Turkey) — Group 28

Web application for the Database Systems project, Part 1.
Pharmacies, medicines, stock and prescriptions live in **MySQL**; patient reviews of pharmacies live in **MongoDB**.

| Member | Student ID | Page | Database |
|---|---|---|---|
| Onur Tekin | 35464 | Pharmacy Reviews (`/reviews`) + app skeleton, shared layout, DB connections, init scripts | MongoDB |
| Altyn Jytdanova | 33740 | Pharmacies (`/pharmacies`) | MySQL |
| Ece Gönüldaş | 35867 | Medicines & Stock (`/medicines`) | MySQL |
| Egemen Kuş | 35224 | Prescriptions (`/prescriptions`) | MySQL |

---

## 1. Setup instructions

Requirements: Python 3.10+, MySQL 8.0, MongoDB (local install or Atlas).

```bash
# 1. install Python packages
pip install -r requirements.txt

# 2. create your config file and put your own MySQL password / Mongo URI in it
cp .env.example .env

# 3. create + fill BOTH databases (safe to re-run, resets to sample data)
python init_db.py

# 4. start the app
python app.py
```

Open http://127.0.0.1:5000. The dashboard shows record counts from both databases; if a connection fails, the error is shown there.

## 2. Database design

### Relational part (MySQL) — `pharmacy_db`
The Phase 2 schema, unchanged: `database/schema.sql` (11 tables). Sample data: `database/seed.sql`.

### NoSQL component (MongoDB) — `pharmacy_nosql`
Reviews are free-form text with optional tags and change often, so they fit a document store better than a fixed table.

Collection **`reviews`** — one document per review:

```json
{
  "_id": ObjectId,
  "pharmacy_license_no": "LIC-34-001",   // refers to Pharmacy.license_no in MySQL
  "patient_name": "Hasan Yıldız",
  "rating": 5,                            // int, 1–5
  "comment": "Very helpful pharmacist...",
  "tags": ["helpful", "friendly"],        // array of strings
  "created_at": ISODate,
  "updated_at": ISODate
}
```
Index: `pharmacy_license_no`. Sample data: `database/mongo_seed.json` (7 documents).

## 3. Implementation

- **Backend:** Python, Flask (one Blueprint per page in `routes/`)
- **MySQL:** `mysql-connector-python` — helpers `query()` / `execute()` in `db.py`
- **MongoDB:** `pymongo` — `get_mongo_db()` in `db.py`
- **Frontend:** Jinja templates + Bootstrap 5 + Bootstrap Icons, shared theme in `static/style.css`
- **Shared UI:** navbar, success/error messages (`flash`), delete-confirmation modal (`static/app.js`) are in `templates/base.html`; every page extends it.
- The Reviews page reads pharmacy names from MySQL to fill its dropdown, so both databases are used together.

```
app.py              entry point, registers pages
db.py               MySQL + MongoDB connections and helpers
init_db.py          builds both databases from database/
database/           schema.sql, seed.sql, mongo_seed.json
routes/             pharmacies.py, medicines.py, prescriptions.py, reviews.py
templates/          base.html, index.html, one folder per page
static/             style.css, app.js
```

## 4. Individual contributions

### Onur Tekin — Pharmacy Reviews (MongoDB)
- **Create:** form with pharmacy dropdown (from MySQL), patient name, rating, tags, comment
- **Read:** list of reviews; filter by pharmacy, minimum rating, tag; text search in name/comment
- **Update:** edit any review (`updated_at` refreshed)
- **Delete:** with confirmation dialog
- **Validation:** pharmacy must exist in MySQL, name 2–100 chars, rating 1–5, comment 5–1000 chars
- Also: project skeleton, `db.py`, shared layout/theme, `init_db.py`, sample data files

### Altyn Jytdanova — Pharmacies (MySQL)
Tables: `Pharmacy`, `Pharmacist` and `Duty_Day`. Files: `routes/pharmacies.py`, `templates/pharmacies/`.
- **Create:** new pharmacy form; the owner is chosen from a dropdown that lists only pharmacists who do not own another pharmacy
- **Read:** pharmacy list with owner name; search by city (dropdown) and district (text)
- **Update:** edit name, city, district, phone and owner; the license no is the primary key and cannot be changed (MongoDB reviews refer to it)
- **Delete:** confirmation dialog that says how many stock records and duty days are deleted with the pharmacy (`ON DELETE CASCADE`)
- **Pharmacist:** add and delete on the same page; a pharmacist who owns a pharmacy cannot be deleted (`ON DELETE RESTRICT`) and a readable message is shown
- **Duty days (`Duty_Day`):** add and delete; a duplicate date for the same pharmacy is rejected (MySQL error 1062)
- **Validation:** license/diploma no 3–20 letters/digits/`-`, name 2–100 chars, city and district 2–50 chars, phone 7–20 chars, graduation year 1950 to the current year, valid duty date, owner must exist and be free
- **Sample data:** Pharmacist, Pharmacy and Duty_Day sections of `database/seed.sql`

### Ece Gönüldaş — Medicines & Stock (MySQL)
Implemented the MySQL-backed Medicine and Stock page, supporting create, read, update and delete operations, medicine name/active ingredient search, manufacturer selection, pharmacy-based inventory filtering, expiration dates and box quantities. Added input validation, deletion confirmation, success/error messages, and database constraint handling. Prepared example data scripts for Manufacturer, Medicine and Stock.
- Files: `routes/medicines.py`, `routes/medicine_validation.py`, `templates/medicines/`, `static/medicine.css`
- Deleting a medicine also deletes its stock (`ON DELETE CASCADE`), but is blocked with a readable message when the medicine is on a prescription (`ON DELETE RESTRICT`, MySQL error 1451)
- Validation unit tests: `python -m unittest discover -s tests -v`

### Egemen Kuş — Prescriptions (MySQL)
Tables: `Prescription` and `Prescription_Medicine`. Files: `routes/prescriptions.py`, `templates/prescriptions/`.
- **Create:** new prescription form; doctor, patient and pharmacy are chosen from dropdowns filled from MySQL; the next free e-code (e.g. `ERX-0007`) is suggested; pharmacy can be left empty ("not dispensed yet")
- **Read:** list with color badges and medicine count; filter by color, issue-date range and dispensed / not dispensed; text search in e-code, patient and doctor name
- **Detail page:** prescription info (doctor, hospital, patient, pharmacy) and its medicines with dosage, box count, price and total
- **Update:** edit date, color, doctor, patient and pharmacy (the e-code is the primary key and stays fixed)
- **Delete:** with confirmation dialog that says how many medicine lines are removed with it (`ON DELETE CASCADE`)
- **Medicines on a prescription (`Prescription_Medicine`):** add a medicine with dosage and box count; remove it with confirmation
- **Validation:** e-code format (3–20 letters/digits/`-`), duplicate e-code (MySQL error 1062), valid date not in the future and not before the patient's birth date, color must be one of the 5 ENUM values, doctor/patient/pharmacy must exist; dosage 1–50 chars, box count 1–99, the same medicine cannot be added twice to one prescription
- **Sample data:** Hospital, Doctor, Patient, Prescription, Prescription_Medicine sections of `database/seed.sql`

## 5. Testing (screenshots)

Each member adds screenshots for their page: insert, retrieve, search/filter, update, delete, invalid input — plus MongoDB Compass / MySQL Workbench evidence.

### Pharmacy Reviews (MongoDB) — Onur Tekin

| Test | Result | Screenshot |
|---|---|---|
| Retrieve all reviews | List shows all documents, newest first, pharmacy names read from MySQL | ![](screenshots/reviews/1-list.png) |
| Insert — form | Pharmacy, patient, rating, tags, comment filled in | ![](screenshots/reviews/2-create-form.png) |
| Insert — result | "Review added." and the new review appears at the top | ![](screenshots/reviews/3-create-success.png) |
| Search / filter | Min rating 4+ → only 4★ and 5★ reviews (6 shown) | ![](screenshots/reviews/4-filter.png) |
| Update | Comment edited → "Review updated." | ![](screenshots/reviews/5-update.png) |
| Delete — confirmation | Confirmation dialog before deleting | ![](screenshots/reviews/6-delete-confirm.png) |
| Delete — result | "Review deleted." and the review is gone | ![](screenshots/reviews/7-delete-success.png) |
| Invalid input | Empty form → 4 validation errors, nothing saved | ![](screenshots/reviews/8-invalid.png) |
| Database evidence | `pharmacy_nosql.reviews` in MongoDB Compass: 7 documents with all fields | ![](screenshots/reviews/9-mongodb.png) |

### Pharmacies (MySQL) — Altyn Jytdanova

| Test | Result | Screenshot |
|---|---|---|
| Retrieve all pharmacies | List shows all pharmacies with their owners | ![](screenshots/pharmacies/1-list.png) |
| Search / filter | City = Istanbul → only the 3 pharmacies in Istanbul are shown | ![](screenshots/pharmacies/2-search.png) |
| Insert — form | License no, name, city, district and owner filled in | ![](screenshots/pharmacies/3-create-form.png) |
| Insert — result | "Pharmacy added." and the new pharmacy appears in the list | ![](screenshots/pharmacies/4-create-success.png) |
| Update | Name edited (license no is locked) → "Pharmacy updated." | ![](screenshots/pharmacies/5-update.png) |
| Delete — confirmation | Confirmation dialog warns that the pharmacy's stock and duty days are deleted too | ![](screenshots/pharmacies/6-delete-confirm.png) |
| Delete — result | "Pharmacy deleted." and the pharmacy is gone | ![](screenshots/pharmacies/7-delete-success.png) |
| Invalid input | License no that already exists → error message, nothing saved | ![](screenshots/pharmacies/8-invalid.png) |
| Database constraint | Deleting a pharmacist who owns a pharmacy is blocked with a clear message | ![](screenshots/pharmacies/9-restrict.png) |
| Database evidence | `SELECT * FROM Pharmacy` in MySQL Workbench shows the rows saved by the app | ![](screenshots/pharmacies/10-workbench.png) |
| Delete — database evidence | The same query after the delete: 5 rows instead of 6, the deleted pharmacy is gone | ![](screenshots/pharmacies/11-workbench-delete.png) |

### Medicines & Stock (MySQL) — Ece Gönüldaş

| Test | Result | Screenshot |
|---|---|---|
| Medicine — retrieve | All 8 sample medicines are displayed with barcode, active ingredient, form, price and manufacturer. | ![](screenshots/medicines/01-medicine-list.png) |
| Stock — retrieve | The inventory lists 10 stock records before any test changes. | ![](screenshots/medicines/02-stock-list.png) |
| Stock — details | Expiration dates, box counts, an expired batch, a zero-stock batch and the add-stock form are visible. | ![](screenshots/medicines/03-stock-details.png) |
| Medicine — insert form | Test Aspirin (barcode 9990000000001) is entered at 55.00 TL with Demo Pharma A selected. | ![](screenshots/medicines/04-medicine-create-form.png) |
| Medicine — insert result | Test Aspirin appears in the list; the medicine count increases from 8 to 9. | ![](screenshots/medicines/05-medicine-create-success.png) |
| Medicine — update form | The existing 55.00 TL price is changed to 75.00 TL in the edit form. | ![](screenshots/medicines/06-medicine-update-form.png) |
| Medicine — update result | The list displays the updated price of 75.00 TL. | ![](screenshots/medicines/07-medicine-update-result.png) |
| Medicine — duplicate input | A second medicine is entered using the existing Test Aspirin barcode. | ![](screenshots/medicines/08-medicine-duplicate-form.png) |
| Medicine — duplicate rejection | The duplicate primary key is rejected with a readable error; the list remains at 9 records. | ![](screenshots/medicines/09-medicine-duplicate-error.png) |
| RESTRICT — confirmation | The confirmation dialog warns that medicines used in prescriptions cannot be deleted. | ![](screenshots/medicines/10-medicine-delete-confirm.png) |
| RESTRICT — result | Deleting Demo Paracetamol is blocked because it is referenced by a prescription; 9 medicines remain. | ![](screenshots/medicines/11-medicine-restrict-error.png) |
| Stock — insert form | Hayat Eczanesi (LIC-34-001), Test Aspirin, 2028-12-31 and 50 boxes are entered. | ![](screenshots/medicines/12-stock-create-form.png) |
| Stock — insert result | The new batch appears with the correct pharmacy, expiration date and 50 boxes. | ![](screenshots/medicines/13-stock-create-result.png) |
| Stock — filter | Selecting Hayat Eczanesi returns only its 3 stock records. | ![](screenshots/medicines/14-stock-filter.png) |
| Stock — update form | The Test Aspirin batch is edited from 50 to 35 boxes. | ![](screenshots/medicines/15-stock-update-form.png) |
| Stock — update result | The updated batch shows 35 boxes; the total remains 11 stock records. | ![](screenshots/medicines/16-stock-update-result.png) |
| Stock — invalid input | A negative box count of -5 is entered. | ![](screenshots/medicines/17-stock-invalid-form.png) |
| Stock — validation result | Browser validation prevents submission because the minimum box count is 0; no negative batch is added. | ![](screenshots/medicines/18-stock-invalid-warning.png) |
| MySQL — persistence evidence | MySQL CLI queries confirm Test Aspirin at 75.00 TL and its Hayat Eczanesi stock at 35 boxes, expiring 2028-12-31. | ![](screenshots/medicines/19-mysql-database-evidence.png) |
| Stock — delete confirmation | The dialog identifies the Test Aspirin batch and its pharmacy and expiration date. | ![](screenshots/medicines/20-stock-delete-confirm.png) |
| Stock — delete result | Test Aspirin stock disappears and the inventory count drops from 11 to 10. | ![](screenshots/medicines/21-stock-delete-result.png) |
| Medicine — delete confirmation | The confirmation dialog is displayed before deleting Test Aspirin. | ![](screenshots/medicines/22-medicine-delete-confirm.png) |
| Medicine — delete result | The medicine is removed successfully; the medicine count drops from 9 to 8. | ![](screenshots/medicines/23-medicine-delete-result.png) |
| CASCADE — confirmation | Demo Vitamin C is selected for deletion along with its related stock. | ![](screenshots/medicines/24-cascade-delete-confirm.png) |
| CASCADE — medicine result | Demo Vitamin C is removed and the medicine count drops from 8 to 7. | ![](screenshots/medicines/25-cascade-medicine-result.png) |
| CASCADE — stock result | The associated Vitamin C stock disappears automatically; the stock count drops from 10 to 9. | ![](screenshots/medicines/26-cascade-stock-result.png) |
| Medicine — name search | Searching for Demo Paracetamol returns exactly one medicine. | ![](screenshots/medicines/27-medicine-name-search.png) |
| Medicine — matching search | Searching for Omeprazole returns exactly one medicine; the term matches both name and ingredient. | ![](screenshots/medicines/28-medicine-ingredient-search.png) |
| Automated validation tests | All 7 unit tests pass (OK), including valid and invalid fields, prices, stock keys and boundary values. | ![](screenshots/medicines/29-python-unit-tests.png) |
| Medicine — no results | Searching for Acid before re-adding Test Aspirin returns 0 records and displays No medicines found. | ![](screenshots/medicines/30-medicine-search-no-results.png) |
| Medicine — active ingredient search | After re-adding Test Aspirin, searching for Acid returns it through its active ingredient, Acetylsalicylic acid, not its medicine name. | ![](screenshots/medicines/31-medicine-active-ingredient-only.png) |

### Prescriptions (MySQL) — Egemen Kuş

The same Workbench query is used for every MySQL check:
`SELECT p.e_code, p.issue_date, p.color, p.pharmacy_license_no, pm.barcode, pm.dosage, pm.box_count FROM pharmacy_db.Prescription p LEFT JOIN pharmacy_db.Prescription_Medicine pm ON pm.e_code = p.e_code WHERE p.e_code = 'ERX-0007';`

| Test | Result | Screenshot |
|---|---|---|
| Retrieve all prescriptions | List shows all 6 sample prescriptions with color badges, doctor, patient, pharmacy and medicine count | ![](screenshots/prescriptions/1-list.png) |
| Insert — form | E-code ERX-0007 suggested; color, doctor, patient chosen from dropdowns filled from MySQL | ![](screenshots/prescriptions/2-create-form.png) |
| Insert — result | Prescription created, then Demo Ibuprofen 200 mg (2 boxes) added → "added to ERX-0007", total 137.00 ₺ | ![](screenshots/prescriptions/3-create-success.png) |
| Insert — MySQL evidence | Workbench: ERX-0007 stored with color Orange, no pharmacy (NULL) and its medicine line | ![](screenshots/prescriptions/4-create-mysql.png) |
| Search / filter | Color White + issued 01.12.2026–08.12.2026 → only ERX-0004, ERX-0002, ERX-0001 (3 shown) | ![](screenshots/prescriptions/5-filter.png) |
| Update | Color changed to Purple and pharmacy set to Hayat Eczanesi → "Prescription ERX-0007 updated." | ![](screenshots/prescriptions/6-update.png) |
| Update — MySQL evidence | Workbench: same row now has color Purple and pharmacy LIC-34-001 | ![](screenshots/prescriptions/7-update-mysql.png) |
| Delete — confirmation | Dialog warns that the prescription's medicine line is deleted too | ![](screenshots/prescriptions/8-delete-confirm.png) |
| Delete — MySQL evidence | Workbench: query returns 0 records; the prescription and its Prescription_Medicine row are gone (ON DELETE CASCADE) | ![](screenshots/prescriptions/9-delete-mysql.png) |
| Invalid input | Empty form → 5 validation errors (e-code, date, color, doctor, patient), nothing saved | ![](screenshots/prescriptions/10-invalid.png) |

---

## For team members: how to build your page

1. Your files are already there: `routes/<your page>.py` and `templates/<your page>/index.html`. The list (Read) works already.
2. Copy the pattern from `routes/reviews.py` + `templates/reviews/` (form, validation, flash, delete).
3. MySQL write example:
   ```python
   import mysql.connector
   from db import execute, mysql_error_message
   try:
       execute("DELETE FROM Pharmacy WHERE license_no = %s", (license_no,))
       flash("Pharmacy deleted.", "success")
   except mysql.connector.Error as err:
       flash(mysql_error_message(err), "danger")   # e.g. RESTRICT foreign key
   ```
   Always use `%s` parameters, never build SQL with f-strings from user input.
4. Delete buttons: `<form method="post" class="js-confirm-delete" data-confirm="Delete X?">` — the confirmation pops up automatically.
5. Sample data: add rows only in **your section** of `database/seed.sql`, then run `python init_db.py`.
6. Only edit your own route/template files; ask Onur before changing `base.html`, `db.py` or `style.css`.
