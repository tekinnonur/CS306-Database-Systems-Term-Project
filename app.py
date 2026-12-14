"""Pharmacy Management System - Group 28 - web application entry point.

Run:  python app.py   ->  http://127.0.0.1:5000
"""
import os

from flask import Flask, render_template

from db import query, get_mongo_db
from routes.medicines import bp as medicines_bp
from routes.pharmacies import bp as pharmacies_bp
from routes.prescriptions import bp as prescriptions_bp
from routes.reviews import bp as reviews_bp

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-only-change-me")

app.register_blueprint(pharmacies_bp)      # Altyn
app.register_blueprint(medicines_bp)       # Ece
app.register_blueprint(prescriptions_bp)   # Egemen
app.register_blueprint(reviews_bp)         # Onur (MongoDB)


@app.route("/")
def home():
    """Dashboard: a few counts from both databases, proves both connections work."""
    counts, errors = {}, []
    try:
        for table in ("Pharmacy", "Medicine", "Prescription", "Stock"):
            counts[table] = query(f"SELECT COUNT(*) AS n FROM {table}", one=True)["n"]
    except Exception as e:  # noqa: BLE001 - show any connection problem on the page
        errors.append(f"MySQL: {e}")
    try:
        counts["Reviews"] = get_mongo_db().reviews.count_documents({})
    except Exception as e:  # noqa: BLE001
        errors.append(f"MongoDB: {e}")
    return render_template("index.html", counts=counts, errors=errors)


if __name__ == "__main__":
    app.run(debug=True)
