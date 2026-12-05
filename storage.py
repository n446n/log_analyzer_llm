import sqlite3
from datetime import datetime

DB_FILE = "analysis.db"

def create_db():
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT,
        file_name TEXT,
        error_count INTEGER,
        error_lines TEXT,
        explanation TEXT
        )
    """)
    conn.commit()
    conn.close()

def save_result(error_lines, explanation, file_name=None):
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    error_lines_text = "\n".join(error_lines)
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        """
        INSERT INTO history(created_at, file_name, error_count, error_lines, explanation)
        VALUES(?, ?, ?, ?, ?)
        """,
        (created_at, file_name, len(error_lines), error_lines_text, explanation)
        )
    conn.commit()
    conn.close()

def get_history():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM history ORDER BY id DESC").fetchall()
    conn.close()
    return rows

if __name__ == "__main__":
    create_db()