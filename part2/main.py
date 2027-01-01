"""Pharmacy Management System - Agentic Database (CS306 Project Part 2, Group 28)

Start the whole application with:

    python main.py

then open the address that is printed (default http://127.0.0.1:5000).
"""
import os

try:  # optional: values can also come from a .env file next to this one
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ============================================================================
#  SETTINGS - edit only this section
#  (each value can also be set as an environment variable / in a .env file)
# ============================================================================

# OpenRouter (https://openrouter.ai/keys)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "PASTE_YOUR_OPENROUTER_API_KEY_HERE")
MODEL_NAME = os.getenv("MODEL_NAME", "nvidia/nemotron-3-ultra-550b-a55b:free")

# MySQL - use the READ-ONLY account (SELECT only), never root
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "pharmacy_reader")
DB_PASSWORD = os.getenv("DB_PASSWORD", "PASTE_READ_ONLY_PASSWORD_HERE")
DB_NAME = os.getenv("DB_NAME", "pharmacy_db")

# Web server (runs only on this computer)
APP_HOST = "127.0.0.1"
APP_PORT = int(os.getenv("APP_PORT", "5000"))

# ============================================================================
#  End of settings - nothing below needs to be changed
# ============================================================================

from agent import SqlAgent          # noqa: E402
from database import Database       # noqa: E402
from server import create_app       # noqa: E402


def main():
    db = Database(host=DB_HOST, port=DB_PORT, user=DB_USER,
                  password=DB_PASSWORD, database=DB_NAME)
    agent = SqlAgent(api_key=OPENROUTER_API_KEY, model=MODEL_NAME, db=db)
    app = create_app(db, agent)

    print("=" * 60)
    print(" Pharmacy Agentic Database is running")
    print(f" Open in your browser:  http://{APP_HOST}:{APP_PORT}")
    print(f" Model: {MODEL_NAME}   Database: {DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}")
    print(" Press Ctrl+C to stop.")
    print("=" * 60)
    app.run(host=APP_HOST, port=APP_PORT, debug=False, threaded=True)


if __name__ == "__main__":
    main()
