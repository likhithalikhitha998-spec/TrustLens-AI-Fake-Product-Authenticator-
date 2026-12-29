import sys
import sqlite3
import hashlib
import json
from datetime import datetime

DB_PATH = "backend/uploads/authenticator.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            timestamp TEXT,
            category TEXT,
            trust_score TEXT,
            image_verdict TEXT,
            fake_count TEXT
        )
    """)
    conn.commit()
    return conn

def hash_pw(pw):
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()

def main():
    conn = init_db()
    action = sys.argv[1] if len(sys.argv) > 1 else ""

    if action == "signup" and len(sys.argv) >= 4:
        user, pw = sys.argv[2].strip(), sys.argv[3].strip()
        if not user or not pw:
            print("AUTH_STATUS=FAIL|Username and password required")
            return
        try:
            conn.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", (user, hash_pw(pw)))
            conn.commit()
            print(f"AUTH_STATUS=OK|{user}")
        except sqlite3.IntegrityError:
            print("AUTH_STATUS=FAIL|Username already exists")

    elif action == "login" and len(sys.argv) >= 4:
        user, pw = sys.argv[2].strip(), sys.argv[3].strip()
        row = conn.execute("SELECT password_hash FROM users WHERE username = ?", (user,)).fetchone()
        if row and row[0] == hash_pw(pw):
            print(f"AUTH_STATUS=OK|{user}")
        else:
            print("AUTH_STATUS=FAIL|Invalid username or password")

    elif action == "save" and len(sys.argv) >= 7:
        user, cat, score, verdict, spam = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]
        ts = datetime.now().strftime("%Y-%m-%d %H:%M")
        conn.execute(
            "INSERT INTO scans (username, timestamp, category, trust_score, image_verdict, fake_count) VALUES (?, ?, ?, ?, ?, ?)",
            (user, ts, cat, score, verdict, spam)
        )
        conn.commit()
        rows = conn.execute(
            "SELECT timestamp, category, trust_score, image_verdict, fake_count FROM scans WHERE username = ? ORDER BY id DESC LIMIT 5",
            (user,)
        ).fetchall()
        history = [{"time": r[0], "category": r[1], "score": r[2], "verdict": r[3], "spam": r[4]} for r in rows]
        print("HISTORY_JSON=" + json.dumps(history))

    elif action == "list" and len(sys.argv) >= 3:
        user = sys.argv[2]
        rows = conn.execute(
            "SELECT timestamp, category, trust_score, image_verdict, fake_count FROM scans WHERE username = ? ORDER BY id DESC LIMIT 5",
            (user,)
        ).fetchall()
        history = [{"time": r[0], "category": r[1], "score": r[2], "verdict": r[3], "spam": r[4]} for r in rows]
        print("HISTORY_JSON=" + json.dumps(history))

if __name__ == "__main__":
    main()
