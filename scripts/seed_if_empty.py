"""Seed the SQLite database when the cars table is empty."""

import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "car_rental.db"
SEED_PATH = ROOT / "seed_data.sql"


def main() -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        count = conn.execute("SELECT COUNT(*) FROM cars").fetchone()[0]
        if count == 0:
            conn.executescript(SEED_PATH.read_text())
            conn.commit()
            print("Seeded sample cars and rentals.")
        else:
            print("Database already has cars; skipped seeding.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
