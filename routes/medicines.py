"""Medicines & Stock page - MySQL (Ece Gönüldaş).

Medicine & Stock Flask blueprint. SQL identifiers match Group28_phase2.sql.
Tables: Manufacturer (dropdown), Medicine (CRUD + search), Stock (CRUD + pharmacy filter).
Validation helpers are in routes/medicine_validation.py (tests: tests/test_medicine_validation.py).
"""
from datetime import date
import hmac
import secrets
from contextlib import contextmanager
from flask import (Blueprint, current_app, flash, redirect, render_template,
                   request, session, url_for, abort)
from mysql.connector import Error
from db import get_mysql
from routes.medicine_validation import medicine_fields, stock_fields, stock_key, text_field

bp = Blueprint('medicines', __name__, url_prefix='/medicines')

@contextmanager
def cursor(write=False):
    # A NEW mysql.connector connection for this operation (shared helper in db.py).
    connection = get_mysql()
    try:
        cur = connection.cursor(dictionary=True)
        try:
            yield cur
            if write:
                connection.commit()
        finally:
            cur.close()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def fetch(sql, params=()):
    with cursor() as cur:
        cur.execute(sql, params)
        return cur.fetchall()


def execute(sql, params, *, check=None):
    with cursor(write=True) as cur:
        if check is not None:
            cur.execute(*check)
            if cur.fetchone() is None:
                raise ValueError('The selected record no longer exists.')
        cur.execute(sql, params)
        return cur.rowcount


def token():
    if 'medicine_csrf' not in session:
        session['medicine_csrf'] = secrets.token_hex(32)
    return session['medicine_csrf']

@bp.before_request
def check_csrf():
    if request.method == 'POST':
        expected = session.get('medicine_csrf', '')
        supplied = request.form.get('csrf_token', '')
        if not expected or not hmac.compare_digest(expected.encode(), supplied.encode()):
            abort(400, 'Invalid form token. Reload the page and try again.')


def db_message(exc):
    if exc.errno == 1451:
        return 'This medicine is referenced by a prescription and cannot be deleted. Remove the prescription reference first.'
    if exc.errno == 1452:
        return 'The selected manufacturer, medicine or pharmacy does not exist.'
    if exc.errno == 1062:
        return 'A record with the same key already exists.'
    if exc.errno in (1048, 1264, 1292, 1406, 3819):
        return 'The submitted values violate a database constraint.'
    current_app.logger.error('Medicine database error: %s', exc.errno)
    return 'Database operation failed. Please try again or contact the administrator.'


def action(work, message, anchor):
    try:
        work()
        flash(message, 'success')
    except ValueError as exc:
        flash(str(exc), 'danger')
    except Error as exc:
        flash(db_message(exc), 'danger')
    return redirect(url_for('medicines.index', _anchor=anchor))

@bp.get('/')
def index():
    q = request.args.get('q', '').strip()[:120]
    pharmacy = request.args.get('pharmacy', '').strip()[:20]
    edit_m = edit_s = None
    try:
        manufacturers = fetch('SELECT name, country FROM Manufacturer ORDER BY name')
        choices = fetch('SELECT barcode, name FROM Medicine ORDER BY name, barcode')
        pharmacies = fetch('SELECT license_no, name FROM Pharmacy ORDER BY name, license_no')
        medicines = fetch('''SELECT m.barcode, m.name, m.active_ingredient,
              m.form, m.price, m.manufacturer_name FROM Medicine m
              JOIN Manufacturer f ON f.name=m.manufacturer_name
              WHERE (%s = '' OR m.name LIKE %s OR m.active_ingredient LIKE %s)
              ORDER BY m.name, m.barcode''', (q, '%'+q+'%', '%'+q+'%'))
        stocks = fetch('''SELECT s.license_no, s.barcode, s.expiration_date,
              s.box_count, p.name AS pharmacy_name, m.name AS medicine_name FROM Stock s
              JOIN Pharmacy p ON p.license_no=s.license_no
              JOIN Medicine m ON m.barcode=s.barcode
              WHERE (%s = '' OR s.license_no = %s)
              ORDER BY p.name, m.name, s.expiration_date''', (pharmacy, pharmacy))
        if 'edit_medicine' in request.args:
            mid = text_field(request.args, 'edit_medicine', 'Barcode', 20)
            rows = fetch('SELECT barcode, name, active_ingredient, form, price, manufacturer_name FROM Medicine WHERE barcode=%s', (mid,))
            edit_m = rows[0] if rows else None
            if not edit_m:
                flash('Medicine not found.', 'danger')
        if 'edit_stock' in request.args:
            key = stock_key(request.args)
            rows = fetch('SELECT license_no, barcode, expiration_date, box_count FROM Stock WHERE license_no=%s AND barcode=%s AND expiration_date=%s', key)
            edit_s = rows[0] if rows else None
            if not edit_s:
                flash('Stock record not found.', 'danger')
    except ValueError as exc:
        flash(str(exc), 'danger')
        return redirect(url_for('medicines.index'))
    except Error as exc:
        flash(db_message(exc), 'danger')
        return render_template('medicines/unavailable.html'), 503
    return render_template('medicines/index.html', medicines=medicines, stocks=stocks,
                           manufacturers=manufacturers, choices=choices, pharmacies=pharmacies,
                           q=q, pharmacy=pharmacy, edit_m=edit_m, edit_s=edit_s,
                           csrf_token=token(), today=date.today())

@bp.post('/create')
def create():
    return action(lambda: execute('INSERT INTO Medicine (barcode, name, active_ingredient, form, price, manufacturer_name) VALUES (%s,%s,%s,%s,%s,%s)', medicine_fields(request.form)), 'Medicine added.', 'medicines')

@bp.post('/update')
def update():
    def work():
        old = text_field(request.form, 'old_barcode', 'Original barcode', 20)
        execute('UPDATE Medicine SET barcode=%s, name=%s, active_ingredient=%s, form=%s, price=%s, manufacturer_name=%s WHERE barcode=%s',
                (*medicine_fields(request.form), old), check=('SELECT barcode FROM Medicine WHERE barcode=%s FOR UPDATE', (old,)))
    return action(work, 'Medicine updated.', 'medicines')

@bp.post('/delete')
def delete():
    def work():
        barcode = text_field(request.form, 'barcode', 'Barcode', 20)
        execute('DELETE FROM Medicine WHERE barcode=%s', (barcode,), check=('SELECT barcode FROM Medicine WHERE barcode=%s FOR UPDATE', (barcode,)))
    return action(work, 'Medicine deleted. Related stock records were also removed, if any.', 'medicines')

STOCK_WHERE = ' WHERE license_no=%s AND barcode=%s AND expiration_date=%s'

@bp.post('/stock/create')
def create_stock():
    return action(lambda: execute('INSERT INTO Stock (license_no, barcode, expiration_date, box_count) VALUES (%s,%s,%s,%s)', stock_fields(request.form)), 'Stock added.', 'stock')

@bp.post('/stock/update')
def update_stock():
    def work():
        old = stock_key(request.form, 'old_')
        execute('UPDATE Stock SET license_no=%s, barcode=%s, expiration_date=%s, box_count=%s'+STOCK_WHERE,
                (*stock_fields(request.form),*old), check=('SELECT barcode FROM Stock'+STOCK_WHERE+' FOR UPDATE',old))
    return action(work, 'Stock updated.', 'stock')

@bp.post('/stock/delete')
def delete_stock():
    def work():
        key = stock_key(request.form)
        execute('DELETE FROM Stock'+STOCK_WHERE,key, check=('SELECT barcode FROM Stock'+STOCK_WHERE+' FOR UPDATE',key))
    return action(work, 'Stock deleted.', 'stock')
