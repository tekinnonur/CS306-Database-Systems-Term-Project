"""Pharmacy Reviews page - MongoDB component (Onur Tekin).

Collection `reviews`, one document per review:
{
  _id:                 ObjectId,
  pharmacy_license_no: str        # refers to Pharmacy.license_no in MySQL
  patient_name:        str
  rating:              int (1-5)
  comment:             str
  tags:                [str]      # e.g. ["friendly", "fast"]
  created_at:          datetime
  updated_at:          datetime
}

This file is also the reference pattern for a full CRUD page:
list + search/filter (Read), form (Create/Update), delete with confirmation.
"""
import re
from datetime import datetime

from bson import ObjectId
from bson.errors import InvalidId
from flask import Blueprint, flash, redirect, render_template, request, url_for

from db import get_mongo_db, query

bp = Blueprint("reviews", __name__, url_prefix="/reviews")

ALLOWED_TAGS = ["friendly", "fast", "well-stocked", "clean", "helpful", "slow", "crowded"]


def _pharmacies():
    """License no -> name map from MySQL, used for the dropdown and the table."""
    rows = query("SELECT license_no, name, city FROM Pharmacy ORDER BY name")
    return {r["license_no"]: f'{r["name"]} ({r["city"]})' for r in rows}


def _validate(form, pharmacies):
    """Return (document, errors). Document is only valid when errors is empty."""
    errors = []
    license_no = form.get("pharmacy_license_no", "").strip()
    patient_name = form.get("patient_name", "").strip()
    comment = form.get("comment", "").strip()
    tags = [t for t in form.getlist("tags") if t in ALLOWED_TAGS]

    if license_no not in pharmacies:
        errors.append("Please select an existing pharmacy.")
    if not 2 <= len(patient_name) <= 100:
        errors.append("Patient name must be between 2 and 100 characters.")
    try:
        rating = int(form.get("rating", ""))
        if not 1 <= rating <= 5:
            raise ValueError
    except ValueError:
        rating = None
        errors.append("Rating must be a whole number from 1 to 5.")
    if not 5 <= len(comment) <= 1000:
        errors.append("Comment must be between 5 and 1000 characters.")

    doc = {
        "pharmacy_license_no": license_no,
        "patient_name": patient_name,
        "rating": rating,
        "comment": comment,
        "tags": tags,
    }
    return doc, errors


def _object_id(review_id):
    try:
        return ObjectId(review_id)
    except (InvalidId, TypeError):
        return None


# ------------------------------------------------------------------ READ
@bp.route("/")
def index():
    pharmacies = _pharmacies()
    f_pharmacy = request.args.get("pharmacy", "")
    f_min_rating = request.args.get("min_rating", "")
    f_text = request.args.get("q", "").strip()
    f_tag = request.args.get("tag", "")

    mongo_filter = {}
    if f_pharmacy:
        mongo_filter["pharmacy_license_no"] = f_pharmacy
    if f_min_rating in {"1", "2", "3", "4", "5"}:   # only valid ratings; anything else is ignored
        mongo_filter["rating"] = {"$gte": int(f_min_rating)}
    else:
        f_min_rating = ""
    if f_text:
        mongo_filter["$or"] = [
            {"comment": {"$regex": re.escape(f_text), "$options": "i"}},
            {"patient_name": {"$regex": re.escape(f_text), "$options": "i"}},
        ]
    if f_tag:
        mongo_filter["tags"] = f_tag

    reviews = list(get_mongo_db().reviews.find(mongo_filter).sort("created_at", -1))
    return render_template(
        "reviews/index.html",
        reviews=reviews,
        pharmacies=pharmacies,
        tags=ALLOWED_TAGS,
        filters={"pharmacy": f_pharmacy, "min_rating": f_min_rating, "q": f_text, "tag": f_tag},
    )


# ---------------------------------------------------------------- CREATE
@bp.route("/new", methods=["GET", "POST"])
def create():
    pharmacies = _pharmacies()
    if request.method == "POST":
        doc, errors = _validate(request.form, pharmacies)
        if errors:
            for e in errors:
                flash(e, "danger")
            return render_template("reviews/form.html", review=doc, pharmacies=pharmacies,
                                   tags=ALLOWED_TAGS, mode="create"), 400
        now = datetime.now()
        doc["created_at"] = now
        doc["updated_at"] = now
        get_mongo_db().reviews.insert_one(doc)
        flash("Review added.", "success")
        return redirect(url_for("reviews.index"))
    return render_template("reviews/form.html", review={}, pharmacies=pharmacies,
                           tags=ALLOWED_TAGS, mode="create")


# ---------------------------------------------------------------- UPDATE
@bp.route("/<review_id>/edit", methods=["GET", "POST"])
def edit(review_id):
    oid = _object_id(review_id)
    col = get_mongo_db().reviews
    review = col.find_one({"_id": oid}) if oid else None
    if review is None:
        flash("Review not found.", "danger")
        return redirect(url_for("reviews.index"))

    pharmacies = _pharmacies()
    if request.method == "POST":
        doc, errors = _validate(request.form, pharmacies)
        if errors:
            for e in errors:
                flash(e, "danger")
            doc["_id"] = oid
            return render_template("reviews/form.html", review=doc, pharmacies=pharmacies,
                                   tags=ALLOWED_TAGS, mode="edit"), 400
        doc["updated_at"] = datetime.now()
        col.update_one({"_id": oid}, {"$set": doc})
        flash("Review updated.", "success")
        return redirect(url_for("reviews.index"))
    return render_template("reviews/form.html", review=review, pharmacies=pharmacies,
                           tags=ALLOWED_TAGS, mode="edit")


# ---------------------------------------------------------------- DELETE
@bp.route("/<review_id>/delete", methods=["POST"])
def delete(review_id):
    oid = _object_id(review_id)
    result = get_mongo_db().reviews.delete_one({"_id": oid}) if oid else None
    if result is not None and result.deleted_count == 1:
        flash("Review deleted.", "success")
    else:
        flash("Review not found.", "danger")
    return redirect(url_for("reviews.index"))
