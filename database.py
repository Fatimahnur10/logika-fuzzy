import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).with_name("fuzzyhouse.db")
SCHEMA_PATH = Path(__file__).with_name("schema.sql")
SEED_PATH = Path(__file__).with_name("seed.sql")


@contextmanager
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.executescript(SEED_PATH.read_text(encoding="utf-8"))


def add_house(address, bedrooms, building_area, land_area, actual_price=None, source="Input pengguna"):
    with get_connection() as conn:
        cur = conn.execute("INSERT INTO houses(address,bedrooms,building_area,land_area,actual_price,source) VALUES(?,?,?,?,?,?)",
                           (address, bedrooms, building_area, land_area, actual_price, source))
        return cur.lastrowid


def save_prediction(house_id, result):
    with get_connection() as conn:
        cur = conn.execute("INSERT INTO predictions(house_id,predicted_price,active_rules,total_alpha) VALUES(?,?,?,?)",
                           (house_id, result["harga_prediksi"], result["rules_aktif"], result["total_alpha"]))
        return cur.lastrowid


def save_house_prediction(address, bedrooms, building_area, land_area, actual_price, result):
    with get_connection() as conn:
        cur = conn.execute(
            """INSERT INTO houses(address,bedrooms,building_area,land_area,actual_price,source)
            VALUES(?,?,?,?,?,'Input pengguna')""",
            (address, bedrooms, building_area, land_area, actual_price),
        )
        house_id = cur.lastrowid
        cur = conn.execute(
            """INSERT INTO predictions(house_id,predicted_price,active_rules,total_alpha)
            VALUES(?,?,?,?)""",
            (house_id, result["harga_prediksi"], result["rules_aktif"], result["total_alpha"]),
        )
        return house_id, cur.lastrowid


def fetch_houses():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM houses ORDER BY id DESC").fetchall()


def fetch_history():
    with get_connection() as conn:
        return conn.execute("""SELECT p.*, h.address, h.bedrooms, h.building_area, h.land_area
        FROM predictions p LEFT JOIN houses h ON h.id=p.house_id ORDER BY p.id DESC""").fetchall()


def fetch_rules():
    with get_connection() as conn:
        return conn.execute(
            "SELECT * FROM fuzzy_rules ORDER BY CAST(SUBSTR(rule_code, 2) AS INTEGER)"
        ).fetchall()


def fetch_rule_definitions():
    with get_connection() as conn:
        rows = conn.execute(
            """SELECT rule_code, bedrooms_label, building_label, land_label, price_label
            FROM fuzzy_rules ORDER BY CAST(SUBSTR(rule_code, 2) AS INTEGER)"""
        ).fetchall()
        return [tuple(row) for row in rows]


def fetch_memberships():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM membership_parameters ORDER BY id").fetchall()


def dashboard_stats():
    with get_connection() as conn:
        return {
            "houses": conn.execute("SELECT COUNT(*) FROM houses").fetchone()[0],
            "predictions": conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0],
            "avg_price": conn.execute("SELECT AVG(predicted_price) FROM predictions").fetchone()[0] or 0,
            "rules": conn.execute("SELECT COUNT(*) FROM fuzzy_rules").fetchone()[0],
        }
