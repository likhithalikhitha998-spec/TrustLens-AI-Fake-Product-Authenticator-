import sqlite3
import hashlib
from datetime import datetime

DB_FILE = "backend/uploads/authenticator.db"

def create_database():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            category TEXT NOT NULL,
            trust_score TEXT NOT NULL,
            image_verdict TEXT NOT NULL,
            fake_count TEXT NOT NULL
        )
    """)

    demo_hash = hashlib.sha256("admin123".encode("utf-8")).hexdigest()
    cursor.execute(
        "INSERT OR IGNORE INTO users (username, password_hash) VALUES (?, ?)",
        ("admin", demo_hash)
    )

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("""
        INSERT INTO scans (username, timestamp, category, trust_score, image_verdict, fake_count)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ("admin", now, "Running Shoe", "40%", "Authentic Photo", "3 of 5 flagged"))

    conn.commit()
    conn.close()
    print(f"Database created successfully at: {DB_FILE}")

if __name__ == "__main__":
    create_database()