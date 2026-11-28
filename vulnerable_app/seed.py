"""Seed / reset users.db. Run: python seed.py  (safe to repeat)"""
import os, sqlite3

DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")

USERS = [
    # username, password (plaintext - VULNERABLE version), role, display_name, email
    ("alice", "alice123", "user",  "Alice Example", "alice.marker@visio.test"),
    ("bob",   "bob123",   "user",  "Bob Sample",    "bob.marker@visio.test"),
    ("admin", "admin123", "admin", "Admin Demo",    "admin.marker@visio.test"),
]

def main():
    if os.path.exists(DB):
        os.remove(DB)
    con = sqlite3.connect(DB)
    con.execute("""CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        display_name TEXT NOT NULL,
        email TEXT NOT NULL)""")
    con.executemany(
        "INSERT INTO users (username, password, role, display_name, email) VALUES (?,?,?,?,?)",
        USERS)
    con.commit()
    con.close()
    print("users.db created with", len(USERS), "dummy users")

if __name__ == "__main__":
    main()
