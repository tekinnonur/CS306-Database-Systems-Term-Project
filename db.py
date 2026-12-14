"""Shared database helpers. Every page uses these; nobody opens their own connection.

MySQL  -> query(), execute(), mysql_error_message()
MongoDB -> get_mongo_db()
"""
import os

import mysql.connector
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

MYSQL_CONFIG = {
    "host": os.getenv("MYSQL_HOST", "localhost"),
    "port": int(os.getenv("MYSQL_PORT", "3306")),
    "user": os.getenv("MYSQL_USER", "root"),
    "password": os.getenv("MYSQL_PASSWORD", ""),
}
MYSQL_DATABASE = os.getenv("MYSQL_DATABASE", "pharmacy_db")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DATABASE = os.getenv("MONGO_DATABASE", "pharmacy_nosql")


# ---------------------------------------------------------------- MySQL
def get_mysql(with_database=True):
    """Open a new MySQL connection (closed by the caller / helpers below)."""
    config = dict(MYSQL_CONFIG)
    if with_database:
        config["database"] = MYSQL_DATABASE
    return mysql.connector.connect(**config)


def query(sql, params=(), one=False):
    """Run a SELECT and return rows as dicts (or a single dict / None if one=True)."""
    conn = get_mysql()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(sql, params)
        rows = cur.fetchall()
        return (rows[0] if rows else None) if one else rows
    finally:
        conn.close()


def execute(sql, params=()):
    """Run INSERT / UPDATE / DELETE, commit, and return the number of affected rows.
    Raises mysql.connector.Error on failure -> catch it and use mysql_error_message()."""
    conn = get_mysql()
    try:
        cur = conn.cursor()
        cur.execute(sql, params)
        conn.commit()
        return cur.rowcount
    finally:
        conn.close()


def mysql_error_message(err):
    """Turn a MySQL error into a message that can be shown to the user."""
    errno = getattr(err, "errno", None)
    if errno == 1062:
        return "A record with this key already exists."
    if errno == 1451:
        return "This record cannot be deleted or changed because other records depend on it."
    if errno == 1452:
        return "A referenced record does not exist (check the selected values)."
    if errno in (1406, 1264):
        return "A value is too long or out of range."
    return f"Database error: {getattr(err, 'msg', str(err))}"


# ---------------------------------------------------------------- MongoDB
_mongo_client = None


def get_mongo_db():
    """Return the MongoDB database object (client is created once and reused)."""
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
    return _mongo_client[MONGO_DATABASE]
