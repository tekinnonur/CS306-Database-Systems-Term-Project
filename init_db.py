"""Create and fill both databases from scratch.

    python init_db.py

MySQL  : runs database/schema.sql (drops + recreates pharmacy_db) then database/seed.sql
MongoDB: drops the `reviews` collection and loads database/mongo_seed.json
Safe to run again at any time to reset everything to the sample data.
"""
import json
from datetime import datetime
from pathlib import Path

from db import MONGO_DATABASE, MYSQL_DATABASE, get_mongo_db, get_mysql

BASE = Path(__file__).parent / "database"


def sql_statements(path):
    """Split a .sql file into statements. Full-line -- comments are dropped;
    inline comments are left for MySQL to ignore. (Do not put ';' inside strings.)"""
    lines = [l for l in path.read_text(encoding="utf-8").splitlines()
             if not l.strip().startswith("--")]
    stmts = [s.strip() for s in "\n".join(lines).split(";")]
    return [s for s in stmts if s and not all(l.strip().startswith("--") or not l.strip()
                                              for l in s.splitlines())]


def init_mysql():
    conn = get_mysql(with_database=False)
    cur = conn.cursor()
    for file in ("schema.sql", "seed.sql"):
        for stmt in sql_statements(BASE / file):
            cur.execute(stmt)
        conn.commit()
        print(f"  ran {file}")
    cur.execute(f"USE {MYSQL_DATABASE}")
    for table in ("Pharmacy", "Medicine", "Stock", "Prescription", "Duty_Day"):
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"  {table}: {cur.fetchone()[0]} rows")
    conn.close()


def init_mongo():
    db = get_mongo_db()
    db.reviews.drop()
    docs = json.loads((BASE / "mongo_seed.json").read_text(encoding="utf-8"))
    for d in docs:
        d["created_at"] = datetime.fromisoformat(d["created_at"])
        d["updated_at"] = d["created_at"]
    db.reviews.insert_many(docs)
    db.reviews.create_index("pharmacy_license_no")
    print(f"  {MONGO_DATABASE}.reviews: {db.reviews.count_documents({})} documents")


if __name__ == "__main__":
    print("MySQL:")
    init_mysql()
    print("MongoDB:")
    init_mongo()
    print("Done. Start the app with: python app.py")
