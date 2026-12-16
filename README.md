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

### Altyn Jytdanova — Pharmacies
_TODO_

### Ece Gönüldaş — Medicines & Stock
_TODO_

### Egemen Kuş — Prescriptions
_TODO_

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

### Pharmacies — Altyn Jytdanova
_TODO_

### Medicines & Stock — Ece Gönüldaş
_TODO_

### Prescriptions — Egemen Kuş
_TODO_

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
