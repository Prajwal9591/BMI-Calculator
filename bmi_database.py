import sqlite3
from dataclasses import dataclass
from datetime import datetime

from bmi_config import DB_PATH


@dataclass(frozen=True)
class BmiRecord:
    id: int
    date: str
    weight: float
    height: float
    bmi: float
    category: str


def init_db(db_path: str = DB_PATH) -> None:
    """Create the bmi_records table if it doesn't exist."""
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bmi_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                weight REAL NOT NULL,
                height REAL NOT NULL,
                bmi REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL
            )
            """
        )


def save_record(username: str, weight: float, height: float, bmi: float, category: str, db_path: str = DB_PATH) -> None:
    """Insert a BMI record into the database."""
    record_date = datetime.now().isoformat(timespec="seconds")
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO bmi_records (username, weight, height, bmi, category, date)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (username, weight, height, bmi, category, record_date),
        )


def fetch_user_records(username: str, db_path: str = DB_PATH) -> list[BmiRecord]:
    """Return all records for a user, newest first."""
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT id, date, weight, height, bmi, category
            FROM bmi_records
            WHERE username = ?
            ORDER BY date DESC, id DESC
            """,
            (username,),
        ).fetchall()
    return [BmiRecord(*row) for row in rows]


def fetch_user_trend(username: str, db_path: str = DB_PATH) -> list[tuple[str, float]]:
    """Return date and BMI values for graphing, oldest first."""
    with sqlite3.connect(db_path) as conn:
        return conn.execute(
            "SELECT date, bmi FROM bmi_records WHERE username = ? ORDER BY date, id",
            (username,),
        ).fetchall()


def delete_record(record_id: int, db_path: str = DB_PATH) -> None:
    """Delete one BMI record."""
    with sqlite3.connect(db_path) as conn:
        conn.execute("DELETE FROM bmi_records WHERE id = ?", (record_id,))
