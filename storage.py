from contextlib import closing
import sqlite3

from config import DATABASE


class Tickets:
    def __init__(self, path=DATABASE):
        self.path = path
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS tickets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    description TEXT NOT NULL,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    building TEXT NOT NULL,
                    status TEXT NOT NULL
                )
            """)

    def add(self, description, category, priority, building, status):
        with closing(sqlite3.connect(self.path)) as db, db:
            return db.execute(
                """INSERT INTO tickets (description, category, priority, building, status)
                   VALUES (?, ?, ?, ?, ?)""",
                (description, category, priority, building, status),
            ).lastrowid

    def fetch(self, category=None):
        with closing(sqlite3.connect(self.path)) as db:
            sql = "SELECT id, description, category, priority, building, status FROM tickets"
            if category is None:
                return db.execute(sql).fetchall()
            return db.execute(sql + " WHERE category = ?", (category,)).fetchall()

    def status(self, number):
        with closing(sqlite3.connect(self.path)) as db:
            row = db.execute("SELECT status FROM tickets WHERE id = ?", (number,)).fetchone()
            return row[0] if row else None

    def replace_status(self, number, old, new):
        with closing(sqlite3.connect(self.path)) as db, db:
            return db.execute(
                "UPDATE tickets SET status = ? WHERE id = ? AND status = ?", (new, number, old)
            ).rowcount
