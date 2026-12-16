from datetime import date
from decimal import Decimal, InvalidOperation


def text_field(form, key, label, limit=120):
    value = form.get(key, '').strip()
    if not value or len(value) > limit:
        raise ValueError(f'{label} must contain 1–{limit} characters.')
    return value


def integer_field(form, key, label, minimum=1):
    try:
        value = int(form.get(key, ''))
        if not minimum <= value <= 2147483647:
            raise ValueError
    except (ValueError, TypeError):
        raise ValueError(f'{label} must be a whole number between {minimum} and 2147483647.') from None
    return value


def date_field(form, key):
    try:
        raw = form.get(key, '')
        value = date.fromisoformat(raw)
        if value.isoformat() != raw or value.year < 1000:
            raise ValueError
        return value
    except (ValueError, TypeError):
        raise ValueError('Enter a valid expiration date (YYYY-MM-DD).') from None


def price_field(form):
    try:
        value = Decimal(form.get('price', '').strip())
        if not value.is_finite() or not 0 <= value <= Decimal('99999999.99') or value != value.quantize(Decimal('0.01')):
            raise ValueError
        return value.quantize(Decimal('0.01'))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError('Price must be between 0 and 99999999.99 with at most two decimal places.') from None


def medicine_fields(form):
    return (text_field(form, 'barcode', 'Barcode', 20),
            text_field(form, 'name', 'Medicine name', 100),
            text_field(form, 'active_ingredient', 'Active ingredient', 100),
            text_field(form, 'form', 'Medicine form', 30),
            price_field(form),
            text_field(form, 'manufacturer_name', 'Manufacturer', 100))


def stock_fields(form):
    return (*stock_key(form), integer_field(form, 'box_count', 'Box count', 0))


def stock_key(form, prefix=''):
    return (text_field(form, prefix+'license_no', 'Pharmacy license', 20),
            text_field(form, prefix+'barcode', 'Barcode', 20),
            date_field(form, prefix+'expiration_date'))
